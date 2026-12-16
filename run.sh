#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
PYTHON=${PYTHON:-python3}
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/packages:$PWD"
"$PYTHON" -c 'import sys; sys.version_info >= (3,14) or sys.exit("Use Python 3.14 or 3.15")'
case "${1:-check}" in
    quick) exec "$PYTHON" -m gnn_research.simulation --quick ;;
    simulate|research) exec "$PYTHON" -m gnn_research.simulation ;;
    recover) exec "$PYTHON" -m gnn_research.simulation --quick ;;
    profile) exec "$PYTHON" -m gnn_research.profiling ;;
    check) ;;
    evidence)
        "$PYTHON" -m gnn_research.simulation
        "$PYTHON" scripts/extension.py
        "$PYTHON" -I -S scripts/integration.py
        "$PYTHON" scripts/paper_data.py
        "$PYTHON" scripts/robustness.py
        "$PYTHON" scripts/model_study.py
        "$PYTHON" scripts/domain_check.py ;;
    model)
        "$PYTHON" scripts/model_study.py ;;
    robustness) exec "$PYTHON" scripts/robustness.py ;;
    paper) export PYTHON; exec sh scripts/render.sh ;;
    evaluate) shift; exec "$PYTHON" dispatch.py "$@" ;;
    *) echo "Expected quick, simulate, recover, profile, check, model, evaluate, evidence, robustness, or paper" >&2; exit 2 ;;
esac
"$PYTHON" -m unittest discover -s tests -v
"$PYTHON" dispatch.py
