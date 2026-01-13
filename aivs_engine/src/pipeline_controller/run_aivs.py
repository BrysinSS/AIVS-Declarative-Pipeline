"""
AIVS-Engine
Pipeline Entry Point (Phase 0)
"""

import argparse
from aivs_engine.src.pipeline_controller.orchestrator import run_pipeline


def main():
    parser = argparse.ArgumentParser(description="AIVS-Engine Pipeline Entrypoint")
    parser.add_argument(
        "--client_id",
        default="TEST_CLIENT",
        help="Client identifier (default: TEST_CLIENT)",
    )

    args = parser.parse_args()

    input_root = "input"
    output_root = "output"

    run_pipeline(
        client_id=args.client_id,
        input_root=input_root,
        output_root=output_root,
    )


if __name__ == "__main__":
    main()
