#!/bin/bash
# Launcher script for JPEG Batch Resizer
cd "$(dirname "$0")"
PYTHONPATH=src python3 src/main.py
