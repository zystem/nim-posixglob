# The image of the short fuzz run on a pull request (zystem/ci fuzz-pr-libfuzzer.yml,
# input `dockerfile`): clang with libFuzzer and Python 3, plus a Nim compiler. The
# repository is mounted at /src by the workflow; nothing of it is copied in.
#
# The Nim comes from the owner's mirror of the official image, by digest, not from
# nim-lang.org (that site answered 522 on 2026-12-25 and the build failed). Renovate
# moves the tag and the digest together. tools/install_nim.py reads this line, so the jobs
# `test` and `static` use the same Nim as this image.
FROM ghcr.io/zystem/nim-upstream:2.4.4@sha256:b1a122dab489df93c0d16aaf3875933f756f8241e3e4932296d7727b26b0a127 AS nim

FROM gcr.io/oss-fuzz-base/base-builder@sha256:a8afac76d8d4c0a9df880108400a35421ba02a94fe6fe8bd6a11ce17bad5600f
COPY --from=nim /opt/nim /opt/nim
ENV PATH=/opt/nim/bin:$PATH
