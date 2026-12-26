# The image of the short fuzz run on a pull request (zystem/ci fuzz-pr-libfuzzer.yml,
# input `dockerfile`): clang with libFuzzer and Python 3, plus a Nim compiler. The
# repository is mounted at /src by the workflow; nothing of it is copied in.
#
# The Nim comes from the owner's mirror of the official image, by digest, not from
# nim-lang.org (that site answered 522 on 2026-12-25 and the build failed). Renovate
# moves the tag and the digest together. This is Nim 2.4.x; the jobs `test` and `static`
# still use the Nim of setup-nim-action (2.2.4), so the fuzz target is built with the newer one.
FROM ghcr.io/zystem/nim-upstream:2.4.2@sha256:1ea3d38e4ac7d2ec0ea304c0f8ca923cdcbe3d94953dc93ccac5e3541e28ec73 AS nim

FROM gcr.io/oss-fuzz-base/base-builder@sha256:5c9ca0aedf9137c79c36219a47904393c3a0dcfd9ac3ae0d6cefd47a69ce482b
COPY --from=nim /opt/nim /opt/nim
ENV PATH=/opt/nim/bin:$PATH
