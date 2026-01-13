"""
AIVS-Engine
Phase 5 — Reporting (Deterministic Stub)

Generates reporting artifacts based on SSOT and optimization results (if present).
"""

import json
from pathlib import Path
from datetime import datetime


def run(client_id: str, input_root: str, output_root: str) -> dict:
    output_root = Path(output_root)

    profile_path = output_root / client_id / "profile" / "profile_raw.json"
    optimization_path = output_root / client_id / "optimization" / "optimization_summary.json"

    reporting_dir = output_root / client_id / "reporting"
    reporting_dir.mkdir(parents=True, exist_ok=True)

    if not profile_path.exists():
        return {
            "status": "blocked",
            "module": "reporting",
            "reason": "SSOT profile_raw.json not found",
            "artifacts": [],
            "warnings": [],
            "errors": ["Missing SSOT"],
            "metrics": {},
        }

    optimization_present = optimization_path.exists()

    report = {
        "meta": {
            "client_id": client_id,
            "generated_at": datetime.utcnow().isoformat() + "Z",
        },
        "inputs": {
            "ssot_profile": str(profile_path),
            "optimization_present": optimization_present,
            "optimization_artifact": str(optimization_path) if optimization_present else None,
        },
        "summary": {
            "phase_4_executed": optimization_present,
            "optimization_applied": False,
        },
        "notes": [
            "Deterministic reporting stub",
            "No business interpretation applied",
        ],
    }

    report_path = reporting_dir / "report_summary.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    return {
        "status": "success",
        "module": "reporting",
        "artifacts": [str(report_path)],
        "warnings": [],
        "errors": [],
        "metrics": {
            "optimization_present": optimization_present
        },
    }
