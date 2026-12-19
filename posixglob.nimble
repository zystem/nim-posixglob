# Package
version       = "0.1.7"
author        = "Andrii Zahriadskyi"
description   = "Small POSIX glob pattern matcher for Nim, backed by libc fnmatch()."
license       = "MIT"
srcDir        = "src"
installFiles  = @["LICENSE", "NOTICE"]

# Dependencies
requires "nim >= 1.6.0"

# Tasks
task buildRelease, "Build release smoke binary":
  mkDir "build"
  # --passL:-s strips the symbol table: on Nim 2.2.4 the names in it hold the path from the
  # project folder to the Nim library, so the file would depend on where it was built.
  # Keep the flags in step with tools/repeatable.py.
  exec "nim c -d:release --passL:-s --nimcache:build/nimcache/release --path:src --out:build/posixglob-basic examples/basic.nim"
  cpFile "build/posixglob-basic", "build/posixglob-basic-linux-amd64"

task test, "Run all tests":
  mkDir "build"
  mkDir "build/nimcache"
  rmDir "build/junit"
  exec "nim c -r --nimcache:build/nimcache/test --path:src tests/all.nim"
  exec "nim c -r --nimcache:build/nimcache/check-junit --out:build/check_junit tests/check_junit.nim build/junit/all.xml"

task testBasic, "Run API smoke tests":
  mkDir "build"
  mkDir "build/nimcache"
  exec "nim c -r --nimcache:build/nimcache/test-basic --path:src tests/test_posixglob.nim"

task testFreebsd, "Run FreeBSD-derived fnmatch compatibility cases":
  mkDir "build"
  mkDir "build/nimcache"
  exec "nim c -r --nimcache:build/nimcache/test-freebsd --path:src tests/test_freebsd_cases.nim"
