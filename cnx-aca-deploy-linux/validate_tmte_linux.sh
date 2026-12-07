#!/bin/bash
# TMTE Validation Script for Linux

cd ~/cnx-aca-deploy-linux
source .venv/bin/activate

echo "Test 1: Import TMTE"
python -c "from extensions.aca.pnm.tmte.engine import TMTEEngine, MaterializationQuery, Action; print('[OK] TMTE imports successful')"

echo ""
echo "Test 2: Import PNM dependencies"
python -c "from extensions.aca.pnm.kernel.state_engine import PhaseKernel, PhaseStateV1; from extensions.aca.pnm.metrics.coherence import triadic_coherence, phase_resonance; print('[OK] PNM dependencies import successful')"

echo ""
echo "Test 3: Basic TMTE functionality"
python -c "
from extensions.aca.pnm.tmte.engine import TMTEEngine, MaterializationQuery
from extensions.aca.pnm.kernel.state_engine import PhaseKernel
import numpy as np

# Create engine
engine = TMTEEngine()

# Create test state
X = np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float64)
state = PhaseKernel.from_cartesian(X, provenance='test', state_id='test')

# Make decision
query = MaterializationQuery(state_id='test')
decision = engine.decide(state, query)

print('[OK] TMTE decision made')
print('  Action: {}'.format(decision.chosen_action))
print('  Reason: {}'.format(decision.reason))
print('  Coherence: {:.4f}'.format(decision.coherence))
print('  Resonance: {:.4f}'.format(decision.resonance))
"

echo ""
echo "Test 4: Run TMTE test suite"
pytest extensions/aca/pnm/tests/test_phase6_tmte.py -v --tb=short