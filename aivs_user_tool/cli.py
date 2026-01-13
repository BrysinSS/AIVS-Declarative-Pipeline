import argparse
import json
import subprocess
import sys
from pathlib import Path


def run_core(client_id: str):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "aivs_engine.src.pipeline_controller.run_aivs_boundary",
            "--client",
            client_id,
            "--output-json"
        ],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print("CORE EXECUTION FAILED")
        print(result.stderr)
        sys.exit(1)

    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        print("CORE DID NOT RETURN VALID JSON")
        print(result.stdout)
        sys.exit(1)


def print_preflight(core_result: dict):
    print("\n=== PREFLIGHT CHECK ===\n")

    decisions = core_result.get("decisions")

    if not decisions:
        print("NO DECISIONS DATA")
        return

    included = [d for d in decisions if d.get("decision") == "included"]
    excluded = [d for d in decisions if d.get("decision") == "excluded"]

    print("? INCLUDED:")
    for d in included:
        print(f"- {d.get('entity_type')} :: {d.get('entity_id')}")

    print("\n? EXCLUDED:")
    for d in excluded:
        print(
            f"- {d.get('entity_type')} :: {d.get('entity_id')} "
            f"[stage={d.get('stage')}] "
            f"reason={d.get('reason')}"
        )

    print("\nSTATUS:", core_result.get("status"))

    if core_result.get("warnings"):
        print("\nWARNINGS:")
        for w in core_result["warnings"]:
            print("-", w)

    if core_result.get("errors"):
        print("\nERRORS:")
        for e in core_result["errors"]:
            print("-", e)


def save_jsonld(core_result: dict, output_path: Path):
    jsonld = core_result.get("jsonld")

    if not jsonld:
        print("NO JSON-LD DATA")
        return

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(jsonld, f, ensure_ascii=False, indent=2)

    print(f"\nJSON-LD SAVED: {output_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--client", required=True)
    parser.add_argument("--output", default="output.jsonld")

    args = parser.parse_args()

    core_result = run_core(args.client)
    print_preflight(core_result)

    input("\nPress ENTER to generate JSON-LD...")

    save_jsonld(core_result, Path(args.output))


if __name__ == "__main__":
    main()
