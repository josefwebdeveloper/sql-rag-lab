"""Load a lesson starter or its solution. Solutions stay off the default path."""

import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType


def solutions_enabled(config: object | None = None) -> bool:
    if os.environ.get("SOLUTIONS") == "1":
        return True
    if config is None:
        return False
    getoption = getattr(config, "getoption", None)
    if getoption is None:
        return False
    return bool(getoption("--solutions"))


def load_lesson_module(lesson_dir: Path, use_solutions: bool, module_name: str) -> ModuleType:
    if use_solutions:
        path = lesson_dir / "solutions" / "impl.py"
    else:
        path = lesson_dir / "starter.py"
    if not path.is_file():
        raise FileNotFoundError(path)
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module
