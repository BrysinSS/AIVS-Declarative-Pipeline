import os
import json
from datetime import datetime, timezone


def _read_json_if_exists(path: str):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def run(client_id: str, input_root: str, output_root: str) -> dict:
    # --- Paths (canonical) ---
    parsed_html_path = os.path.join(output_root, client_id, "parsed", "html.json")
    parsed_pdf_path = os.path.join(output_root, client_id, "parsed", "pdf.json")
    audit_before_path = os.path.join(output_root, client_id, "audit", "audit_before.json")

    profile_dir = os.path.join(output_root, client_id, "profile")
    profile_path = os.path.join(profile_dir, "profile_raw.json")

    # --- FS facts only ---
    html_present = os.path.exists(parsed_html_path)
    pdf_present = os.path.exists(parsed_pdf_path)
    audit_present = os.path.exists(audit_before_path)

    # --- raw_data (direct inclusion, no changes) ---
    raw_html = _read_json_if_exists(parsed_html_path) if html_present else None
    raw_pdf = _read_json_if_exists(parsed_pdf_path) if pdf_present else None

    os.makedirs(profile_dir, exist_ok=True)

    # --- Canonical SSOT ---
    profile = {
        "meta": {
            "schema_version": "1.0",
            "client_id": client_id,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "execution_mode": "content-run",
        },
        "sources": {
            "phase1": {
                "html": {
                    "path": f"output/{client_id}/parsed/html.json",
                    "present": html_present,
                },
                "pdf": {
                    "path": f"output/{client_id}/parsed/pdf.json",
                    "present": pdf_present,
                },
            },
            "phase2": {
                "audit_before": {
                    "path": f"output/{client_id}/audit/audit_before.json",
                    "present": audit_present,
                }
            },
        },
        "raw_data": {
            "html": (
                {
                    "source_path": f"output/{client_id}/parsed/html.json",
                    "data": raw_html,
                }
                if html_present
                else None
            ),
            "pdf": (
                {
                    "source_path": f"output/{client_id}/parsed/pdf.json",
                    "data": raw_pdf,
                }
                if pdf_present
                else None
            ),
        },
        "audit_flags": {
            "issues_detected": audit_present,
            "notes": [],
        },
    }

    # --- Write SSOT deterministically ---
    with open(profile_path, "w", encoding="utf-8") as f:
        json.dump(profile, f, ensure_ascii=False, indent=2)

    # --- NEW: coarse-grained per-source decisions ---
    decisions = []

    decisions.append({
        "entity_id": "parsed/html.json",
        "entity_type": "source",
        "decision": "included" if html_present else "excluded",
        "reason": None if html_present else "source_file_missing",
    })

    decisions.append({
        "entity_id": "parsed/pdf.json",
        "entity_type": "source",
        "decision": "included" if pdf_present else "excluded",
        "reason": None if pdf_present else "source_file_missing",
    })

    decisions.append({
        "entity_id": "audit/audit_before.json",
        "entity_type": "source",
        "decision": "included" if audit_present else "excluded",
        "reason": None if audit_present else "source_file_missing",
    })

    return {
        "status": "success",
        "module": "profile_builder",
        "artifacts": [profile_path],
        "warnings": [],
        "errors": [],
        "metrics": {
            "phase1_html_present": html_present,
            "phase1_pdf_present": pdf_present,
            "phase2_audit_present": audit_present,
        },
        "decisions": decisions,  # ← только наблюдаемость
    }
