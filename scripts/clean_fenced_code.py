#!/usr/bin/env python3
"""
Strip leading/trailing markdown code fences from Python files in the repo.
This looks for files ending in .py and removes a leading ```python or ``` and a trailing ``` if present.
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
EXCLUDE_DIRS = {'venv', '.venv', 'venv311', 'backend/venv', 'node_modules', '.git'}

fixed_files = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    # skip excluded dirs
    parts = dirpath.replace(ROOT + os.sep, '').split(os.sep)
    if any(p in EXCLUDE_DIRS for p in parts if p):
        continue
    for fname in filenames:
        if not fname.endswith('.py'):
            continue
        fpath = os.path.join(dirpath, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            print(f'SKIP {fpath}: {e}')
            continue
        orig = content
        changed = False
        # If file starts with a code fence, remove first fence line
        lines = content.splitlines()
        if lines and lines[0].strip().startswith('```'):
            # remove first line
            lines = lines[1:]
            changed = True
        # If last line is a fence, remove it
        if lines and lines[-1].strip().startswith('```'):
            lines = lines[:-1]
            changed = True
        if changed:
            new_content = '\n'.join(lines) + '\n'
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            fixed_files.append(fpath)

if fixed_files:
    print('Fixed files:')
    for p in fixed_files:
        print(p)
    sys.exit(0)
else:
    print('No files needed changes')
    sys.exit(0)
