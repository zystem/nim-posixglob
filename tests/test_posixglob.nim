import std/unittest
{.warning[UnusedImport]: off.}
import junit_support # only for its side effect: the JUnit result file
{.warning[UnusedImport]: on.}
import posixglob

suite "posixglob API":
  test "basic wildcards":
    check globMatch("*.nim", "main.nim")
    check globMatch("file?.log", "file1.log")
    check not globMatch("file?.log", "file10.log")

  test "character classes":
    check globMatch("[a-z]*.nim", "main.nim")
    check globMatch("[!0-9]*.nim", "main.nim")
    check not globMatch("[!0-9]*.nim", "1main.nim")

  test "pathname flag":
    check globMatch("src/*.nim", "src/main.nim", {gfPathName})
    check not globMatch("src/*.nim", "src/app/main.nim", {gfPathName})
    check globMatch("src/*.nim", "src/app/main.nim")

  test "period flag":
    check not globMatch("*", ".env", {gfPeriod})
    check globMatch(".*", ".env", {gfPeriod})

  test "no escape flag":
    check globMatch(r"a\*", r"a*", {})
    check not globMatch(r"a\*", r"a*", {gfNoEscape})

  test "supported flags introspection":
    check gfNoEscape in supportedFlags()
    check gfPathName in supportedFlags()
    check gfPeriod in supportedFlags()

  test "alias":
    check match("*.nim", "main.nim")

  test "comma-separated pattern lists":
    check parseGlobPatterns("") == newSeq[string]()
    check parseGlobPatterns("src/*, tests/*, ,*.nim") == @["src/*", "tests/*", "*.nim"]
    check parseGlobPatterns("src/*;tests/*", ';') == @["src/*", "tests/*"]

  test "match any parsed pattern":
    let patterns = parseGlobPatterns("dev-*, ops-*, repo-?")
    check globMatchAny(patterns, "dev-api")
    check globMatchAny(patterns, "ops-tool")
    check globMatchAny(patterns, "repo-a")
    check not globMatchAny(patterns, "repo-aa")
    check not globMatchAny(patterns, "prod-api")
    check not globMatch("dev-*,ops-*", "ops-tool")

  test "every flag has a name and a platform answer":
    let names = ["gfNoEscape", "gfPathName", "gfPeriod", "gfCaseFold", "gfLeadingDir"]
    for flag in GlobFlag:
      check $flag == names[ord(flag)]
    for flag in GlobFlag:
      check (flag in supportedFlags()) == supports(flag)

  test "case folding and leading directory, where the platform has them":
    if supports(gfCaseFold):
      check globMatch("*.NIM", "main.nim", {gfCaseFold})
      check not globMatch("*.NIM", "main.nim")
    if supports(gfLeadingDir):
      check globMatch("src", "src/main.nim", {gfLeadingDir})
      check not globMatch("src", "src/main.nim")

  test "every flag at once is accepted":
    check globMatch("a*", "ab", {gfNoEscape, gfPathName, gfPeriod})

  test "an invalid pattern and empty lists give false":
    check not globMatch("[", "a")
    check not globMatch("[a", "a")
    check not globMatchAny(newSeq[string](), "a")
    check parseGlobPatterns(" , ,") == newSeq[string]()
