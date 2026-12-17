import posixglob

echo globMatch("*.nim", "main.nim")
echo globMatch("src/*.nim", "src/app/main.nim", {gfPathName})
echo globMatch("[!0-9]*.nim", "1main.nim")
echo globMatchAny(parseGlobPatterns("dev-*, ops-*"), "ops-tool")
