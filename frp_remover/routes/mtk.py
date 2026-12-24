import subprocess
from ..safety import log
from ..partitions import detect_frp_partitions


def _run(cmd, dry_run, timeout=120):
    log(f"{'DRY-RUN would run' if dry_run else 'Running'}: {' '.join(cmd)}")
    if dry_run:
        return True
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        log(f"Command failed ({r.returncode}): {r.stderr.strip()[:200]}")
        return False
    return True


def erase(dry_run=False):
    parts = detect_frp_partitions()
    if not parts:
        if dry_run:
            log("DRY-RUN: no device, using default frp,persistence")
            parts = ["frp", "persistence"]
        else:
            log("No FRP-related partitions detected. Aborting.")
            return False
    log(f"Partitions to erase: {', '.join(parts)}")
    if not _run(["mtk", "e", ",".join(parts)], dry_run):
        return False
    return _run(["mtk", "reset"], dry_run)


def backup(out_dir=".", dry_run=False):
    parts = detect_frp_partitions()
    if not parts:
        parts = ["frp", "persistence"]
    return _run(["mtk", "r", ",".join(parts)], dry_run, timeout=180)
