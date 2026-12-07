#!/bin/bash
# Linux Local Launch Wrapper for ACA Standalone
# This script activates the venv and starts ACA in standalone mode

echo "=== ACA Standalone - Linux Local Launch ==="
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

# Start ACA in standalone mode
echo "Starting ACA Standalone..."
echo ""
python -c "from aca_standalone.aca_standalone_entry import ACAStandalone; import numpy as np; aca = ACAStandalone(); print('ACA Standalone initialized'); print('Health:', aca.health()); print(''); print('Example usage:'); print('  query = np.random.randn(128)'); print('  corpus = np.random.randn(100, 128)'); print('  result = aca.vector_similarity_batch(query, corpus, top_k=10)'); print('  print(result)')"

echo ""
echo "=== ACA Standalone Ready ==="
echo ""
echo "You can now use ACA in Python:"
echo "  from aca_standalone.aca_standalone_entry import ACAStandalone"
echo "  aca = ACAStandalone()"
echo ""
echo "To exit, type: deactivate"
echo ""