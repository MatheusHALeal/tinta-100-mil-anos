#!/usr/bin/env bash
# Refaz os resultados e as pinturas a partir de dados/.
set -e
cd "$(dirname "$0")"
python3 scripts/1_achados.py
python3 scripts/2_mar.py
python3 scripts/3_continentes.py
python3 desenho/pinta.py
