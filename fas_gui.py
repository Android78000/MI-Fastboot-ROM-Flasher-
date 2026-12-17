import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import threading
import os
from flasher import read_script

root = tk.Tk()
root.title("Raw Fastboot Tool — GUI")
root.geometry("620x520")
root.configure(bg="#181a1f")

def log(msg):
    console.insert(tk.END, msg + "\n")
    console.see(tk.END)

def run_fb(args):
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    res = subprocess.run(["fastboot"] + args, capture_output=True, text=True, errors="ignore", creationflags=flags)
    return (res.stdout + "\n" + res.stderr).strip(), res.returncode

def refresh_device():
    dev_out, _ = run_fb(["devices"])
    if "fastboot" not in dev_out:
        status_lbl.config(text="● Status: Waiting for Fastboot Device...", fg="#e06c75")
        info_lbl.config(text="Product: N/A  |  Bootloader: N/A  |  Layout: N/A")
        return
    prod, _ = run_fb(["getvar", "product"])
    prod = prod.replace("product:", "").split("Finished")[0].strip()
    unl, _ = run_fb(["getvar", "unlocked"])
    unlocked = "Unlocked" if "yes" in unl else "Locked"
    sl, _ = run_fb(["getvar", "current-slot"])
    slot = "A/B" if ("current-slot: a" in sl or "current-slot: b" in sl) else "A-Only"
    status_lbl.config(text="● Status: Fastboot Device Connected!", fg="#98c379")
    info_lbl.config(text=f"Product: {prod}  |  Bootloader: {unlocked}  |  Layout: {slot}")
    log(f"[+] Connected: {prod} ({slot}, BL: {unlocked})")
# Top Header
top_frame = tk.Frame(root, bg="#21252b", pady=10, padx=12)
top_frame.pack(fill="x")
tk.Label(top_frame, text="⚡ Raw Fastboot Tool", font=("Arial", 14, "bold"), bg="#21252b", fg="#61afef").pack(anchor="w")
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
img_entry = tk.Entry(tab_part, width=45, bg="#181a1f", fg="white", insertbackground="white")

tk.Label(tab_part, text="Partition:", bg="#282c34", fg="white").grid(row=0, column=0, sticky="w")
ttk.Combobox(tab_part, textvariable=part_var, values=["boot", "init_boot", "recovery", "vbmeta"], state="readonly", width=18).grid(row=0, column=1, pady=5, sticky="w")

tk.Label(tab_part, text="Slot Mode:", bg="#282c34", fg="white").grid(row=1, column=0, sticky="w")
ttk.Combobox(tab_part, textvariable=slot_var, values=["a_only", "both (_a & _b)", "slot_a", "slot_b"], state="readonly", width=18).grid(row=1, column=1, pady=5, sticky="w")

tk.Label(tab_part, text="Image File:", bg="#282c34", fg="white").grid(row=2, column=0, sticky="w")
img_entry.grid(row=2, column=1, pady=5, padx=(0, 6))
tk.Button(tab_part, text="Browse", command=lambda: (img_entry.delete(0, tk.END), img_entry.insert(0, filedialog.askopenfilename())), bg="#4b5263", fg="white", relief="flat").grid(row=2, column=2)

def flash_single():
    path = img_entry.get().strip()
    part = part_var.get()
    mode = slot_var.get()
    if not os.path.exists(path):
        messagebox.showerror("Error", "Image file not found!")
        return
    prefix = ["--disable-verity", "--disable-verification", "flash"] if part == "vbmeta" else ["flash"]
    targets = [part] if mode == "a_only" else ([f"{part}_a", f"{part}_b"] if "both" in mode else [f"{part}_a" if mode == "slot_a" else f"{part}_b"])
    def task():
        for t in targets:
            log(f"> fastboot {' '.join(prefix + [t, path])}")
            out, _ = run_fb(prefix + [t, path])
            log(out)
    threading.Thread(target=task, daemon=True).start()

