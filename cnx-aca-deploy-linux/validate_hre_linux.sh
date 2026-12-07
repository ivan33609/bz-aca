#!/bin/bash
# HRE Validation Script for Linux

cd ~/cnx-aca-deploy-linux
source .venv/bin/activate

echo "Test 1: Import HRE"
python -c "from extensions.aca.pnm.hre.engine import HREEngine, HREAnchorV1, Session; print('[OK] HRE imports successful')"

echo ""
echo "Test 2: Import PNM dependencies"
python -c "from extensions.aca.pnm.kernel.state_engine import PhaseKernel, PhaseStateV1, DynamicsParams; from extensions.aca.pnm.metrics.coherence import triadic_coherence, phase_resonance; from extensions.aca.pnm.kernel.refusal import RefusalError; print('[OK] PNM dependencies import successful')"

echo ""
echo "Test 3: Basic HRE functionality"
python -c "
from extensions.aca.pnm.hre.engine import HREEngine
from extensions.aca.pnm.kernel.state_engine import PhaseKernel
import numpy as np

# Create engine
hre = HREEngine()

# Create test state
X = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
state = PhaseKernel.from_cartesian(X, provenance='test', state_id='test')

# Form anchor
anchor = hre.form_anchor(state, semantic_summary='test anchor', session_id='sess1')

print('[OK] HRE anchor formed')
print('  Anchor ID: {}'.format(anchor.anchor_id))
print('  Confidence: {:.4f}'.format(anchor.confidence))
print('  Coherence: {:.4f}'.format(anchor.coherence))
print('  Drift: {:.4f}'.format(anchor.drift_score))
"

echo ""
echo "Test 4: Run HRE test suite"
pytest extensions/aca/pnm/tests/test_phase7_hre.py -v --tb=short