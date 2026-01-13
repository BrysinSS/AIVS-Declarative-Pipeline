from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True)
class SourceApproval:
    source_id: str
    data_class: str  # Class A / Class B
    approved_at: datetime
