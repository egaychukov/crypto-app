def get_backoff_countdown(
    *,
    attempt: int,
    base_seconds: int,
    max_seconds: int,
) -> int:
    return min(max_seconds, base_seconds * (2**attempt))
