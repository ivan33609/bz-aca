#!/bin/bash
# ACA Mode - Normal Operation Launcher (Linux)
# This is the primary entry point for routine ACA usage

echo "========================================"
echo "ACA Mode - Normal Operation"
echo "========================================"
echo ""

# Set deployment path
ACA_DEPLOY_PATH="$HOME/cnx-aca-deploy-linux"
ACA_VENV_PATH="$ACA_DEPLOY_PATH/.venv"

# Check if deployment exists
if [ ! -d "$ACA_DEPLOY_PATH" ]; then
    echo "ERROR: ACA deployment not found at $ACA_DEPLOY_PATH"
    echo "Please run deployment first."
    exit 1
fi

# Check if venv exists
if [ ! -d "$ACA_VENV_PATH" ]; then
    echo "ERROR: ACA virtual environment not found at $ACA_VENV_PATH"
    echo "Please run deployment first."
    exit 1
fi

# Activate venv
source "$ACA_VENV_PATH/bin/activate"

# Change to deployment directory
cd "$ACA_DEPLOY_PATH"

# Display mode information
echo "ACA Mode Activated"
echo ""
echo "Deployment: $ACA_DEPLOY_PATH"
echo "Python: $(python --version)"
echo ""
echo "ACA is now ready for use."
echo ""
echo "Quick start:"
echo "  from aca_standalone.aca_standalone_entry import ACAStandalone"
echo "  aca = ACAStandalone()"
echo ""
echo "To validate ACA mode, run: ./validate_aca_mode_linux.sh"
echo ""
echo "To exit ACA mode, type: deactivate"
echo ""
echo "========================================"
echo ""

# Keep shell open for interactive use
exec bash --norc