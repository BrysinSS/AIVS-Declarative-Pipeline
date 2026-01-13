import json
from pathlib import Path
from .mapping import SCHEMA_MAPPING


def run(client_id: str, input_root: str, output_root: str) -> dict:
    input_path = Path(input_root) / client_id / "declared_profile.json"
    output_dir = Path(output_root) / client_id / "structured_data"
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(input_path, "r", encoding="utf-8") as f:
        profile = json.load(f)

    jsonld = {
        "@context": "https://schema.org",
        "@type": profile.get("entity", {}).get("type", "Thing")
    }

    for source_path, target_path in SCHEMA_MAPPING.items():
        parts = source_path.split(".")
        value = profile
        for p in parts:
            value = value.get(p)
            if value is None:
                break

        if value is None:
            continue

        if "." in target_path:
            root, field = target_path.split(".", 1)
            jsonld.setdefault(root, {})[field] = value
        else:
            jsonld[target_path] = value

    # opening hours (минимально)
    if "opening_hours" in profile:
        jsonld["openingHoursSpecification"] = []
        for item in profile["opening_hours"]:
            jsonld["openingHoursSpecification"].append({
                "@type": "OpeningHoursSpecification",
                "dayOfWeek": item["days"],
                "opens": item["opens"],
                "closes": item["closes"]
            })

    # services → Offer
    if "services" in profile:
        jsonld["makesOffer"] = []
        for s in profile["services"]:
            jsonld["makesOffer"].append({
                "@type": "Offer",
                "name": s if isinstance(s, str) else s.get("name")
            })

    output_file = output_dir / "business.jsonld"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(jsonld, f, ensure_ascii=False, indent=2)

    return {
        "status": "success",
        "module": "structured_data",
        "artifacts": [str(output_file)],
        "warnings": [],
        "errors": [],
        "metrics": {
            "jsonld_fields": len(jsonld)
        }
    }
