#!/bin/bash
# TMTE Mode - Validation Launcher (Linux)
# This validates TMTE operational readiness

echo "========================================"
echo "TMTE Mode - Validation"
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

echo "Running TMTE validation..."
echo ""

# Test 1: Import TMTE
echo "Test 1: Import TMTE"
python -c "from extensions.aca.pnm.tmte.engine import TMTEEngine, MaterializationQuery, Action; print('[OK] TMTE imports successful')"
if [ $? -ne 0 ]; then
    echo "ERROR: TMTE import failed"
    exit 1
fi

# Test 2: Import PNM dependencies
echo ""
echo "Test 2: Import PNM dependencies"
python -c "from extensions.aca.pnm.kernel.state_engine import PhaseKernel, PhaseStateV1; from extensions.aca.pnm.metrics.coherence import triadic_coherence, phase_resonance; print('[OK] PNM dependencies import successful')"
if [ $? -ne 0 ]; then
    echo "ERROR: PNM dependencies import failed"
    exit 1
fi

# Test 3: Basic TMTE functionality
echo ""
echo "Test 3: Basic TMTE functionality"
python -c "from extensions.aca.pnm.tmte.engine import TMTEEngine, MaterializationQuery; from extensions.aca.pnm.kernel.state_engine import PhaseKernel; import numpy as np; engine = TMTEEngine(); X = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64); state = PhaseKernel.from_cartesian(X, provenance='test', state_id='test'); query = MaterializationQuery(state_id='test'); decision = engine.decide(state, query); print('[OK] TMTE decision made'); print('  Action:', decision.chosen_action); print('  Reason:', decision.reason)"
if [ $? -ne 0 ]; then
    echo "ERROR: TMTE functionality test failed"
    exit 1
fi

# Test 4: Run TMTE test suite
echo ""
echo "Test 4: Run TMTE test suite"
pytest extensions/aca/pnm/tests/test_phase6_tmte.py -v --tb=short
if [ $? -ne 0 ]; then
    echo "ERROR: TMTE tests failed"
    exit 1
fi

echo ""
echo "========================================"
echo "TMTE Mode Validation: PASSED"
echo "========================================"
echo ""
echo "All tests passed. TMTE is ready for use."
echo ""