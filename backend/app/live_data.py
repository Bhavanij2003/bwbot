"""Live website data fetcher (placeholder for future BW site integration)."""

from __future__ import annotations


def get_live_data(intent: str, message: str) -> str:
    """Return live Binary Works data for the current turn.

    TODO: Fetch public events, tour slots, and open job roles from the BW website
    when BW_SITE_BASE_URL is configured.
    """
    _ = (intent, message)
    return ""
