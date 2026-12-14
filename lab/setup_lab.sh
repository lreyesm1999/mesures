#!/bin/sh
# Prepara el laboratorio: un árbol de trabajo por variante (los nombres coinciden con los de run_audit.py).
# Uso: sh setup_lab.sh [url-del-repo]   (por defecto, el fork con las ramas)
set -e
REPO=${1:-https://github.com/lreyesm1999/mesures.git}
cd "$(dirname "$0")"
[ -d src ] || git clone -q "$REPO" src
git -C src fetch -q origin
for pair in baseline:52fa50e99e9d1fc81d4b9ec9970b214d6e53e167 \
            medidas:origin/perf/a-medidas-balance \
            writer:origin/perf/b-medidas-export-cil-upr \
            balances:origin/perf/c-mcil345-balance \
            daily:origin/perf/d-daily-windows \
            naming:origin/perf/e-version-prefix \
            combined:origin/validate/combined; do
  d=${pair%%:*}; ref=${pair#*:}
  [ -d "$d" ] || git -C src worktree add -q --detach "../$d" "$ref"
done
cp src/requirements.txt src/requirements-dev.txt .
docker build -q -t mesures-py313 --build-arg PY=3.13 -f Dockerfile.py3 .
docker build -q -t mesures-py312 --build-arg PY=3.12 -f Dockerfile.py3 .
docker build -q -t mesures-py27 -f Dockerfile.py27 .
