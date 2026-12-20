## Adds a JUnit XML formatter to std/unittest: the results of a test program
## are written to build/junit/<program name>.xml (or to the directory in the
## environment variable POSIXGLOB_JUNIT_DIR). Import it in every test program.
import std/[unittest, os, streams, exitprocs]

var junitFormatter: JUnitOutputFormatter

proc closeJunit() {.noconv.} =
  # the formatter does not close the report by itself
  junitFormatter.close()

proc installJunit() =
  let dir = getEnv("POSIXGLOB_JUNIT_DIR", "build" / "junit")
  createDir(dir)
  let name = splitFile(getAppFilename()).name
  let stream = newFileStream(dir / (name & ".xml"), fmWrite)
  if stream == nil:
    quit("cannot open the JUnit result file in " & dir, 1)
  junitFormatter = newJUnitOutputFormatter(stream)
  addOutputFormatter(junitFormatter)
  addExitProc(closeJunit)

installJunit()
