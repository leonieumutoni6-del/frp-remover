# frp-remover

FRP partition remover for devices you own, running in Termux on Android.

## Status: v0.1.0 — early / dry-run tested only

This tool is **not** a universal FRP bypass. It supports specific routes:

| Route | Chips | Requirements | Status |
|-------|-------|--------------|--------|
| MediaTek BROM | MediaTek | Target in BROM mode via USB OTG | Code complete, untested on hardware |
| ADB | Any | Target boots + USB debugging on + root/custom recovery | Code complete, untested |

## Requirements

- Termux (install from F-Droid, **not** Play Store)
- Second Android phone as the target, connected via USB OTG
- MTKClient-NoRoot-Termux clone at ~/my-new-project/MTKClient-NoRoot-Termux
- termux-adb (optional, for the ADB route)

## Install

```bash
git clone https://github.com/ACTUAL_USERNAME/frp-remover.git
cd frp-remover
./install.sh
```

## Usage

```bash
frp-remover --detect --dry-run
frp-remover --erase --route mtk --dry-run
frp-remover --erase --route mtk
```

## Legal

Only use on devices you own or have explicit authorization to repair. FRP is an anti-theft mechanism; bypassing it on unauthorized devices may violate local law.
