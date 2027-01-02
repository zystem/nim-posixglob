# The image of the short fuzz run on a pull request (zystem/ci fuzz-pr-libfuzzer.yml,
# input `dockerfile`): clang with libFuzzer and Python 3, plus a Nim compiler. The
# repository is mounted at /src by the workflow; nothing of it is copied in.
#
# The Nim comes only from zystem/nim-pkg: its mirror of the official Debian image
# (ghcr.io/zystem/nim-upstream; the digest is the line of mirror.txt there), by digest, never
# from nim-lang.org (that site answered 522 on 2026-12-25 and the build failed). The
# Alpine image of nim-pkg is musl and amd64 only, so it does not fit here. Renovate
# moves the tag and the digest together. tools/install_nim.py reads this line, so the jobs
# `test` and `static` use the same Nim as this image.
FROM ghcr.io/zystem/nim-upstream:2.4.4@sha256:b1a122dab489df93c0d16aaf3875933f756f8241e3e4932296d7727b26b0a127 AS nim

FROM gcr.io/oss-fuzz-base/base-builder@sha256:08dbf6ba37fc7079a554546bf74df8a07e4ebf51365a565ec52e4f237f64b07d
COPY --from=nim /opt/nim /opt/nim
ENV PATH=/opt/nim/bin:$PATH
