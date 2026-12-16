#!/bin/bash
# Run from the repository root (the Dockerfile already does this).
set -e
pip install --no-cache-dir -r requirements.txt
exec python main.py
