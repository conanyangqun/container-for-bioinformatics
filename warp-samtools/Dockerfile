FROM us.gcr.io/broad-gotc-prod/samtools:1.0.0-1.11-1624651616
ARG VERSION="1.11"
LABEL author="conanyangqun"
LABEL github="https://github.com/conanyangqun/container-for-bioinformatics"

RUN apk update \
 && apk add --no-cache python3 \
 && ln -sf /usr/bin/python3 /usr/bin/python \
 && rm -rf /var/cache/apk/*
