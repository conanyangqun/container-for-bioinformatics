#!/usr/bin/env python3
"""Prepare the GitHub Actions build matrix from changed Dockerfiles."""

import argparse
import datetime
import json
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
TAG_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}$")


def git(*args):
    result = subprocess.run(
        ["git", "-C", str(ROOT), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def discover_dockerfiles():
    """
    获取所有Dockerfile文件
    """
    return {
        path.parent.name: path
        for path in sorted(ROOT.glob("*/Dockerfile"))
        if path.is_file()
    }


def image_name(tool):
    name = re.sub(r"[^a-z0-9_.-]+", "-", tool.lower()).strip("-.")
    return name or "tool"


def extract_version(dockerfile, tool, sha):
    """
    获取软件版本
    """
    text = dockerfile.read_text(encoding="utf-8", errors="replace")
    patterns = (
        r'^\s*ARG\s+VERSION\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|(\S+))',
        r'^\s*ARG\s+version\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|(\S+))',
        r'^\s*LABEL\s+org\.opencontainers\.image\.version\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|(\S+))',
    )

    version = ""
    for pattern in patterns:
        match = re.search(pattern, text, re.MULTILINE)
        if match:
            version = next(group for group in match.groups() if group is not None)
            break

    if not version:
        pinned = re.compile(
            r"(?:^|\s)" + re.escape(tool) + r"(?:==|=)([^\s\\]+)",
            re.IGNORECASE,
        )
        for line in text.splitlines():
            if line.strip().startswith("#"):
                continue
            match = pinned.search(line)
            if match:
                version = match.group(1)
                break

    if not version:
        date = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
        short_sha = (sha or os.environ.get("GITHUB_SHA", ""))[:7] or "local"
        version = f"{date}-{short_sha}"

    version = version.strip().strip("'\"").lstrip("v")
    version = re.sub(r"[^A-Za-z0-9_.-]", "-", version)
    if not TAG_RE.match(version):
        version = "build-" + re.sub(r"[^A-Za-z0-9_.-]", "-", version)[:120]
    return version


def changed_paths(before, sha):
    """
    获取变更的文件路径
    """
    head = sha or "HEAD"
    if not before or set(before) == {"0"}:
        output = git(
            "diff",
            "--name-only",
            "--diff-filter=ACMRTUXB",
            EMPTY_TREE,
            head,
        )
    else:
        output = git("diff", "--name-only", "--diff-filter=ACMRTUXB", before, head)
    return [line.strip() for line in output.splitlines() if line.strip()]


def tools_from_paths(paths):
    """
    根据变更的文件路径获取对应的工具名称
    """
    tools = set()
    for raw in paths:
        path = Path(raw)
        if path.name != "Dockerfile" or len(path.parts) != 2:
            continue
        tools.add(path.parts[0])
    return tools


def tools_from_input(value, discovered):
    """
    根据输入的工具名称获取对应的Dockerfile
    """
    if not value or value.strip().lower() == "all":
        return set(discovered)

    by_directory = {tool.lower(): tool for tool in discovered}
    by_image = {image_name(tool): tool for tool in discovered}
    selected = set()
    unknown = []
    # 遍历输入的每个工具判断来源
    for requested in re.split(r"[,\s]+", value.strip()):
        if not requested:
            continue
        key = requested.lower()
        tool = by_directory.get(key) or by_image.get(key)
        if tool is None:
            unknown.append(requested)
        else:
            selected.add(tool)

    if unknown:
        available = ", ".join(sorted(discovered, key=str.lower))
        raise SystemExit(
            f"Unknown tool(s): {', '.join(unknown)}. Available tools: {available}"
        )
    return selected


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--event", required=True)
    parser.add_argument("--before", default="")
    parser.add_argument("--sha", default="")
    parser.add_argument("--tools", default="")
    parser.add_argument(
        "--namespace",
        default=os.environ.get("DOCKERHUB_NAMESPACE", "conanyangqun"),
    )
    parser.add_argument("--output", default="")
    args = parser.parse_args()

    # 获取所有Dockerfile文件
    # 根据输入或者变更选择目标Dockerfile
    discovered = discover_dockerfiles()
    try:
        if args.event == "workflow_dispatch":
            selected = tools_from_input(args.tools, discovered)
        else:
            selected = tools_from_paths(changed_paths(args.before, args.sha))
            selected &= set(discovered)
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr.strip() or str(exc)
        raise SystemExit(f"Failed to inspect git history: {detail}")

    # 生成相关信息
    include = []
    for tool in sorted(selected, key=str.lower):
        dockerfile = discovered[tool]
        include.append(
            {
                "tool": tool,
                "image": image_name(tool),
                "namespace": args.namespace,
                "dockerfile": dockerfile.relative_to(ROOT).as_posix(),
                "tag": extract_version(dockerfile, tool, args.sha),
            }
        )

    matrix = {"include": include}
    images = [
        f"{item['namespace']}/{item['image']}:{item['tag']}" for item in include
    ]
    if args.output:
        with open(args.output, "a", encoding="utf-8") as handle:
            handle.write(f"has_changes={'true' if include else 'false'}\n")
            handle.write(f"count={len(include)}\n")
            handle.write(f"images={','.join(images)}\n")
            handle.write(f"matrix={json.dumps(matrix, separators=(',', ':'))}\n")
    else:
        print(json.dumps(matrix, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
