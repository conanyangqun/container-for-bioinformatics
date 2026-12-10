FROM ubuntu:focal

LABEL author="conanyangqun"
LABEL github="https://github.com/conanyangqun/container-for-bioinformatics"

ARG samtools_version="1.25"
ARG VERSION="${samtools_version}-0.7.19-3.5.0"
ARG base_url="https://github.com/samtools/"
ARG DEBIAN_FRONTEND="noninteractive"

# set timezone
RUN apt-get update && apt-get install -y tzdata
RUN ln -sf /usr/share/zoneinfo/Asia/Shanghai /etc/localtime \
    && dpkg-reconfigure --frontend noninteractive tzdata

RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    cmake \
    curl \
    libncurses5-dev \
    libbz2-dev \
    liblzma-dev \
    zlib1g-dev \
    openjdk-17-jre-headless \
    python3 python-is-python3 \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# samtools
RUN mkdir /biosoft /biosrc
WORKDIR /biosrc
RUN for tag in htslib samtools bcftools; \
    do program="${tag}-${samtools_version}"; \
    curl -L "${base_url}/${tag}/releases/download/${samtools_version}/${program}.tar.bz2" -o "${program}.tar.bz2"; \
    tar xvf "${program}.tar.bz2" && cd "${program}"; \
    ./configure --prefix=/biosoft && make && make install; \
    cd ../; done

# bwa
RUN cd /biosrc && \
    git clone https://github.com/lh3/bwa.git && \
    cd bwa && \
    make && cp bwa /biosoft/bin/ \
    && cd ../ && rm -rf bwa

# picard
RUN curl -L -o /biosoft/bin/picard.jar "https://github.com/broadinstitute/picard/releases/download/3.5.0/picard.jar"

WORKDIR /
RUN rm -rf /biosrc

ENV PATH=/biosoft/bin:$PATH
