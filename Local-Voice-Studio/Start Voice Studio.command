#!/bin/zsh
cd -- "${0:A:h}"
./.venv/bin/python server.py --open
