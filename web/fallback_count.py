"""Count failed decisions in a fallback log (FB-COUNT-c1, #317).

Lives in web/ because the frozen TR-3 protocol manifest pins every file under agents/."""
from __future__ import annotations


def count_failed_decisions(entries, match=None) -> int:
    """Unique failed decisions: (match, seat, call or frame). The two diagnostic reasons of one
    failure (controller_failed_no_input + policy_error) share it; failures of other seats or
    matches never merge."""
    return len({(e.get("match", match), e.get("seat"), e.get("call", e.get("frame")))
                for e in entries})
