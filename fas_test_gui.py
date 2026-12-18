import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import time
import os

root = tk.Tk()
root.title("⚡ Raw Fastboot Tool — DEMO / TEST MODE")
root.geometry("620x540")
root.configure(bg="#181a1f")

def log(msg):
    console.insert(tk.END, msg + "\n")
    console.see(tk.END)

def fake_fb(args):
    time.sleep(0.25)
    cmd = " ".join(args)
    if args[0] == "devices":
        return "a1b2c3d4\tfastboot", 0
    elif args[0] == "reboot":
        target = args[1] if len(args) > 1 else "system"
        return f"Rebooting into {target}...\nFinished. Total time: 0.052s", 0
    else:
        part = args[-2] if len(args) >= 2 else "partition"
        return f"Sending '{part}' (4096 KB) OKAY [ 0.118s ]\nWriting '{part}' OKAY [ 0.084s ]\nFinished. Total time: 0.210s", 0

def refresh_device():
    status_lbl.config(text="● Status: Fastboot Device Connected! (SIMULATED)", fg="#98c379")
    info_lbl.config(text="Product: whyred (Redmi Note 5 Pro)  |  Bootloader: Unlocked  |  Layout: A-Only")
    log("[+] Demo Device Connected: whyred (A-Only, BL: Unlocked)")

# Top Header
top_frame = tk.Frame(root, bg="#21252b", pady=10, padx=12)
top_frame.pack(fill="x")
tk.Label(top_frame, text="⚡ Raw Fastboot Tool (Demo Simulator)", font=("Arial", 14, "bold"), bg="#21252b", fg="#61afef").pack(anchor="w")
status_lbl = tk.Label(top_frame, text="● Status: Checking...", font=("Arial", 10, "bold"), bg="#21252b", fg="#e5c07b")
status_lbl.pack(anchor="w", pady=(4, 0))
info_lbl = tk.Label(top_frame, text="Product: N/A  |  Bootloader: N/A  |  Layout: N/A", font=("Arial", 9), bg="#21252b", fg="#abb2bf")
info_lbl.pack(anchor="w")
tk.Button(top_frame, text="Refresh Device", command=refresh_device, bg="#3b82f6", fg="white", relief="flat", padx=10).pack(anchor="e", pady=(4, 0))

# Tabs
tabs = ttk.Notebook(root)
tab_part = tk.Frame(tabs, bg="#282c34", padx=12, pady=12)
tab_rom = tk.Frame(tabs, bg="#282c34", padx=12, pady=12)
tabs.add(tab_part, text="Single Partition")
tabs.add(tab_rom, text="Full ROM (flash_all)")
tabs.pack(fill="x", padx=10, pady=8)

# Tab 1: Single Partition
part_var = tk.StringVar(value="boot")
slot_var = tk.StringVar(value="a_only")
img_entry = tk.Entry(tab_part, width=42, bg="#181a1f", fg="white", insertbackground="white")
img_entry.insert(0, "D:\\boot.img")

tk.Label(tab_part, text="Partition:", bg="#282c34", fg="white").grid(row=0, column=0, sticky="w")
ttk.Combobox(tab_part, textvariable=part_var, values=["boot", "init_boot", "recovery", "vbmeta"], state="readonly", width=18).grid(row=0, column=1, pady=5, sticky="w")

tk.Label(tab_part, text="Slot Mode:", bg="#282c34", fg="white").grid(row=1, column=0, sticky="w")
ttk.Combobox(tab_part, textvariable=slot_var, values=["a_only", "both (_a & _b)", "slot_a", "slot_b"], state="readonly", width=18).grid(row=1, column=1, pady=5, sticky="w")

tk.Label(tab_part, text="Image File:", bg="#282c34", fg="white").grid(row=2, column=0, sticky="w")
img_entry.grid(row=2, column=1, pady=5, padx=(0, 6))
tk.Button(tab_part, text="Browse", command=lambda: (img_entry.delete(0, tk.END), img_entry.insert(0, filedialog.askopenfilename() or "D:\\boot.img")), bg="#4b5263", fg="white", relief="flat").grid(row=2, column=2)

def flash_single():
    path = img_entry.get().strip() or "boot.img"
    part = part_var.get()
    mode = slot_var.get()
    prefix = ["--disable-verity", "--disable-verification", "flash"] if part == "vbmeta" else ["flash"]
    targets = [part] if mode == "a_only" else ([f"{part}_a", f"{part}_b"] if "both" in mode else [f"{part}_a" if mode == "slot_a" else f"{part}_b"])
    def task():
        for t in targets:
            log(f"> fastboot {' '.join(prefix + [t, path])}")
            out, _ = fake_fb(prefix + [t, path])
            log(out)
    threading.Thread(target=task, daemon=True).start()

