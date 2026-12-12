#!/bin/bash
# Full check: build, JavaScript syntax, smoke test in all 5 languages, then every tests/test_*.py.
# Prints ALL PASS at the end if everything is good. Exit code 0 or 1.
cd "$(dirname "$0")/.." || exit 1
python3 src/build.py || { echo "CHECK FAIL (build)"; exit 1; }
js=$(mktemp --suffix=.js)
sed -n '/<script>/,/<\/script>/p' index.html | sed '1d;$d' > "$js"
node --check "$js" || { rm -f "$js"; echo "CHECK FAIL (syntax)"; exit 1; }
rm -f "$js"
fail=0
python3 tests/smoke.py || fail=1
for t in tests/test_*.py; do
  [ -e "$t" ] || continue
  echo "== $t"; python3 "$t" || fail=1
done
[ $fail = 0 ] && echo "ALL PASS" || { echo "CHECK FAIL"; exit 1; }
