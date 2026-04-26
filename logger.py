from datetime import datetime


def log_event(request_id: str, stage: str, message: str) -> None:
    timestamp = datetime.now().isoformat(timespec="seconds")
    print(f"[{timestamp}] | {request_id} | {stage} | {message}")
