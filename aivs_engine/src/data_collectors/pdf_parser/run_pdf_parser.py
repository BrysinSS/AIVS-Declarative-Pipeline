import os
import json
from typing import List

from PyPDF2 import PdfReader


def run_pdf_parser(client_id: str, input_root: str, output_root: str) -> dict:
    module_name = "pdf_parser"
    warnings: List[str] = []
    errors: List[str] = []

    input_dir = os.path.join(input_root, client_id, "pdf")
    output_dir = os.path.join(output_root, client_id, "parsed")
    output_file = os.path.join(output_dir, "pdf.json")

    documents = []

    result = {
        "status": "success",
        "module": module_name,
        "artifacts": ["parsed/pdf.json"],
        "warnings": warnings,
        "errors": errors,
        "metrics": {},
        "decisions": [],  # ← instrumentation (аддитивно)
    }

    # --- Case: input directory missing ---
    if not os.path.exists(input_dir):
        warnings.append(f"PDF input directory not found: {input_dir}")

        result["decisions"].append({
            "entity_id": "pdf_input_dir",
            "entity_type": "pdf_source",
            "decision": "excluded",
            "reason": "input_directory_not_found",
        })

    else:
        for filename in sorted(os.listdir(input_dir)):
            if not filename.lower().endswith(".pdf"):
                continue

            file_path = os.path.join(input_dir, filename)
            pages_data = []

            try:
                reader = PdfReader(file_path)

                for page_number, page in enumerate(reader.pages, start=1):
                    try:
                        text = page.extract_text() or ""
                    except Exception:
                        text = ""
                        warnings.append(
                            f"Failed to extract text from page {page_number} in {filename}"
                        )

                    pages_data.append(
                        {
                            "page": page_number,
                            "text": text,
                        }
                    )

                documents.append(
                    {
                        "file": file_path,
                        "pages": pages_data,
                    }
                )

                # --- decision: included ---
                result["decisions"].append({
                    "entity_id": filename,
                    "entity_type": "pdf_file",
                    "decision": "included",
                    "reason": None,
                })

            except Exception:
                warnings.append(f"PDF damaged or unreadable: {filename}")

                # --- decision: excluded ---
                result["decisions"].append({
                    "entity_id": filename,
                    "entity_type": "pdf_file",
                    "decision": "excluded",
                    "reason": "unreadable_pdf",
                })

    os.makedirs(output_dir, exist_ok=True)

    output_payload = {
        "source": "pdf",
        "documents": documents,
    }

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output_payload, f, ensure_ascii=False, indent=2)

    if errors:
        result["status"] = "error"
    elif warnings:
        result["status"] = "warning"
    else:
        result["status"] = "success"

    return result


run = run_pdf_parser
