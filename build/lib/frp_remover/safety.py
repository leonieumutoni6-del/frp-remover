import sys

CONFIRM_PHRASE = "I OWN THIS DEVICE"

def confirm_ownership():
    print("\n⚠️  WARNING: This will erase the FRP partition.")
    print("Only proceed if you OWN this device or have explicit authorization.")
    answer = input(f'Type "{CONFIRM_PHRASE}" to continue: ')
    if answer.strip().upper() != CONFIRM_PHRASE:
        print("Aborted. No changes made.")
        sys.exit(0)
    return True

def log(msg):
    print(f"[frp-remover] {msg}")
