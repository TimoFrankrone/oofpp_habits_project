# tests/conftest.py
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]  # ...\code
sys.path.insert(0, str(ROOT))
