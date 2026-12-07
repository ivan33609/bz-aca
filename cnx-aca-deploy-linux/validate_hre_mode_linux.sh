#!/bin/bash
# HRE Mode - Validation Launcher (Linux)
# This validates HRE operational readiness

echo "========================================"
echo "HRE Mode - Validation"
echo "========================================"
echo ""

# Set deployment path
ACA_DEPLOY_PATH="$HOME/cnx-aca-deploy-linux"
VENV_PATH="$ACA_DEPLOY_PATH/.venv"

# Check if deployment exists
if [ ! -d "$ACA_DEPLOY_PATH" ]; then
    echo "ERROR: ACA deployment not found at $ACA_DEPLOY_PATH"
    exit 1
fi

# Check if venv exists
if [ ! -d "$VENV_PATH" ]; then
    echo "ERROR: Virtual environment not found at $VENV_PATH"
    exit 1
fi

# Activate venv
source "$VENV_PATH/bin/activate"

# Change to deployment directory
cd "$ACA_DEPLOY_PATH"

echo "Running HRE validation..."
echo ""

# Test 1: Import HRE
echo "Test 1: Import HRE"
python -c "from extensions.aca.pnm.hre.engine import HREEngine, HREAnchorV1, Session; print('[OK] HRE imports successful')"
if [ $? -ne 0 ]; then
    echo "ERROR: HRE import failed"
    exit 1
fi

# Test 2: Import PNM dependencies
echo ""
echo "Test 2: Import PNM dependencies"
python -c "from extensions.aca.pnm.kernel.state_engine import PhaseKernel, PhaseStateV1, DynamicsParams; from extensions.aca.pnm.metrics.coherence import triadic_coherence, phase_resonance; from extensions.aca.pnm.kernel.refusal import RefusalError; print('[OK] PNM dependencies import successful')"
if [ $? -ne 0 ]; then
    echo "ERROR: PNM dependencies import failed"
    exit 1
fi

# Test 3: Basic HRE functionality
echo ""
echo "Test 3: Basic HRE functionality"
python -c "from extensions.aca.pnm.hre.engine import HREEngine; from extensions.aca.pnm.kernel.state_engine import PhaseKernel; import numpy as np; hre = HREEngine(); X = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64); state = PhaseKernel.from_cartesian(X, provenance='test', state_id='test'); anchor = hre.form_anchor(state, semantic_summary='test anchor', session_id='sess1'); print('[OK] HRE anchor formed'); print('  Anchor ID:', anchor.anchor_id); print('  Confidence:', anchor.confidence); print('  Coherence:', anchor.coherence)"
if [ $? -ne 0 ]; then
    echo "ERROR: HRE functionality test failed"
    exit 1
fi

# Test 4: Run HRE test suite
echo ""
echo "Test 4: Run HRE test suite"
pytest extensions/aca/pnm/tests/test_phase7_hre.py -v --tb=short
if [ $? -ne 0 ]; then
    echo "ERROR: HRE tests failed"
    exit 1
fi

echo ""
echo "========================================"
echo "HRE Mode Validation: PASSED"
echo "========================================"
echo ""
echo "All tests passed. HRE is ready for use."
echo ""