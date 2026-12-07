#!/bin/bash
# ACA Mode - Validation Launcher (Linux)
# This validates ACA operational readiness

echo "========================================"
echo "ACA Mode - Validation"
echo "========================================"
echo ""

# Set deployment path
ACA_DEPLOY_PATH="$HOME/cnx-aca-deploy-linux"
ACA_VENV_PATH="$ACA_DEPLOY_PATH/.venv"

# Check if deployment exists
if [ ! -d "$ACA_DEPLOY_PATH" ]; then
    echo "ERROR: ACA deployment not found at $ACA_DEPLOY_PATH"
    exit 1
fi

# Check if venv exists
if [ ! -d "$ACA_VENV_PATH" ]; then
    echo "ERROR: ACA virtual environment not found at $ACA_VENV_PATH"
    exit 1
fi

# Activate venv
source "$ACA_VENV_PATH/bin/activate"

# Change to deployment directory
cd "$ACA_DEPLOY_PATH"

echo "Running ACA validation..."
echo ""

# Run smoke test
python smoke_test.py
if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Smoke test failed"
    exit 1
fi

echo ""
echo "Running pytest validation..."
pytest tests/aca/test_aca_standalone.py -v --tb=short
if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Validation tests failed"
    exit 1
fi

echo ""
echo "========================================"
echo "ACA Mode Validation: PASSED"
echo "========================================"
echo ""
echo "All tests passed. ACA is ready for use."
echo ""