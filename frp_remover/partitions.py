import subprocess

CANDIDATE_NAMES = {"frp", "persist", "persistent", "metadata", "frpdata"}


def list_mtk_partitions(timeout=60):
    """Run `mtk rl` and return the list of partition names on the device."""
    try:
        r = subprocess.run(
            ["mtk", "rl"],
            capture_output=True,
            text=True,
            timeout=timeout
        )
        out = r.stdout + r.stderr
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return []

    names = []
    for line in out.splitlines():
        parts = line.split()
        if parts:
            token = parts[0].strip().lower()
            if token in CANDIDATE_NAMES:
                names.append(parts[0].strip())
    return sorted(set(names))


def detect_frp_partitions():
    """Return candidate FRP-related partition names present on the device."""
    return list_mtk_partitions()
