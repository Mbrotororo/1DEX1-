#!/bin/bash
# проверка физики в 4 процесса: ck.sh шаг
cd "$(dirname "$0")"
D=$(mktemp -d); S=$($PY -c "import film;print(*[s[0] for s in film.SHOTS])" 2>/dev/null); set -- ${1:-3} $S; st=$1; shift; i=0
for s in "$@"; do L[$((i%4))]+=" $s"; i=$((i+1)); done
for k in 0 1 2 3; do $PY check.py $st ${L[$k]} > $D/$k 2>&1 & done; wait
grep -hv '^всего' $D/* | sort; grep -h '^всего' $D/*
