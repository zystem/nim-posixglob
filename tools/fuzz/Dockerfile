# The image of the short fuzz run on a pull request (zystem/ci fuzz-pr-libfuzzer.yml,
# input `dockerfile`): clang with libFuzzer and Python 3, plus the Nim of CI. The
# repository is mounted at /src by the workflow; nothing of it is copied in.
FROM gcr.io/oss-fuzz-base/base-builder@sha256:5c9ca0aedf9137c79c36219a47904393c3a0dcfd9ac3ae0d6cefd47a69ce482b

# Nim for glibc, checked against the SHA-256 that nim-lang.org publishes
# (nim-<version>-linux_x64.tar.xz.sha256). Renovate moves NIM_VERSION; NIM_SHA256 is
# written next to it by tools/nim_sha.py of zystem/renovatebot (the build fails at
# `sha256sum -c` if the two do not match).
ARG NIM_VERSION=2.2.4
ARG NIM_SHA256=791802138aaf19c8579232c50b4998ce2ae2928b791127ce5b4ef3c7af53fb46
RUN curl -sSfL -o /tmp/nim.tar.xz "https://nim-lang.org/download/nim-${NIM_VERSION}-linux_x64.tar.xz" \
    && echo "$NIM_SHA256  /tmp/nim.tar.xz" | sha256sum -c - \
    && tar -C /opt -xJf /tmp/nim.tar.xz \
    && rm /tmp/nim.tar.xz
ENV PATH=/opt/nim-${NIM_VERSION}/bin:$PATH
