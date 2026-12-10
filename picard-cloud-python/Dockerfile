FROM us.gcr.io/broad-gotc-prod/picard-cloud:2.26.10

ARG VERSION="2.26.10"
LABEL author="conanyangqun"
LABEL github="https://github.com/conanyangqun/container-for-bioinformatics"

RUN apt-get update && \
    apt-get install -y python3 python-is-python3 \
    && apt-get clean
