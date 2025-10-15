import os
import sys

# Ensure the project's src directory is on sys.path for tests run from the repo root.
# This makes `import app.*` work when running `pytest` without manually setting PYTHONPATH.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)