tk.Button(tab_part, text="Flash Partition", command=flash_single, bg="#2ea043", fg="white", font=("Arial", 10, "bold"), relief="flat", pady=6).grid(row=3, column=0, columnspan=3, sticky="ew", pady=(10, 0))

# Tab 2: Full ROM
script_var = tk.StringVar(value="flash_all.bat")
rom_entry = tk.Entry(tab_rom, width=42, bg="#181a1f", fg="white", insertbackground="white")
rom_entry.insert(0, "D:\\whyred_global_images")

tk.Label(tab_rom, text="Flash Script:", bg="#282c34", fg="white").grid(row=0, column=0, sticky="w")
ttk.Combobox(tab_rom, textvariable=script_var, values=["flash_all.bat", "flash_all_except_data_storage.bat", "flash_all_lock.bat"], state="readonly", width=30).grid(row=0, column=1, pady=5, sticky="w")

tk.Label(tab_rom, text="ROM Folder:", bg="#282c34", fg="white").grid(row=1, column=0, sticky="w")
rom_entry.grid(row=1, column=1, pady=5, padx=(0, 6))
tk.Button(tab_rom, text="Browse", command=lambda: (rom_entry.delete(0, tk.END), rom_entry.insert(0, filedialog.askdirectory() or "D:\\whyred_rom")), bg="#4b5263", fg="white", relief="flat").grid(row=1, column=2)

def flash_full_rom():
    folder = rom_entry.get().strip() or "D:\\whyred_rom"
    sc = script_var.get()
    if "lock" in sc and not messagebox.askyesno("WARNING", "Demo Warning: Locking bootloader on wrong region ROM bricks device! Continue?"):
        return
    demo_parts = ["xbl", "abl", "tz", "boot", "system", "vendor", "userdata"] if "except" not in sc else ["xbl", "abl", "tz", "boot", "system", "vendor"]
    def task():
        log(f"[*] Simulating {sc} from {folder}...")
        for p in demo_parts:
            log(f"> fastboot flash {p} {folder}\\images\\{p}.img")
            out, _ = fake_fb(["flash", p, f"{p}.img"])
            log(out)
        if "lock" in sc:
            log("> fastboot oem lock")
            log("OKAY [ 0.041s ]")
        log("[+] Demo Full ROM Flashed Successfully!")
    threading.Thread(target=task, daemon=True).start()

tk.Button(tab_rom, text="Start Full ROM Flash", command=flash_full_rom, bg="#da3633", fg="white", font=("Arial", 10, "bold"), relief="flat", pady=6).grid(row=2, column=0, columnspan=3, sticky="ew", pady=(10, 0))

# Console Log (Fixed height so Reboot buttons stay visible!)
console = tk.Text(root, height=7, bg="#0d1117", fg="#98c379", font=("Consolas", 9), relief="flat", padx=8, pady=8)
console.pack(fill="x", padx=10, pady=(0, 8))

# 3 Reboot Buttons Bar
reb_frame = tk.Frame(root, bg="#181a1f")
reb_frame.pack(fill="x", padx=10, pady=(0, 10))
tk.Button(reb_frame, text="Reboot System", command=lambda: threading.Thread(target=lambda: log(fake_fb(["reboot"])[0]), daemon=True).start(), bg="#2ea043", fg="white", font=("Arial", 9, "bold"), relief="flat", pady=6).pack(side="left", expand=True, fill="x", padx=(0, 4))
tk.Button(reb_frame, text="Reboot Recovery", command=lambda: threading.Thread(target=lambda: log(fake_fb(["reboot", "recovery"])[0]), daemon=True).start(), bg="#3b82f6", fg="white", font=("Arial", 9, "bold"), relief="flat", pady=6).pack(side="left", expand=True, fill="x", padx=4)
tk.Button(reb_frame, text="Reboot Bootloader", command=lambda: threading.Thread(target=lambda: log(fake_fb(["reboot", "bootloader"])[0]), daemon=True).start(), bg="#8957e5", fg="white", font=("Arial", 9, "bold"), relief="flat", pady=6).pack(side="left", expand=True, fill="x", padx=(4, 0))

refresh_device()
root.mainloop()

