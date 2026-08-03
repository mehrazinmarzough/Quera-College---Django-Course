def charge_payment(amount: int, card_token: str) -> dict:
    """Represents a costly external dependency."""
    # In production this would call an external provider.
    return {"status": "ok", "ref_id": "REAL-REF-001"}
