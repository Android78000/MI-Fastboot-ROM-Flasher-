import subprocess
import os
import sys
import time
from flasher import flash_menu

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"

spinner = "|/-\\"

def check_mode():
    wait = f"\r{CYAN}Waiting for device...{RESET}"
    while True:
        for char in spinner:
            process = subprocess.Popen(['fastboot', 'devices'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="UTF-8", errors="ignore")
            read = process.stdout.readline()
            time.sleep(0.2)
            sys.stdout.write(wait + char + "\r")
            sys.stdout.flush()

            if "fastboot" in read:
                print(f"\n{GREEN}[+] Device connected!{RESET}")
                return

def get_product():
    running = "Getting product...."
    pro2 = subprocess.Popen(['fastboot', 'getvar', 'product'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="UTF-8", errors="ignore")

    for char in spinner:
        sys.stdout.write(running + char + "\r")
        sys.stdout.flush()
        time.sleep(0.2)

    product = pro2.stderr.readline().replace("product:", "").strip()
    print(f"\n{CYAN}[*] Product Connected: {product}{RESET}")

def check_unlock_state():
    checking = f"{YELLOW}[!] Checking Bootloader Status...{RESET}"
    pro3 = subprocess.Popen(['fastboot', 'getvar', 'unlocked'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="UTF-8", errors="ignore")

    for char in spinner:
        sys.stdout.write(checking + char + "\r")
        sys.stdout.flush()
        time.sleep(0.2)

    status = pro3.stderr.readline()

    if "yes" in status:
        print(f"\n{GREEN}[+] Device's Bootloader is already unlocked!{RESET}")
    else:
        print(f"\n{RED}[X] Device's Bootloader is locked. Please unlock it first.{RESET}")
        sys.exit(0)

def get_slot():
    getting = "Checking slot...."
    pro4 = subprocess.Popen(['fastboot', 'getvar', 'current-slot'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="UTF-8", errors="ignore")

    for char in spinner:
        sys.stdout.write(getting + char + "\r")
        sys.stdout.flush()
        time.sleep(0.2)

    slot = pro4.stderr.read()

    if "current-slot: a" in slot or "current-slot: b" in slot:
        print("\nA/B Device Detected!")
        return "a/b"
    else:
        print("\nA-only Device Detected!")
        return "a_only"

try:
    check_mode()
    get_product()
    check_unlock_state()
    layout = get_slot()
    flash_menu(layout)
except KeyboardInterrupt:
    print("\nExiting....")
    sys.exit(0)

