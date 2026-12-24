
import subprocess

def run(cmd, timeout=30):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout + r.stderr
    except FileNotFoundError:
        return 127, f"{cmd[0]}: not installed"
    except subprocess.TimeoutExpired:
        return 124, "Command timed out"

def adb_devices():
    code, out = run(["termux-adb", "devices"])
    devices = []
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1] in ("device", "unauthorized", "offline"):
            devices.append({"serial": parts[0], "status": parts[1]})
    return devices

def usb_devices():
    code, out = run(["termux-usb", "-l"], 10)
    if code != 0:
        return []
    devices = []
    for line in out.splitlines():
        path = line.strip()
        if path.startswith("/dev/"):
            devices.append({"path": path})
    return devices

def detect_routes():
    routes = {}

    # short-circuit: skip slow mtk probe if no USB device
    usb = usb_devices()
    if not usb:
        routes["mtk"] = {"available": False, "code": 0, "output": ""}
        routes["adb"] = {"available": False, "devices": []}
        routes["usb"] = {"available": False, "devices": []}
        return routes
    code, out = run(["mtk", "printinfo"], 5)
    routes["mtk"] = {
        "available": code == 0 and any(k in out for k in ("BROM", "MTK", "Preloader", "MediaTek")),
        "code": code,
        "output": out.strip()[-200:]
    }
    adb = adb_devices()
    routes["adb"] = {"available": any(d["status"] == "device" for d in adb), "devices": adb}
    usb = usb_devices()
    routes["usb"] = {"available": bool(usb), "devices": usb}
    return routes

def detect_chip():
    code, out = run(["mtk", "printinfo"], 5)
    if code == 0 and any(k in out for k in ("BROM", "MTK", "Preloader", "MediaTek")):
        return "mtk", {"raw": out.strip()[-300:]}
    adb = adb_devices()
    if adb:
        serial = adb[0]["serial"]
        code, out = run(["termux-adb", "-s", serial, "shell", "getprop", "ro.hardware"], 10)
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
