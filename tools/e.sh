#!/bin/bash
# e.sh: runs the edit script on stdin in the project directory
cd "$(cat ~/.cache/blood-csc/proj)" && (echo 'from ed import edit'; cat) > ~/.cache/blood-csc/last_edit.py && PYTHONPATH=~/.cache/blood-csc python3 ~/.cache/blood-csc/last_edit.py
