"""
AIVS Boundary Adapter
Purpose: deterministic SUCCESS / FAIL status propagation
Invariant: does not modify AIVS pipeline or logic
"""

from aivs_engine.src.pipeline_controller.run_aivs import main as aivs_main


def main():
    try:
        aivs_main()
        print("SUCCESS")
    except Exception:
        print("FAIL")


if __name__ == "__main__":
    main()
