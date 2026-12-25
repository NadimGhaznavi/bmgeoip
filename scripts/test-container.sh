#!/bin/sh
set -eu
python3 -m venv .venv
.venv/bin/python -m pip install --require-hashes --only-binary=:all: -r deploy/container/requirements.txt
exec .venv/bin/python -B -m unittest discover -s tests
