import subprocess
from ..safety import log

def erase(dry_run=False):
    cmds = [
        ["termux-adb", "shell", "ls", "-l", "/dev/block/by-name/"],
        ["termux-adb", "shell", "dd", "if=/dev/zero", "of=/dev/block/by-name/frp"],
        ["termux-adb", "reboot"],
    ]
    for cmd in cmds:
        log(f"{'DRY-RUN would run' if dry_run else 'Running'}: {' '.join(cmd)}")
        if dry_run:
            continue
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            log(f"Command failed ({r.returncode}): {r.stderr.strip()[:200]}")
            return False
    return True
