import ipaddress
import platform
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from concurrent.futures import ThreadPoolExecutor


def ping(host):
    """
    Returns True if host responds to a ping request.
    """
    param = '-n' if platform.system().lower() == 'windows' else '-c'
    command = ['ping', param, '1', '-W', '1', host]
    return subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def scan_network(ip_entry, result_text, btn_scan):
    """
    Scans a network and updates the text area with active hosts.
    """
    network_input = ip_entry.get().strip()
    if not network_input:
        messagebox.showwarning("Input Error", "Please enter a network address.")
        return

    try:
        net = ipaddress.IPv4Network(network_input, strict=False)
    except ValueError as e:
        messagebox.showerror("Invalid CIDR", f"Error: {e}\nExample format: 192.168.1.0/24")
        return

    # Update UI state during scan
    btn_scan.config(state=tk.DISABLED, text="Scanning...")
    result_text.delete(1.0, tk.END)
    result_text.insert(tk.END, "Scanning in progress, please wait...\n")
    root.update_idletasks()

    active_hosts = []
    hosts = list(net.hosts())

    # Use threading to ping multiple hosts simultaneously
    with ThreadPoolExecutor(max_workers=50) as executor:
        results = executor.map(ping, [str(host) for host in hosts])

        for host, is_up in zip(hosts, results):
            if is_up:
                active_hosts.append(str(host))

    # Reset UI state and display results
    btn_scan.config(state=tk.NORMAL, text="Start Scan")

    result_text.delete(1.0, tk.END)
    if active_hosts:
        result_text.insert(tk.END, f"Found {len(active_hosts)} active hosts:\n\n")
        for host in active_hosts:
            result_text.insert(tk.END, f"{host}\n")
    else:
        result_text.insert(tk.END, "No active hosts found on this network.")


# --- GUI Setup ---
root = tk.Tk()
root.title("Scanet - Modern Network Scanner")
root.geometry("600x550")
root.minsize(500, 450)

# Configure Styling
style = ttk.Style(root)
style.theme_use("clam")  # 'clam', 'alt', 'default', or 'vista'/'clam' provide clean modern baselines

# Custom colors and fonts
PRIMARY_COLOR = "#2c3e50"
ACCENT_COLOR = "#18bc9c"
BG_COLOR = "#f8f9fa"

root.configure(bg=BG_COLOR)

style.configure(".", background=BG_COLOR, font=("Segoe UI", 10))
style.configure("TLabel", background=BG_COLOR, foreground=PRIMARY_COLOR, font=("Segoe UI", 11, "bold"))
style.configure("TButton", font=("Segoe UI", 10, "bold"), foreground="white", background=ACCENT_COLOR)
style.map("TButton", background=[('active', '#128f76')])

# Header Frame
header_frame = ttk.Frame(root, padding=20)
header_frame.pack(fill=tk.X)

title_label = ttk.Label(header_frame, text="Network Subnet Scanner", font=("Segoe UI", 18, "bold"),
                        foreground=PRIMARY_COLOR)
title_label.pack()

subtitle_label = ttk.Label(header_frame, text="Identify active IPv4 hosts on your local network", font=("Segoe UI", 10),
                           foreground="#7f8c8d")
subtitle_label.pack()

# Main Content Frame
content_frame = ttk.Frame(root, padding=20)
content_frame.pack(fill=tk.BOTH, expand=True)

# Input Field
lbl_ip = ttk.Label(content_frame, text="Enter Network Address (CIDR Notation with host bit set to 0):")
lbl_ip.pack(anchor=tk.W, pady=(0, 5))

ip_entry = ttk.Entry(content_frame, font=("Segoe UI", 11), width=30)
ip_entry.insert(0, "192.168.1.0/24")
ip_entry.pack(fill=tk.X, pady=(0, 15))

# Scan Button
btn_scan = ttk.Button(content_frame, text="Start Scan", command=lambda: scan_network(ip_entry, result_text, btn_scan))
btn_scan.pack(pady=(0, 20))

# Results Area
lbl_results = ttk.Label(content_frame, text="Scan Results:")
lbl_results.pack(anchor=tk.W, pady=(0, 5))

result_text = ScrolledText(
    content_frame,
    wrap=tk.WORD,
    bg="#ffffff",
    fg="#333333",
    font=("Consolas", 11),
    relief=tk.FLAT,
    bd=0,
    padx=10,
    pady=10
)
result_text.pack(fill=tk.BOTH, expand=True)

# Adding a subtle border/shadow effect using a frame around ScrolledText
result_container = ttk.Frame(content_frame)
# (Alternatively, pack result_text directly inside content_frame or a styled frame for a cleaner border).

root.mainloop()