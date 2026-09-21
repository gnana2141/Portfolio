#!/bin/zsh
cd -- "${0:A:h}"
./.venv/bin/python download_models.py
printf '\nPress Return to close.\n'
read
