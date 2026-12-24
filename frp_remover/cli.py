import argparse
import os
import sys
from . import __version__
from .detect import detect_routes, print_detection
from .safety import confirm_ownership, log
from .routes import mtk, adb

def main():
    # Make ~/.venv/bin visible so `mtk` (MTKClient) is found
    os.environ["PATH"] = os.path.expanduser("~/.venv/bin") + ":" + os.environ.get("PATH", "")

    p = argparse.ArgumentParser(prog="frp-remover", description="FRP partition remover for devices you own (Termux).")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    p.add_argument("--detect", action="store_true")
    p.add_argument("--erase", action="store_true")
    p.add_argument("--backup", action="store_true")
    p.add_argument("--route", choices=["mtk", "adb"])
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    if not any([args.detect, args.erase, args.backup]):
        p.print_help()
        return

    log(f"frp-remover {__version__} {'(DRY-RUN)' if args.dry_run else ''}")

    route = args.route
    if args.detect or args.erase:
        log("Detecting connected device...")
        routes = detect_routes()
        print_detection(routes)
        if args.detect and not args.erase:
            return
        if not route:
            if routes["mtk"]["available"]:
                route = "mtk"
            elif routes["adb"]["available"]:
                route = "adb"
            else:
                log("No supported device detected.")
                sys.exit(1)
        if not routes.get(route, {}).get("available", False) and not args.dry_run:
            log(f"Route '{route}' is not available. Aborting.")
            sys.exit(1)
    else:
        route = route or "mtk"

    if args.backup:
        log("Backing up partitions...")
        ok = mtk.backup(dry_run=args.dry_run) if route == "mtk" else False
        if not ok:
            log("Backup failed. Aborting.")
            sys.exit(1)

    if args.erase:
        confirm_ownership()
        log(f"Erasing FRP via route '{route}'...")
        ok = mtk.erase(dry_run=args.dry_run) if route == "mtk" else adb.erase(dry_run=args.dry_run)
        if ok:
            log("Done. Target device should reboot with FRP removed.")
        else:
            log("Erase failed. See errors above.")
            sys.exit(1)

if __name__ == "__main__":
    main()
