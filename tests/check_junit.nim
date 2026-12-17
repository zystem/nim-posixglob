## Reads the JUnit XML files that the test programs wrote and fails when one
## is missing, is not closed (it does not parse), has no test, or has a
## failure or an error. The exit code of a test program is not enough: a test
## that leaves the process early ends with 0.
## Usage: check_junit <file.xml>...
import std/[os, xmltree, xmlparser]

proc check(path: string): seq[string] =
  if not fileExists(path):
    return @[path & ": result file is missing"]
  var root: XmlNode
  try:
    root = loadXml(path)
  except CatchableError as e:
    return @[path & ": not valid or not closed XML: " & e.msg]
  var tests = 0
  for suite in root.findAll("testsuite"):
    for tc in suite.findAll("testcase"):
      inc tests
      if tc.child("failure") != nil or tc.child("error") != nil:
        result.add path & ": test \"" & tc.attr("name") & "\" failed"
  if tests == 0:
    result.add path & ": no test was recorded"
  echo path, ": ", tests, " tests"

var bad: seq[string]
if paramCount() == 0:
  bad.add "usage: check_junit <file.xml>..."
for i in 1 .. paramCount():
  bad.add check(paramStr(i))
for line in bad:
  stderr.writeLine line
quit(if bad.len == 0: 0 else: 1)
