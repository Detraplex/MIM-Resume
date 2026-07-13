#!/bin/bash

PYTHON=$(which python3)
if [ -z "$PYTHON" ]; then
    echo "No python3 found install to use"
    ekit 1
fi

$PYTHON -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requierments.txt