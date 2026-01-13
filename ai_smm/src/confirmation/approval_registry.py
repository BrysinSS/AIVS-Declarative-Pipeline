from typing import Dict, Tuple
from .source_approval import SourceApproval

class ApprovalRegistry:
    def __init__(self):
        self._approvals: Dict[Tuple[str, str], SourceApproval] = {}

    def add(self, approval: SourceApproval):
        key = (approval.source_id, approval.data_class)
        if key in self._approvals:
            return  # одноразовое подтверждение
        self._approvals[key] = approval

    def is_approved(self, source_id: str, data_class: str) -> bool:
        return (source_id, data_class) in self._approvals
