#!/bin/sh
# Uso: run_lab.sh <imagen> <comando python...>  -- copia el laboratorio dentro del contenedor y ejecuta allí.
LAB=$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd); img=$1; shift
MSYS_NO_PATHCONV=1 docker run --rm -e PYTHONDONTWRITEBYTECODE=1 -v "$LAB:/mnt:ro" mesures-$img sh -c "mkdir -p /lab && cp -r /mnt/. /lab && cd /lab && $*"
