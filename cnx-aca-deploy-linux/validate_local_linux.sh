#!/bin/bash
# Linux Local Validation Wrapper for ACA Standalone
# This script activates the venv and runs validation tests

echo "=== ACA Standalone - Linux Local Validation ==="
echo ""

# Set deployment path
DEPLOY_PATH="$HOME/cnx-aca-deploy-linux"
VENV_PATH="$DEPLOY_PATH/.venv"

# Check if deployment exists
if [ ! -d "$DEPLOY_PATH" ]; then
    echo "ERROR: Deployment path not found: $DEPLOY_PATH"
    exit 1
fi

# Check if venv exists
if [ ! -d "$VENV_PATH" ]; then
    echo "ERROR: Virtual environment not found: $VENV_PATH"
    exit 1
fi

# Activate venv
source "$VENV_PATH/bin/activate"

# Change to deployment directory
cd "$DEPLOY_PATH"

# Run smoke test
echo ""
echo "Running smoke test..."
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
echo "=== All Validation Tests Passed ==="
echo ""