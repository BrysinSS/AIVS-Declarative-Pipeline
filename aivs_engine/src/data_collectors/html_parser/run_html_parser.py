import os
import json
from html.parser import HTMLParser

from aivs_engine.src.utils.logging import get_logger

logger = get_logger(__name__)


class SimpleHTMLTextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.title = ""
        self.meta_description = ""
        self.text_parts = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "title":
            self.in_title = True
        elif tag.lower() == "meta":
            attr_dict = dict(attrs)
            if attr_dict.get("name", "").lower() == "description":
                self.meta_description = attr_dict.get("content", "")

    def handle_endtag(self, tag):
        if tag.lower() == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data.strip()
        else:
            text = data.strip()
            if text:
                self.text_parts.append(text)


def run_html_parser(client_id: str, input_root: str, output_root: str) -> dict:
    module_name = "html_parser"

    input_dir = os.path.join(input_root, client_id, "html")
    output_dir = os.path.join(output_root, client_id, "parsed")
    output_file = os.path.join(output_dir, "html.json")

    result = {
        "status": "success",
        "module": module_name,
        "artifacts": ["parsed/html.json"],
        "warnings": [],
        "errors": [],
        "metrics": {},
        "decisions": [],  # ← instrumentation (аддитивно)
    }

    os.makedirs(output_dir, exist_ok=True)

    # --- Case: input directory missing ---
    if not os.path.isdir(input_dir):
        logger.warning("HTML input directory not found: %s", input_dir)
        result["status"] = "warning"
        result["warnings"].append("HTML input directory not found")

        result["decisions"].append({
            "entity_id": "html_input_dir",
            "entity_type": "html_source",
            "decision": "excluded",
            "reason": "input_directory_not_found",
        })

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump({"documents": []}, f, ensure_ascii=False, indent=2)

        return result

    html_files = [
        f for f in os.listdir(input_dir)
        if f.lower().endswith(".html")
    ]

    # --- Case: directory exists but empty ---
    if not html_files:
        logger.warning("HTML input directory is empty: %s", input_dir)
        result["status"] = "warning"
        result["warnings"].append("HTML input directory is empty")

        result["decisions"].append({
            "entity_id": "html_input_dir",
            "entity_type": "html_source",
            "decision": "excluded",
            "reason": "no_html_files",
        })

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump({"documents": []}, f, ensure_ascii=False, indent=2)

        return result

    documents = []

    # --- Per-file processing ---
    for filename in sorted(html_files):
        file_path = os.path.join(input_dir, filename)

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            parser = SimpleHTMLTextExtractor()
            parser.feed(content)

            documents.append({
                "file": filename,
                "title": parser.title,
                "meta_description": parser.meta_description,
                "text": " ".join(parser.text_parts),
            })

            # --- decision: included ---
            result["decisions"].append({
                "entity_id": filename,
                "entity_type": "html_file",
                "decision": "included",
                "reason": None,
            })

        except Exception as e:
            logger.error("Failed to parse HTML file %s: %s", filename, e)
            result["status"] = "error"
            result["errors"].append(str(e))

            # --- decision: excluded ---
            result["decisions"].append({
                "entity_id": filename,
                "entity_type": "html_file",
                "decision": "excluded",
                "reason": "parse_error",
            })

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump({"documents": documents}, f, ensure_ascii=False, indent=2)

    return result


run = run_html_parser
