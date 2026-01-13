"""
AIVS-Engine
Error structures (Phase 0)
"""

def make_error(code: str, message: str) -> dict:
    return {
        "code": code,
        "message": message,
    }