tk.Button(tab_part, text="Flash Partition", command=flash_single, bg="#2ea043", fg="white", font=("Arial", 10, "bold"), relief="flat", pady=6).grid(row=3, column=0, columnspan=3, sticky="ew", pady=(10, 0))

# Tab 2: Full ROM
ext = "bat" if os.name == "nt" else "sh"
script_var = tk.StringVar(value=f"flash_all.{ext}")
rom_entry = tk.Entry(tab_rom, width=45, bg="#181a1f", fg="white", insertbackground="white")

tk.Label(tab_rom, text="Flash Script:", bg="#282c34", fg="white").grid(row=0, column=0, sticky="w")
ttk.Combobox(tab_rom, textvariable=script_var, values=[f"flash_all.{ext}", f"flash_all_except_data_storage.{ext}", f"flash_all_lock.{ext}"], state="readonly", width=30).grid(row=0, column=1, pady=5, sticky="w")

tk.Label(tab_rom, text="ROM Folder:", bg="#282c34", fg="white").grid(row=1, column=0, sticky="w")
rom_entry.grid(row=1, column=1, pady=5, padx=(0, 6))
tk.Button(tab_rom, text="Browse", command=lambda: (rom_entry.delete(0, tk.END), rom_entry.insert(0, filedialog.askdirectory())), bg="#4b5263", fg="white", relief="flat").grid(row=1, column=2)

def flash_full_rom():
    folder = rom_entry.get().strip()
    sc = script_var.get()
    sc_path = os.path.join(folder, sc)
    if not os.path.exists(sc_path):
        messagebox.showerror("Error", f"{sc} not found in folder!")
        return
    if "lock" in sc and not messagebox.askyesno("WARNING", "Locking bootloader on wrong region ROM will BRICK your device! Continue?"):
        return
    cmds = read_script(sc_path, folder)
    def task():
        log(f"[*] Running {len(cmds)} commands from {sc}...")
        for cmd in cmds:
            log(f"> {cmd}")
            flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            res = subprocess.run(cmd.split(), capture_output=True, text=True, errors="ignore", creationflags=flags)
            log((res.stdout + res.stderr).strip())
            if res.returncode != 0:
                log("[X] Flashing Failed! Aborting...")
                return
        log("[+] Full ROM Flashed Successfully!")
    threading.Thread(target=task, daemon=True).start()

tk.Button(tab_rom, text="Start Full ROM Flash", command=flash_full_rom, bg="#da3633", fg="white", font=("Arial", 10, "bold"), relief="flat", pady=6).grid(row=2, column=0, columnspan=3, sticky="ew", pady=(10, 0))

# Console & Reboot
console = tk.Text(root, height=7, bg="#0d1117", fg="#98c379", font=("Consolas", 9), relief="flat", padx=8, pady=8)
console.pack(fill="x", padx=10, pady=(0, 8))

reb_frame = tk.Frame(root, bg="#181a1f")
reb_frame.pack(fill="x", padx=10, pady=(0, 10))
tk.Button(reb_frame, text="Reboot System", command=lambda: threading.Thread(target=lambda: log(run_fb(["reboot"])[0]), daemon=True).start(), bg="#2ea043", fg="white", font=("Arial", 9, "bold"), relief="flat", pady=6).pack(side="left", expand=True, fill="x", padx=(0, 4))
tk.Button(reb_frame, text="Reboot Recovery", command=lambda: threading.Thread(target=lambda: log(run_fb(["reboot", "recovery"])[0]), daemon=True).start(), bg="#3b82f6", fg="white", font=("Arial", 9, "bold"), relief="flat", pady=6).pack(side="left", expand=True, fill="x", padx=4)
tk.Button(reb_frame, text="Reboot Bootloader", command=lambda: threading.Thread(target=lambda: log(run_fb(["reboot", "bootloader"])[0]), daemon=True).start(), bg="#8957e5", fg="white", font=("Arial", 9, "bold"), relief="flat", pady=6).pack(side="left", expand=True, fill="x", padx=(4, 0))

refresh_device()
root.mainloop()
