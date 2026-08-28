from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENGINE = ROOT / "runtime" / "sdcpp" / "bin" / "sd-cli.exe"


def run(cmd: list[str], timeout: int = 15) -> tuple[int, str]:
    try:
        cp = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
        return cp.returncode, cp.stdout.strip()
    except Exception as exc:
        return 999, str(exc)


print(f"Python: {sys.version.split()[0]}")
print(f"Project: {ROOT}")

if not ENGINE.exists():
    print(f"ERROR: missing engine: {ENGINE}")
    raise SystemExit(1)

code, text = run([str(ENGINE), "--help"])
if code not in (0, 1) and not text:
    print("ERROR: sd-cli.exe did not start. A CUDA/runtime DLL may be missing.")
    raise SystemExit(1)
print("stable-diffusion.cpp: OK")

smi = shutil.which("nvidia-smi")
if smi:
    _, gpu = run([
        smi,
        "--query-gpu=name,memory.total,driver_version",
        "--format=csv,noheader",
    ])
    print("NVIDIA GPU:", gpu or "detected")
else:
    print("WARNING: nvidia-smi was not found. Install/update the NVIDIA driver before generation.")

print("Environment check finished.")
