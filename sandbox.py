"""Opt-in, timeout-bounded Python snippet runner. Not a hardened security sandbox."""
from __future__ import annotations
import os
import subprocess
import sys
import tempfile

def run_python(source: str) -> str:
    if os.getenv("ENABLE_CODE_RUNNER", "false").lower() != "true":
        raise PermissionError("Code runner is disabled. Enable it only for trusted, private deployments.")
    timeout = max(1, min(int(os.getenv("CODE_RUNNER_TIMEOUT", "4")), 8))
    with tempfile.TemporaryDirectory(prefix="kael-run-") as tmp:
        script = os.path.join(tmp, "snippet.py")
        with open(script, "w", encoding="utf-8") as f:
            f.write(source)
        try:
            result = subprocess.run([sys.executable, "-I", script], cwd=tmp,
                capture_output=True, text=True, timeout=timeout, env={"PATH": os.environ.get("PATH", "")})
        except subprocess.TimeoutExpired:
            return "Execution stopped: time limit exceeded."
        output = (result.stdout + result.stderr).strip()
        return output[:8000] or f"Finished with exit code {result.returncode}."
