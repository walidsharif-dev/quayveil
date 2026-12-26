#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python lock.py
python -m unittest discover -s tests -v
python -m quayveil.secure
python isolated.py
python -m quayveil.run one
python -m quayveil.analyse data/test.csv.gz rerun
python -I docs/independent_check.py data/test.csv.gz > rerun/independent.json
python figures.py
python - <<'PY'
import json
from pathlib import Path
for a,b in [('docs/independent_result.json','rerun/independent.json'),('artifacts/summary.json','rerun/summary.json')]:
    assert json.loads(Path(a).read_text())==json.loads(Path(b).read_text())
print('Clean analysis and independent arithmetic agree')
PY
