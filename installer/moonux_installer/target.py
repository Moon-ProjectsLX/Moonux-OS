from pathlib import Path

TEST_ROOT = Path("/var/tmp/moonux-install-tests")


def validate_target(target):
    path = Path(target).resolve()
    root = TEST_ROOT.resolve()

    if not path.is_absolute() or path == Path("/") or not path.is_relative_to(root) or path == root:
        raise ValueError("Target must be inside the isolated MOONUX test root.")

    return path
