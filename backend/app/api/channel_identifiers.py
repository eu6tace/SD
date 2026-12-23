def parse_chat_reference(value: str) -> str | int:
    normalized = value.strip()
    if not normalized:
        raise ValueError("Channel identifier is required")
    return int(normalized) if normalized.lstrip("-").isdigit() else normalized
