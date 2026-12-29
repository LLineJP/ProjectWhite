import subprocess


def run_pwsh(command: str, timeout: int = 30, cwd: str | None = None) -> str:
    try:
        result = subprocess.run(
            [
                "pwsh",
                "-NoProfile",
                "-NonInteractive",
                "-c",
                "[Console]::OutputEncoding = [Text.Encoding]::UTF8;" + command,
            ],
            capture_output=True,
            cwd=cwd,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            creationflags=subprocess.CREATE_NO_WINDOW,
            errors="replace",
            check=False,
        )

    except subprocess.TimeoutExpired:
        return f"timed out after ({timeout} seconds)"

    except FileNotFoundError as e:
        return f"Failed to execute: {e}"
    parts = [
        f"stdout:\n{result.stdout}",
        f"stderr:\n{result.stderr}",
        f"exit code: {result.returncode}",
    ]
    output = "\n".join(parts)
    return output
