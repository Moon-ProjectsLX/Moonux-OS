import re
import shutil
import subprocess
from pathlib import Path


def validate_account(username, password):
    if not re.fullmatch(r"[a-z_][a-z0-9_-]{0,31}", username):
        raise ValueError("Invalid username.")

    if len(password) < 12:
        raise ValueError("Password must contain at least 12 characters.")

    if any(char in password for char in ("\n", "\r", "\0", ":")):
        raise ValueError("Password contains invalid characters.")

    return True


def create_account(target, username, password):
    validate_account(username, password)

    root = Path(target)
    if not root.is_absolute() or root == Path("/"):
        raise ValueError("Unsafe installation target.")

    if not (root / "etc/passwd").is_file():
        raise ValueError("Target system is not initialized.")

    if not (root / "etc/group").is_file():
        raise ValueError("Target group database is missing.")

    useradd = shutil.which("useradd")
    chpasswd = shutil.which("chpasswd")

    if not useradd or not chpasswd:
        raise RuntimeError("Account management tools are unavailable.")

    command = [
        useradd,
        "--root", str(root),
        "--create-home",
        "--user-group",
        "--groups", "wheel",
        "--shell", "/bin/bash",
        username,
    ]

    subprocess.run(command, check=True, capture_output=True, text=True)

    try:
        subprocess.run(
            [chpasswd, "--root", str(root)],
            input=f"{username}:{password}\n",
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError:
        userdel = shutil.which("userdel")
        if userdel:
            subprocess.run(
                [userdel, "--root", str(root), "--remove", username],
                check=False,
                capture_output=True,
                text=True,
            )
        raise RuntimeError("Could not set the account password.")

    return True
