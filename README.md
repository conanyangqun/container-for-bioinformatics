# container-for-bioinformatics

Docker definition files for bioinformatics softwares.

## 自动构建与推送

`.github/workflows/dockerhub.yml` 会在以下情况下自动运行：

- 推送到 `main` 且提交中修改了任意 `*/Dockerfile`；
- 针对 `main` 的 PR 中修改了任意 `*/Dockerfile`（只构建、不推送）；
- 手动触发 `workflow_dispatch`（可指定一个或多个工具，默认构建全部）。

一次提交修改多个 Dockerfile 时，会生成一个构建矩阵并行处理，每个镜像独立构建和推送，失败不会取消其他镜像。

### 镜像名与 tag

推送格式为：

```text
<DOCKERHUB_NAMESPACE>/<小写工具名>:<版本>
```

默认命名空间为 `conanyangqun`，可通过仓库变量 `DOCKERHUB_NAMESPACE` 覆盖。目录名会被转成小写以满足 Docker Hub 仓库命名规则，例如 `HGTector` → `hgtector`、`cuteSV` → `cutesv`。

版本按以下顺序从 Dockerfile 中提取：

1. `ARG VERSION="x.y.z"`
2. `ARG version="x.y.z"`
3. `LABEL org.opencontainers.image.version="x.y.z"`
4. 未注释行中的固定包版本，例如 `augur==31.4.0`、`samtools` 的 `ARG version="1.21"`
5. 都没有时使用 `UTC日期-提交短SHA`，例如 `20261210-a1b2c3d`

想让某个镜像使用明确的语义化版本，只需在对应 Dockerfile 顶部加入：

```dockerfile
ARG VERSION="1.2.3"
```

该参数不会影响镜像构建结果，只用于生成 tag 和 OCI label。

### 手动触发

在 GitHub Actions 页面运行 `Build and push Docker images`：

- `tools`：填写目录名，多个用逗号分隔，如 `augur,samtools`；留空或填 `all` 表示全部镜像；
- `dry_run`：勾选后只构建、不推送。

### 需要的仓库配置

在 GitHub 仓库 Settings → Secrets and variables → Actions 中配置：

- Secret `DOCKER_USERNAME`
- Secret `DOCKER_PASSWORD`（建议使用 Docker Hub Access Token）
- 可选变量 `DOCKERHUB_NAMESPACE`，默认 `conanyangqun`
