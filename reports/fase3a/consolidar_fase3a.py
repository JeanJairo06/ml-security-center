"""Recompute the summary from existing, integrity-checked fold artifacts."""

import ctypes
import runpy
import sys
from pathlib import Path

directory = Path(__file__).resolve().parent
for index in range(5):
    for suffix in ("json", "sha256"):
        if not (directory / f"fold-{index}.{suffix}").is_file():
            raise SystemExit("Se requieren los cinco pliegues persistidos.")

memory_info = ctypes.windll.psapi.GetProcessMemoryInfo
memory_info.argtypes = (ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong)
runner = directory / "run_fase3a.py"
sys.argv = [str(runner), str(directory)]
runpy.run_path(str(runner), run_name="__main__")
