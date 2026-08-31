"""Make `from exercises import ...` resolve to THIS week's exercises.py.

Every week has a file called exercises.py. If we just put each folder on sys.path, the
first one imported would win and the other week's tests would silently test the wrong
module. Loading it explicitly by path, under a fresh module object, keeps them isolated
no matter what order pytest collects in.

(You do not need to understand this file to do the exercises -- but it is a real example
of the kind of import problem that bites people in a multi-package repo.)
"""

import importlib.util
import sys
from pathlib import Path

_HERE = Path(__file__).parent
_TARGET = _HERE / "exercises.py"

_spec = importlib.util.spec_from_file_location("exercises", _TARGET)
_module = importlib.util.module_from_spec(_spec)
sys.modules["exercises"] = _module
_spec.loader.exec_module(_module)
