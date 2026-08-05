from datetime import datetime, timezone

def utcnow() -> datetime:
    """
    Returns a timezone-naive datetime representing the current UTC time.
    Use this to prevent offset-naive vs offset-aware conflicts with database fields.
    """

    return datetime.now(timezone.utc).replace(tzinfo=None)