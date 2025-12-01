#!/bin/bash

# ADK Web Server Launch Script
# Activates the virtual environment and starts the ADK web server with ikea_agent_tester agent

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Load environment variables from .env file if it exists
if [ -f "$SCRIPT_DIR/.env" ]; then
    set -a
    source "$SCRIPT_DIR/.env"
    set +a
fi

cd "$SCRIPT_DIR/.."
source "$SCRIPT_DIR/.venv/bin/activate"
adk web .
