from ai_smm.src.contracts.change_event import ChangeEvent
from aivs_engine.src.pipeline_controller.run_aivs_boundary import run_pipeline

event = ChangeEvent(
    source_id="TEST_SOURCE",
    source_type="Authoritative",
    scope="hours",
    payload={"mon_fri": "9-18"}
)

run_pipeline(event)
