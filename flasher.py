import subprocess
import os
import sys
import time

spinner = "|/-\\"

r = "\033[91m"
g = "\033[92m"
y = "\033[93m"
c = "\033[96m"
end = "\033[0m"

def ask_reboot():
    while True:
        reboot = input("\nDo you want to reboot your device (y or n): ").strip().lower()
        if reboot == "y":
            pro9 = subprocess.Popen(['fastboot', 'reboot'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="UTF-8", errors="ignore")
            for char in spinner:
                rebooting = "Rebooting device... "
                sys.stdout.write(rebooting + char + "\r")
                sys.stdout.flush()
                time.sleep(0.2)

            rebooted = pro9.stderr.read()
            if "FAILED" not in rebooted:
                print(f"\n{g}Rebooted device successfully!{end}")
                sys.exit(0)
            else:
                print(f"\n{r}Rebooting device failed. Check the logs written on the screen.{end}")
                print(rebooted.strip())
                sys.exit(0)
        elif reboot == "n":
            print("\nExiting....")
            sys.exit(0)
        else:
            print(f"{r}Invalid option selected, please select a valid option.{end}")

def flash_image(partition, layout):
    img_path = input(f"\nEnter {partition} image path: ").strip()
    if os.path.exists(img_path):
        print(f"{g}{partition} image found! Flashing will begin now.{end}")

        # VBMeta ke liye special disable-verity flags
        if partition == "vbmeta":
            cmd_prefix = ['fastboot', '--disable-verity', '--disable-verification', 'flash']
        else:
            cmd_prefix = ['fastboot', 'flash']

        if layout == "a_only":
            pro8 = subprocess.Popen(cmd_prefix + [partition, img_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="UTF-8", errors="ignore")
            for char in spinner:
                flashing = f"Flashing {partition} image.... "
                sys.stdout.write(flashing + char + "\r")
                sys.stdout.flush()
                time.sleep(0.2)
            flashed = pro8.stderr.read()
            if "FAILED" not in flashed:
                print(f"\n{g}{partition} image flashing successful.{end}")
                ask_reboot()
            else:
                print(f"\n{r}{partition} image flashing failed. Exiting...{end}")
                print(flashed.strip())
                sys.exit(0)

        elif layout == "a/b":
            slot_choice = input(f"Do you want to flash {partition} on both slots? (y or n): ").strip().lower()
            if slot_choice == "y":
                pro7_a = subprocess.Popen(cmd_prefix + [f'{partition}_a', img_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="UTF-8", errors="ignore")
                for char in spinner:
                    flashing_both_slots = f"Flashing {partition} image on both slots.... "
                    sys.stdout.write(flashing_both_slots + char + "\r")
                    sys.stdout.flush()
                    time.sleep(0.2)
                pro7_b = subprocess.Popen(cmd_prefix + [f'{partition}_b', img_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="UTF-8", errors="ignore")
                flashed_both_slots = pro7_a.stderr.read() + pro7_b.stderr.read()

                if "FAILED" not in flashed_both_slots:
                    print(f"\n{g}{partition} image flashing on both slots successful.{end}")
                    ask_reboot()
                else:
                    print(f"\n{r}{partition} image flash failed. Please check the logs written on the screen{end}")
                    print(flashed_both_slots.strip())
                    sys.exit(0)

            elif slot_choice == "n":
                which_slot = input("In which slot do you want to flash? (a or b): ").strip().lower()
                if which_slot == "a":
                    pro6 = subprocess.Popen(cmd_prefix + [f'{partition}_a', img_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="UTF-8", errors="ignore")
                    for char in spinner:
                        flashing_slot_a = f"Flashing {partition} image on slot _a..... "
                        sys.stdout.write(flashing_slot_a + char + "\r")
                        sys.stdout.flush()
                        time.sleep(0.2)
                    flashed_slot_a = pro6.stderr.read()
                    if "FAILED" not in flashed_slot_a:
                        print(f"\n{g}{partition} image flashing on slot _a successful.{end}")
                        ask_reboot()
                    else:
                        print(f"\n{r}{partition} image flashing on slot _a failed. Please check the log written on the screen{end}")
                        print(flashed_slot_a.strip())
                        sys.exit(0)

                elif which_slot == "b":
                    pro5 = subprocess.Popen(cmd_prefix + [f'{partition}_b', img_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="UTF-8", errors="ignore")
                    for char in spinner:
                        flashing_slot_b = f"Flashing {partition} image on slot _b.... "
                        sys.stdout.write(flashing_slot_b + char + "\r")
                        sys.stdout.flush()
                        time.sleep(0.2)
                    flashed_slot_b = pro5.stderr.read()
                    if "FAILED" not in flashed_slot_b:
                        print(f"\n{g}{partition} image flashing on slot _b successful.{end}")
                        ask_reboot()
                    else:
                        print(f"\n{r}{partition} image flashing failed on slot _b. Please check the logs written on the screen{end}")
                        print(flashed_slot_b.strip())
                        sys.exit(0)
    else:
        print(f"{r}{partition} image not found in {img_path}{end}")
        sys.exit(0)

def read_script(script_path, rom_dir):
    commands = []
    with open(script_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if line.startswith("fastboot") and ("flash " in line or "erase " in line or "set_active " in line or "oem lock" in line):
                clean_cmd = (line.replace("$*", "")
                                 .replace("%*", "")
                                 .replace("`dirname $0`", rom_dir)
                                 .replace("%~dp0", rom_dir + os.sep)
                                 .replace("|| exit 1", "")
                                 .replace("|| @echo", "")
                                 .strip())
                commands.append(clean_cmd)
    return commands

def flash_all():
    print(f"{c}1. Flash all and wipe userdata.{end}")
    print(f"{c}2. Flash all without wiping userdata.{end}")
    print(f"{r}3. Flash all and lock bootloader. Wrong region ROMs can brick your device{end}")
    choice = input("Enter your choice:  ")
    rom_dir = input("\nEnter extracted ROM directory's path here:  ").strip()
    
    if not os.path.exists(rom_dir):
        print(f"{g}{rom_dir} not found! Aborting{end}")
        sys.exit(0)
    
    if choice == "1":
        script_name = "flash_all.sh"
    elif choice == "2":
        script_name = "flash_all_except_data_storage.sh"
    elif choice == "3":
        confirm = input(f"{r}Are you 100% sure you want to LOCK bootloader? (y/n): {end}").strip().lower()
        if confirm != "y":
            print("Cancelled!")
            return
        script_name = "flash_all_lock.sh"
    else:
        print(f"{r}Invalid choice!{end}")
        return

    script_path = os.path.join(rom_dir, script_name)
    if not os.path.exists(script_path):
        print(f"{r}{script_name} not found inside {rom_dir}!{end}")
        return

    commands = read_script(script_path, rom_dir)
    print(f"\n{g}Found {len(commands)} commands! Starting Full ROM Flash...{end}")

    for cmd in commands:
        print(f"{y}Running: {cmd}{end}")
        res = subprocess.run(cmd.split(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="UTF-8", errors="ignore")
        if res.returncode != 0:
            print(f"{r}Flashing Failed! Error:\n{res.stderr.strip()}{end}")
            sys.exit(0)

    print(f"\n{g}Full ROM Flashed Successfully!{end}")
    ask_reboot()

def flash_menu(layout):
    while True:
        print(f"\n{c}1. Flash Boot Image{end}")
        print(f"{c}2. Flash Init_Boot Image{end}")
        print(f"{c}3. Flash Recovery Image{end}")
        print(f"{c}4. Flash VBMeta Image (Disable Verity){end}")
        print(f"{y}5. Flash All{end}")
        print(f"{r}6. Exit{end}")

        choice = input("\nEnter your choice (1-6): ").strip()

        if choice == "1":
            flash_image("boot", layout)
        elif choice == "2":
            flash_image("init_boot", layout)
        elif choice == "3":
            flash_image("recovery", layout)
        elif choice == "4":
            flash_image("vbmeta", layout)
        elif choice == "5":
            flash_all()
        elif choice == "6":
            print("Exiting....")
            sys.exit(0)
        else:
            print(f"{r}Invalid choice! Please select 1 to 6.{end}")
