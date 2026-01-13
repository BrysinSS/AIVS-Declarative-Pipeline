"""
AIVS-Engine
Pipeline Orchestrator (Phase 0)

Deterministic execution controller.
"""

import os
import importlib

from aivs_engine.src.pipeline_controller.registry import PIPELINE_MODULES
from aivs_engine.src.utils.logging import get_logger


logger = get_logger("orchestrator")


def run_pipeline(client_id: str, input_root: str, output_root: str) -> None:
    """
    Run pipeline in canonical order defined in registry.
    """

    client_output_dir = os.path.join(output_root, client_id)
    os.makedirs(client_output_dir, exist_ok=True)

    logger.info(f"Pipeline started for client: {client_id}")

    for module_def in PIPELINE_MODULES:
        module_name = module_def["name"]
        entrypoint = module_def["entrypoint"]
        callable_name = module_def["callable"]

        logger.info(f"Running module: {module_name}")

        module = importlib.import_module(entrypoint)
        runner = getattr(module, callable_name)

        result = runner(
            client_id=client_id,
            input_root=input_root,
            output_root=output_root,
        )

        status = result.get("status")

        if status == "error":
            logger.error(f"Module failed: {module_name}")
            logger.error(result.get("errors"))
            break

        if status == "warning":
            logger.warning(f"Module completed with warnings: {module_name}")
            logger.warning(result.get("warnings"))

    logger.info("Pipeline finished")
