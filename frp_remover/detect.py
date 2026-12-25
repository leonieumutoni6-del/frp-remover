import os
import platform
import shutil
import subprocess
import sys

IS_TERMUX = os.path.exists("/data/data/com.termux")


def run(cmd, timeout=30):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout + r.stderr
    except FileNotFoundError:
        return 127, f"{cmd[0]}: not installed"
    except subprocess.TimeoutExpired:
        return 124, "Command timed out"


def adb_cmd():
    return ["termux-adb"] if IS_TERMUX else ["adb"]


def mtk_cmd():
    if IS_TERMUX:
        wrapper = os.path.expanduser("~/.venv/bin/mtk")
        if os.path.exists(wrapper):
            return [wrapper]
    if shutil.which("mtk"):
        return ["mtk"]
    return [sys.executable, "-m", "mtkclient.mtk"]


def adb_devices():
    code, out = run(adb_cmd() + ["devices"])
    devices = []
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1] in ("device", "unauthorized", "offline"):
            devices.append({"serial": parts[0], "status": parts[1]})
    return devices


def usb_devices():
    if IS_TERMUX:
        code, out = run(["termux-usb", "-l"], 10)
        if code != 0:
            return []
        return [{"path": l.strip()} for l in out.splitlines() if l.strip().startswith("/dev/")]
    if platform.system() == "Linux" and shutil.which("lsusb"):
        code, out = run(["lsusb"], 5)
        if code == 0 and out.strip():
            return [{"path": line.strip()} for line in out.splitlines() if line.strip()]
    return []


def detect_routes():
    routes = {}
    usb = usb_devices()

    if IS_TERMUX and not usb:
        routes["mtk"] = {"available": False, "code": 0, "output": ""}
        routes["adb"] = {"available": False, "devices": []}
        routes["usb"] = {"available": False, "devices": []}
        return routes

    code, out = run(mtk_cmd() + ["printinfo"], 15)
    routes["mtk"] = {
        "available": code == 0 and any(k in out for k in ("BROM", "MTK", "Preloader", "MediaTek")),
        "code": code,
        "output": out.strip()[-200:]
    }

    adb = adb_devices()
    routes["adb"] = {
        "available": any(d["status"] == "device" for d in adb),
        "devices": adb
    }

    routes["usb"] = {
        "available": bool(usb),
        "devices": usb
    }
    return routes


def detect_chip():
    code, out = run(mtk_cmd() + ["printinfo"], 15)
    if code == 0 and any(k in out for k in ("BROM", "MTK", "Preloader", "MediaTek")):
        return "mtk", {"raw": out.strip()[-300:]}
    adb = adb_devices()
    if adb:
        serial = adb[0]["serial"]
        code, out = run(adb_cmd() + ["-s", serial, "shell", "getprop", "ro.hardware"], 10)
        hw = out.strip().lower()
        if "mtk" in hw or "mediatek" in hw:
            return "mtk", {"serial": serial, "ro.hardware": hw}
        return "adb", {"serial": serial, "ro.hardware": hw or "unknown"}
    return None, None


def print_detection(routes):
    for name, info in routes.items():
        status = "AVAILABLE" if info["available"] else "NOT DETECTED"
        print(f"{name.upper():8}: {status}")
        if info.get("output"):
            lines = [l for l in info["output"].splitlines() if l.strip()]
            if lines:
                print(f"          {lines[-1][:80]}")
