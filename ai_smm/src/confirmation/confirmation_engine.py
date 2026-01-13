from .approval_registry import ApprovalRegistry

class ConfirmationEngine:
    def __init__(self, approval_registry: ApprovalRegistry):
        self.approvals = approval_registry

    def execute_change(
        self,
        change_event,
        schema_valid: bool,
        conflict: bool,
        aivs_status: str
    ):
        # STOP / BLOCKED conditions (Addendum §4–§5)
        if conflict:
            return "BLOCKED"

        if not schema_valid:
            return "BLOCKED"

        if aivs_status == "FAIL":
            return "BLOCKED"

        # Automatic Mode conditions (§7.1)
        if change_event.data_class != "Class B":
            return "FAIL"

        if change_event.source_type != "ACS":
            return "FAIL"

        if not self.approvals.is_approved(
            change_event.source_id,
            change_event.data_class
        ):
            return "FAIL"

        # All normative conditions satisfied
        return "EXECUTE"
