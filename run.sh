#!/bin/sh
set -eu
cd "$(dirname "$0")"
python -c 'import hashlib; from pathlib import Path; p=Path("data/raw/releves.csv"); print("MD5 données :", hashlib.md5(p.read_bytes()).hexdigest())'
python src/prepare.py
python src/train.py
python src/evaluate.py
