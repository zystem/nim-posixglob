## libFuzzer target for globMatch. Input layout: byte 0 = flags (bit set per
## GlobFlag), then the pattern, a 0xFF separator byte, then the text. Both
## strings are cut at a NUL byte by the C API, so NUL is replaced here.
##
## Checks (beyond "does not crash or hang under ASan and UBSan"):
##  - the answer is the same on a second call (no hidden state);
##  - globMatchAny with one pattern gives the same answer as globMatch;
##  - a pattern without any of `*?[\` matches itself with no flags, and a
##    pattern that is the text matches.
## This is the plain form: it is not a differential target against a second
## implementation.
import posixglob

proc NimMain() {.importc.}

proc LLVMFuzzerInitialize(argc: ptr cint, argv: pointer): cint {.exportc.} =
  NimMain()
  0

proc LLVMFuzzerTestOneInput(data: ptr UncheckedArray[byte],
    size: csize_t): cint {.exportc.} =
  if size < 1:
    return 0
  var flags: set[GlobFlag]
  for i, f in [gfNoEscape, gfPathName, gfPeriod, gfCaseFold, gfLeadingDir]:
    if (data[0] and (1'u8 shl i)) != 0:
      flags.incl f
  var pattern, text: string
  var inText = false
  for i in 1 ..< int(size):
    var b = data[i]
    if b == 0xFF and not inText:
      inText = true
      continue
    if b == 0: b = byte('0')
    if inText: text.add char(b) else: pattern.add char(b)
  let r = globMatch(pattern, text, flags)
  doAssert r == globMatch(pattern, text, flags)
  doAssert r == globMatchAny([pattern], text, flags)
  var plain = true
  for c in pattern:
    if c in {'*', '?', '[', '\\'}:
      plain = false
  if plain:
    doAssert globMatch(pattern, pattern)
  0
