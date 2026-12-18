# ⚡ Raw Fastboot Tool (`MI-Fastboot-ROM-Flasher`)

A fast, lightweight, cross-platform **Fastboot Flashing Utility (CLI + Desktop GUI)** built for **Android (Termux / Termux:X11)**, **Linux**, and **Windows** — no expensive PC required!

Created by **Raw Android Tech** ([@android1tech2](https://youtube.com))

---

## ✨ Features
- **Single Partition Flasher:** Flash `boot`, `init_boot`, `recovery`, and `vbmeta` (with automatic `--disable-verity --disable-verification` flags).
- **A-Only & A/B Dual-Slot Support:** Flash to a single partition, Slot A (`_a`), Slot B (`_b`), or both slots simultaneously.
- **Full Fastboot ROM Flasher:** Automatically parses Xiaomi fastboot scripts (`flash_all.sh` / `.bat`, `flash_all_except_data_storage.sh` / `.bat`, and `flash_all_lock.sh` / `.bat`) with brick-prevention warnings.
- **One-Click Reboot Controls:** Dedicated buttons for **Reboot System**, **Reboot Recovery**, and **Reboot Bootloader**.
- **Multi-Edition Suite:**
  - `fas_gui.py` — Modern dark-mode Tkinter Desktop GUI (Windows, Linux & Termux:X11).
  - `fas_test_gui.py` — Built-in Simulator / Demo GUI to test workflows without a connected device.
  - `fas.py` & `flasher.py` — Lightweight Python CLI.
  - `fas.cpp` — Blazing-fast native C++ CLI binary.

---

## 🚀 How to Run

### 1. Windows (Pre-built EXE + Official Fastboot)
1. Go to the **[Actions](../../actions)** tab, open the latest successful workflow run, and download **`RawFastbootTool-Windows-Full`**.
2. Extract the ZIP (includes `RawFastbootTool.exe`, `fas_test_gui.exe`, and official Google `fastboot.exe`).
3. Double-click **`RawFastbootTool.exe`** (or **`fas_test_gui.exe`** for demo mode).

### 2. Android (Termux / Termux:X11)

pkg install python python-tkinter android-tools -y

# Run CLI Mode:
python fas.py

# Run GUI Mode (with Termux:X11 running):
DISPLAY=:0 python fas_gui.py

### 3. For Linux: (Ubuntu, Debian)
apt install adb && apt install fastboot && apt install python -y
sudo apt update && sudo apt install python3-tk -y

⚠️ Disclaimer:
Flashing firmware and locking bootloaders carry inherent risks. Always verify that you are flashing the correct region ROM for your device codename before locking the bootloader.
