FROM us.gcr.io/broad-gotc-prod/samtools-picard-bwa:1.0.2-0.7.15-2.26.10-1643840748

ARG VERSION="1.0.2-0.7.15-2.26.10-3"
LABEL author="conanyangqun"
LABEL github="https://github.com/conanyangqun/container-for-bioinformatics"

RUN apk update \
 && apk add --no-cache python3 \
 && ln -sf /usr/bin/python3 /usr/bin/python \
 && rm -rf /var/cache/apk/*
