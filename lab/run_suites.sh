#!/bin/sh
# Runs the upstream suite like CI (pip install -e . ; mamba --enable-coverage) in a fresh container per tree.
LAB=$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)
mkdir -p results/suite
for img in "$@"; do
  for tree in baseline medidas writer balances daily naming combined; do
    out=results/suite/$img-$tree.txt
    MSYS_NO_PATHCONV=1 docker run --rm -v "$LAB/$tree:/mnt:ro" mesures-$img sh -c \
      'cp -r /mnt /src && cd /src && python -m pip install -q --no-deps -e . >/dev/null 2>&1; mamba --enable-coverage --format documentation' > $out 2>&1
    echo "$img $tree exit=$? $(grep -E 'examples? ran' $out | tail -1)"
  done
done
