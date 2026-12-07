#!/bin/bash
# ACA Mode - Stop/Reset Helper (Linux)
# This stops ACA mode and cleans up if needed

echo "========================================"
echo "ACA Mode - Stop/Reset"
echo "========================================"
echo ""

# Check if ACA venv is active
if [ -z "$VIRTUAL_ENV" ]; then
    echo "ACA mode is not currently active."
    echo ""
    echo "No cleanup needed."
    exit 0
fi

# Display current venv
echo "Current virtual environment: $VIRTUAL_ENV"
echo ""

# Check if it's the ACA venv
if echo "$VIRTUAL_ENV" | grep -q "cnx-aca-deploy-linux"; then
    echo "ACA mode is active."
    echo ""
    echo "To stop ACA mode, type: deactivate"
    echo ""
    echo "This will deactivate the ACA virtual environment"
    echo "and return you to normal system operation."
    echo ""
    echo "========================================"
    echo ""

    # Offer to deactivate
    read -p "Stop ACA mode now? (Y/N): " STOP
    if [ "$STOP" = "Y" ] || [ "$STOP" = "y" ]; then
        echo ""
        echo "Stopping ACA mode..."
        deactivate
        echo ""
        echo "ACA mode stopped."
        echo "You are now back in normal system operation."
    else
        echo ""
        echo "ACA mode remains active."
        echo "Type 'deactivate' to stop when ready."
    fi
else
    echo "WARNING: Current venv is not the ACA deployment venv."
    echo "Current venv: $VIRTUAL_ENV"
    echo ""
    echo "To stop ACA mode, type: deactivate"
fi

echo ""
echo "========================================"
echo ""