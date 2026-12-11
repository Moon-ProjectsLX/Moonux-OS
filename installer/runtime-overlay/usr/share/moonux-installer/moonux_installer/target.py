from pathlib import Path

def validate_target(target):
    path = Path(target)
    if not path.is_absolute():
        raise ValueError("Target path must be absolute.")
    if path == Path("/"):
        raise ValueError("Host root cannot be used as an installation target.")
    return path
