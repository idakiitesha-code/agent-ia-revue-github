import json
import subprocess
import sys
from pathlib import Path


def _run(command, cwd, timeout=90):
    try:
        result = subprocess.run(
            command, cwd=cwd, capture_output=True, text=True,
            timeout=timeout, check=False
        )
        return {
            "command": command,
            "return_code": result.returncode,
            "stdout": result.stdout[-20000:],
            "stderr": result.stderr[-10000:],
            "timed_out": False,
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "command": command, "return_code": None,
            "stdout": (exc.stdout or "")[-20000:] if isinstance(exc.stdout, str) else "",
            "stderr": "Temps maximal dépassé.", "timed_out": True,
        }
    except FileNotFoundError:
        return {
            "command": command, "return_code": None,
            "stdout": "", "stderr": "Outil non installé ou introuvable.",
            "timed_out": False,
        }


def analyze_python_files(root):
    root = Path(root)
    python_files = list(root.rglob("*.py"))
    if not python_files:
        return {
            "bandit": {"status": "non_exécutable", "reason": "Aucun fichier Python."},
            "ruff": {"status": "non_exécutable", "reason": "Aucun fichier Python."},
        }

    bandit = _run(
        [sys.executable, "-m", "bandit", "-r", ".", "-f", "json"],
        cwd=root,
    )
    ruff = _run(
        [sys.executable, "-m", "ruff", "check", ".", "--output-format", "json"],
        cwd=root,
    )

    # Les sorties brutes sont conservées ; l'extraction JSON est indicative.
    for name, result in (("bandit", bandit), ("ruff", ruff)):
        try:
            result["findings"] = json.loads(result["stdout"] or "[]")
        except json.JSONDecodeError:
            result["findings"] = []
            result["parse_note"] = "Sortie non interprétable en JSON ; consulter stdout/stderr."

    return {"bandit": bandit, "ruff": ruff}
