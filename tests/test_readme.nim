## Runs the README try-it program and compares what it prints with the
## output block that the README shows (between the two marker lines).
import std/[unittest, os, osproc, strutils, streams]
{.warning[UnusedImport]: off.}
import junit_support # only for its side effect: the JUnit result file
{.warning[UnusedImport]: on.}

proc readmeOutput(): string =
  let readme = readFile("README.md")
  let startMark = "<!-- try-it-output -->\n```text\n"
  let a = readme.find(startMark)
  doAssert a >= 0, "the README has no try-it output block"
  let b = readme.find("```", a + startMark.len)
  doAssert b > a, "the try-it output block is not closed"
  readme[a + startMark.len ..< b]

suite "README":
  test "the try-it output is what the program prints":
    createDir("build")
    let p = startProcess("nim", args = ["c", "-r", "--hints:off",
      "--verbosity:0",
      "--nimcache:build/nimcache/readme", "--path:src", "examples/basic.nim"],
      options = {poUsePath, poStdErrToStdOut})
    let output = p.outputStream.readAll()
    let code = p.waitForExit()
    p.close()
    check code == 0
    check output.strip() == readmeOutput().strip()
