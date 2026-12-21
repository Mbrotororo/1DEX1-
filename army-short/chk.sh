#!/bin/sh
# Проверка физики в 4 потока: chk.sh [шаг]
V=${PY:-python3}; O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
$V check.py ${1:-6} s1 s2a s2b s2c s2d s3 s4 s5a s5b s6 >$O/1 &
$V check.py ${1:-6} s7 s8 s10 >$O/2 &
$V check.py ${1:-6} s9 s11 c1 c2 >$O/3 &
$V check.py ${1:-6} r1 r2 s13 end >$O/4 &
wait; cat $O/*
