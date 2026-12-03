#!/bin/bash
cd "$(dirname "$0")/Python" || exit 1
python3 generer_performance.py --open
