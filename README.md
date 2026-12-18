# ⚡ Xiaomi Fastboot Flasher (`MI-Fastboot-ROM-Flasher`)

A fast, lightweight, cross-platform **Fastboot Flashing Utility (CLI + Desktop GUI + Windows EXE)** built for **Android (Termux / Termux:X11)**, **Linux**, and **Windows** — no expensive PC required!

Created by **Raw Android Tech** ([@android1tech2](https://youtube.com))

---

## 📦 Release Packages

| Package | Contents | Best For |
| :--- | :--- | :--- |
| **`Xiaomi_Fastboot_Flasher_CLI.zip`** | `main.py`, `flasher.py` | Termux, Linux & Windows Terminal users |
| **`Xiaomi_Fastboot_Flasher_GUI.zip`** | `main_gui.py`, `flasher.py` | Linux Desktop & Termux:X11 GUI users |
| **`Xiaomi_Fastboot_Flasher_Windows.zip`** | `Fastboot_Tool.exe` + Official Google `fastboot.exe` | Windows 7/10/11 (Zero setup, double-click & run) |

---

## ✨ Features
- **Single Partition Flasher:** Flash `boot`, `init_boot`, `recovery`, and `vbmeta` (with automatic `--disable-verity --disable-verification` flags).
- **A-Only & A/B Dual-Slot Support:** Flash to a single partition, Slot A (`_a`), Slot B (`_b`), or both slots simultaneously.
- **Full Fastboot ROM Flasher:** Automatically parses Xiaomi fastboot scripts (`flash_all.sh` / `.bat`, `flash_all_except_data_storage.sh` / `.bat`, and `flash_all_lock.sh` / `.bat`) with brick-prevention warnings.
- **One-Click Reboot Controls:** Dedicated buttons for **Reboot System**, **Reboot Recovery**, and **Reboot Bootloader**.

---

## 🚀 How to Run

### 1. Windows (`Xiaomi_Fastboot_Flasher_Windows.zip`)
1. Extract **`Xiaomi_Fastboot_Flasher_Windows.zip`**.
2. Double-click **`Fastboot_Tool.exe`** (official Google `fastboot.exe` and DLLs are already included in the folder).

### 2. GUI Mode on Android Termux:X11 & Linux (`Xiaomi_Fastboot_Flasher_GUI.zip`)
1. Extract **`Xiaomi_Fastboot_Flasher_GUI.zip`** and open a terminal inside the folder.
2. Install requirements:
   * **Termux:** `pkg install python python-tkinter android-tools -y`
   * **Linux / Ubuntu Chroot:** `sudo apt install python3 python3-tk android-tools-fastboot -y`
3. Launch the GUI:
   ```bash
   # On Termux:X11:
   DISPLAY=:0 python main_gui.py

   # On Linux Desktop:
   python3 main_gui.py
   

### 3. For Linux: (Ubuntu, Debian)
apt install adb && apt install fastboot && apt install python -y
sudo apt update && sudo apt install python3-tk -y

⚠️ Disclaimer:
Flashing firmware and locking bootloaders carry inherent risks. Always verify that you are flashing the correct region ROM for your device codename before locking the bootloader.
