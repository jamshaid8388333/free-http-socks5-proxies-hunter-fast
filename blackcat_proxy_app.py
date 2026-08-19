from __future__ import annotations

import concurrent.futures as cf
import ipaddress
import queue
import re
import threading
import time
import tkinter as tk
from dataclasses import dataclass
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from urllib.request import ProxyHandler, Request, build_opener, urlopen

APP_NAME = "Free Fastest Working Proxies Hunter"
HELP_HANDLE = "blackcat372372"
USER_AGENT = "Blackcat-Proxy-Studio/1.0"
CHECK_URLS = (
    "http://api.ipify.org?format=text",
    "https://api.ipify.org?format=text",
    "http://example.com/",
)
FEEDS = {
    "HTTP": [
        "https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/protocols/http/data.txt",
        "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt",
        "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
        "https://raw.githubusercontent.com/iplocate/free-proxy-list/main/protocols/http.txt",
        "https://raw.githubusercontent.com/VPSLabCloud/VPSLab-Free-Proxy-List/main/http_all.txt",
        "https://raw.githubusercontent.com/VPSLabCloud/VPSLab-Free-Proxy-List/main/http_ssl.txt",
    ],
    "SOCKS4": [
        "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks4.txt",
        "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks4.txt",
        "https://raw.githubusercontent.com/iplocate/free-proxy-list/main/protocols/socks4.txt",
    ],
    "SOCKS5": [
        "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks5.txt",
        "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks5.txt",
        "https://raw.githubusercontent.com/iplocate/free-proxy-list/main/protocols/socks5.txt",
    ],
}
PROXY_RE = re.compile(r"(?:(?:https?|socks[45])://)?(?P<host>[^:/\s]+):(?P<port>\d{1,5})", re.I)


@dataclass(frozen=True)
class WorkingProxy:
    address: str
    latency: float


def fetch_text(url: str, timeout: float = 20.0) -> str:
    try:
        request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/plain,*/*"})
        with urlopen(request, timeout=timeout) as response:
            return response.read().decode("utf-8", errors="ignore")
    except Exception:
        return ""


def parse_proxies(text: str) -> set[str]:
    found = set()
    for match in PROXY_RE.finditer(text):
        host = match.group("host").strip("[]")
        port = int(match.group("port"))
        if not 1 <= port <= 65535:
            continue
        try:
            ipaddress.ip_address(host)
        except ValueError:
            continue
        found.add(f"{host}:{port}")
    return found


def validate_http(host_port: str, timeout: float) -> WorkingProxy | None:
    proxy_url = f"http://{host_port}"
    opener = build_opener(ProxyHandler({"http": proxy_url, "https": proxy_url}))
    for target in CHECK_URLS:
        started = time.perf_counter()
        try:
            request = Request(target, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
            with opener.open(request, timeout=timeout) as response:
                if response.status == 200 and response.read(128):
                    return WorkingProxy(proxy_url, time.perf_counter() - started)
        except Exception:
            continue
    return None


def validate_socks(host_port: str, scheme: str, timeout: float) -> WorkingProxy | None:
    try:
        import socks  # PySocks; bundled when building the Windows executable.
    except ImportError:
        return None
    host, port_text = host_port.rsplit(":", 1)
    proxy_type = socks.SOCKS4 if scheme == "SOCKS4" else socks.SOCKS5
    for target in CHECK_URLS:
        started = time.perf_counter()
        try:
            parsed = target.split("://", 1)[1]
            target_host = parsed.split("/", 1)[0]
            target_path = "/" + parsed.split("/", 1)[1] if "/" in parsed else "/"
            sock = socks.socksocket()
            sock.set_proxy(proxy_type, host, int(port_text))
            sock.settimeout(timeout)
            sock.connect((target_host, 80 if target.startswith("http:") else 443))
            request = f"GET {target_path} HTTP/1.1\r\nHost: {target_host}\r\nConnection: close\r\n\r\n".encode()
            sock.sendall(request)
            data = sock.recv(256)
            sock.close()
            if b" 200 " in data or data.startswith(b"HTTP/1.1 200"):
                return WorkingProxy(f"{scheme.lower()}://{host_port}", time.perf_counter() - started)
        except Exception:
            try:
                sock.close()
            except Exception:
                pass
    return None


class BlackcatApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("980x700")
        self.minsize(850, 600)
        self.configure(bg="#0d1117")
        self.events: queue.Queue = queue.Queue()
        self.stop_event = threading.Event()
        self.worker_thread: threading.Thread | None = None
        self.output_dir = Path.cwd()
        self._build_style()
        self._build_ui()
        self.after(100, self._poll_events)

    def _build_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#0d1117")
        style.configure("Card.TFrame", background="#161b22")
        style.configure("TLabel", background="#0d1117", foreground="#e6edf3", font=("Segoe UI", 10))
        style.configure("Title.TLabel", background="#0d1117", foreground="#f778ba", font=("Segoe UI", 19, "bold"))
        style.configure("Brand.TLabel", background="#0d1117", foreground="#79c0ff", font=("Segoe UI", 19, "bold"))
        style.configure("Muted.TLabel", background="#0d1117", foreground="#8b949e", font=("Segoe UI", 9))
        style.configure("CardValue.TLabel", background="#161b22", foreground="#f0f6fc", font=("Segoe UI", 18, "bold"))
        style.configure("CardLabel.TLabel", background="#161b22", foreground="#8b949e", font=("Segoe UI", 9))
        style.configure("Accent.TButton", background="#238636", foreground="#ffffff", font=("Segoe UI", 10, "bold"), padding=10)
        style.map("Accent.TButton", background=[("active", "#2ea043"), ("disabled", "#30363d")])
        style.configure("Stop.TButton", background="#da3633", foreground="#ffffff", font=("Segoe UI", 10, "bold"), padding=9)
        style.map("Stop.TButton", background=[("active", "#f85149"), ("disabled", "#30363d")])
        style.configure("TEntry", fieldbackground="#21262d", foreground="#f0f6fc")
        style.configure("TCombobox", fieldbackground="#21262d", foreground="#f0f6fc")
        style.configure("Horizontal.TProgressbar", troughcolor="#21262d", background="#2ea043")

    def _build_ui(self):
        header = ttk.Frame(self)
        header.pack(fill="x", padx=24, pady=(22, 8))
        badge = tk.Frame(header, bg="#1f6feb", padx=12, pady=6)
        badge.pack(side="left", padx=(0, 14))
        tk.Label(badge, text="FPH", bg="#1f6feb", fg="#ffffff", font=("Segoe UI", 12, "bold")).pack()
        ttk.Label(header, text="FREE FASTEST", style="Title.TLabel").pack(side="left")
        ttk.Label(header, text="  WORKING PROXIES HUNTER", style="Brand.TLabel").pack(side="left")
        contact_badge = tk.Frame(header, bg="#21262d", padx=14, pady=8, highlightbackground="#58a6ff", highlightthickness=1)
        contact_badge.pack(side="right", pady=2)
        tk.Label(contact_badge, text="TELEGRAM HELP / CUSTOM SOFTWARE", bg="#21262d", fg="#8b949e", font=("Segoe UI", 8, "bold")).pack(anchor="e")
        tk.Label(contact_badge, text=f"@{HELP_HANDLE}", bg="#21262d", fg="#58a6ff", font=("Segoe UI", 12, "bold")).pack(anchor="e")
        tk.Button(contact_badge, text="COPY TELEGRAM", command=self.copy_handle, bg="#1f6feb", fg="#ffffff", activebackground="#388bfd", activeforeground="#ffffff", relief="flat", bd=0, padx=8, pady=3, font=("Segoe UI", 8, "bold")).pack(anchor="e", pady=(6, 0))
        ttk.Label(self, text="Developed by Black Cat • public-feed proxy collector • no API keys required", style="Muted.TLabel").pack(anchor="w", padx=26)

        controls = ttk.Frame(self, style="Card.TFrame", padding=18)
        controls.pack(fill="x", padx=24, pady=18)
        self._field(controls, "Working proxies", "100", 0, 0)
        self.count_var = tk.StringVar(value="100")
        self.count_entry = ttk.Entry(controls, textvariable=self.count_var, width=10)
        self.count_entry.grid(row=0, column=1, padx=(0, 18), pady=4)
        ttk.Label(controls, text="Allowed range: 1–100", style="Muted.TLabel").grid(row=0, column=2, sticky="w")
        ttk.Label(controls, text="Proxy type", style="TLabel").grid(row=1, column=0, sticky="w", pady=8)
        self.type_var = tk.StringVar(value="HTTP")
        ttk.Combobox(controls, textvariable=self.type_var, values=("HTTP", "SOCKS4", "SOCKS5", "ALL"), state="readonly", width=12).grid(row=1, column=1, sticky="w")
        ttk.Label(controls, text="Validation workers", style="TLabel").grid(row=1, column=2, sticky="e", padx=(18, 8))
        self.workers_var = tk.StringVar(value="100")
        ttk.Entry(controls, textvariable=self.workers_var, width=10).grid(row=1, column=3, sticky="w")
        ttk.Label(controls, text="Output folder", style="TLabel").grid(row=2, column=0, sticky="w", pady=8)
        self.folder_var = tk.StringVar(value=str(self.output_dir))
        ttk.Entry(controls, textvariable=self.folder_var, width=62).grid(row=2, column=1, columnspan=2, sticky="ew")
        ttk.Button(controls, text="Choose", command=self.choose_folder).grid(row=2, column=3, padx=8)
        self.start_btn = ttk.Button(controls, text="START COLLECTION", style="Accent.TButton", command=self.start)
        self.start_btn.grid(row=0, column=3, rowspan=2, padx=(18, 0), sticky="nsew")
        self.stop_btn = ttk.Button(controls, text="STOP", style="Stop.TButton", command=self.stop, state="disabled")
        self.stop_btn.grid(row=2, column=4, padx=8)
        controls.columnconfigure(2, weight=1)

        cards = ttk.Frame(self)
        cards.pack(fill="x", padx=24)
        self.card_values = {}
        card_palette = [("#1f6feb", "#dbeafe"), ("#8957e5", "#ede9fe"), ("#db61a2", "#fce7f3"), ("#238636", "#dcfce7"), ("#d29922", "#fef3c7")]
        for index, ((key, label), (bg, accent)) in enumerate(zip((("feeds", "Feeds"), ("candidates", "Candidates"), ("checked", "Checked"), ("working", "Working"), ("saved", "Saved")), card_palette)):
            card = tk.Frame(cards, bg=bg, padx=14, pady=12, highlightbackground=accent, highlightthickness=1)
            card.grid(row=0, column=index, padx=(0, 10), sticky="nsew")
            self.card_values[key] = tk.StringVar(value="0")
            tk.Label(card, textvariable=self.card_values[key], bg=bg, fg="#ffffff", font=("Segoe UI", 18, "bold")).pack(anchor="w")
            tk.Label(card, text=label.upper(), bg=bg, fg=accent, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(4, 0))
            cards.columnconfigure(index, weight=1)

        self.progress = ttk.Progressbar(self, mode="determinate", style="Horizontal.TProgressbar")
        self.progress.pack(fill="x", padx=24, pady=(20, 6))
        self.status_var = tk.StringVar(value="Ready. Choose a count and press Start Collection.")
        ttk.Label(self, textvariable=self.status_var, style="Muted.TLabel").pack(anchor="w", padx=26)
        log_frame = ttk.Frame(self)
        log_frame.pack(fill="both", expand=True, padx=24, pady=12)
        self.log = tk.Text(log_frame, bg="#0b0f14", fg="#c9d1d9", insertbackground="#ffffff", relief="flat", wrap="word", font=("Consolas", 9), padx=14, pady=12)
        self.log.tag_configure("info", foreground="#c9d1d9")
        self.log.tag_configure("target", foreground="#58a6ff", font=("Consolas", 10, "bold"))
        self.log.tag_configure("success", foreground="#7ee787", font=("Consolas", 10, "bold"))
        self.log.tag_configure("warning", foreground="#d29922")
        self.log.tag_configure("error", foreground="#ff7b72")
        self.log.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(log_frame, command=self.log.yview)
        scrollbar.pack(side="right", fill="y")
        self.log.configure(yscrollcommand=scrollbar.set)
        contact = tk.Frame(self, bg="#161b22", padx=16, pady=10, highlightbackground="#238636", highlightthickness=1)
        contact.pack(fill="x", padx=24, pady=(0, 8))
        tk.Label(contact, text="Need custom software?", bg="#161b22", fg="#7ee787", font=("Segoe UI", 10, "bold")).pack(side="left")
        tk.Label(contact, text=f" Contact Black Cat on Telegram @{HELP_HANDLE} for software created to your requirements.", bg="#161b22", fg="#c9d1d9", font=("Segoe UI", 9)).pack(side="left")
        ttk.Label(self, text="Use public proxies only for lawful, authorized purposes. Free proxies are untrusted; never send passwords or sensitive data through them.", style="Muted.TLabel").pack(anchor="w", padx=26, pady=(0, 12))

    def _field(self, parent, label, value, row, column):
        ttk.Label(parent, text=label, style="TLabel").grid(row=row, column=column, sticky="w", pady=4)

    def copy_handle(self):
        self.clipboard_clear()
        self.clipboard_append(f"@{HELP_HANDLE}")
        self.update()
        self.status_var.set(f"Copied @{HELP_HANDLE} to the clipboard.")
        self.log_line(f"✓ Telegram handle copied: @{HELP_HANDLE}")

    def choose_folder(self):
        selected = filedialog.askdirectory(initialdir=self.output_dir)
        if selected:
            self.output_dir = Path(selected)
            self.folder_var.set(str(self.output_dir))

    def log_line(self, text):
        lowered = text.lower()
        tag = "info"
        if "requested working proxies" in lowered or "target reached" in lowered:
            tag = "target"
        elif "saved" in lowered or "finished" in lowered or "working proxies saved" in lowered:
            tag = "success"
        elif "error" in lowered or "failed" in lowered:
            tag = "error"
        elif "stopp" in lowered or "unavailable" in lowered:
            tag = "warning"
        self.log.insert("end", text + "\n", tag)
        self.log.see("end")

    def start(self):
        if self.worker_thread and self.worker_thread.is_alive():
            return
        try:
            count = int(self.count_var.get())
            workers = max(1, min(300, int(self.workers_var.get())))
        except ValueError:
            messagebox.showerror(APP_NAME, "Count and worker values must be numbers.")
            return
        if not 1 <= count <= 100:
            messagebox.showerror(APP_NAME, "Working proxies must be between 1 and 100.")
            return
        kind = self.type_var.get()
        self.stop_event.clear()
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.log.delete("1.0", "end")
        self.progress.configure(value=0, maximum=1)
        self.status_var.set("Starting public-feed collection...")
        self.worker_thread = threading.Thread(target=self._run_collection, args=(count, workers, kind, Path(self.folder_var.get())), daemon=True)
        self.worker_thread.start()

    def stop(self):
        self.stop_event.set()
        self.status_var.set("Stopping after the current checks finish...")
        self.stop_btn.configure(state="disabled")

    def _run_collection(self, count, workers, kind, output_dir):
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            types = list(FEEDS) if kind == "ALL" else [kind]
            sources = [(proxy_type, url) for proxy_type in types for url in FEEDS[proxy_type]]
            self.events.put(("log", "=" * 72))
            self.events.put(("log", f"REQUESTED WORKING PROXIES: {count:,}"))
            self.events.put(("log", f"PROXY TYPE: {kind} | VALIDATION WORKERS: {workers}"))
            self.events.put(("log", "=" * 72))
            self.events.put(("log", f"Free Fastest Working Proxies Hunter started | Developed by Black Cat | Telegram @{HELP_HANDLE}"))
            self.events.put(("stats", {"feeds": len(sources)}))
            candidates = set()
            with cf.ThreadPoolExecutor(max_workers=min(len(sources), 12)) as pool:
                futures = {pool.submit(fetch_text, url): (proxy_type, url) for proxy_type, url in sources}
                for future in cf.as_completed(futures):
                    if self.stop_event.is_set():
                        break
                    proxy_type, url = futures[future]
                    text = future.result()
                    new = parse_proxies(text)
                    candidates.update(new)
                    self.events.put(("log", f"{proxy_type}: {len(new):,} candidates from {url.split('/')[-1]}"))
                    self.events.put(("stats", {"candidates": len(candidates)}))
            if self.stop_event.is_set():
                self.events.put(("done", "Stopped before validation."))
                return
            candidate_list = sorted(candidates)
            self.progress_max = len(candidate_list)
            self.events.put(("progress_max", len(candidate_list)))
            self.events.put(("log", f"Collected {len(candidate_list):,} unique candidates. Validating with {workers} workers..."))
            working = []
            checked = 0
            validator = lambda hp: validate_http(hp, 6.0) if kind == "HTTP" else validate_socks(hp, kind, 6.0)
            if kind == "ALL":
                validator = lambda hp: validate_http(hp, 6.0)
            pool = cf.ThreadPoolExecutor(max_workers=workers)
            jobs = {pool.submit(validator, candidate): candidate for candidate in candidate_list}
            try:
                for future in cf.as_completed(jobs):
                    if self.stop_event.is_set():
                        break
                    checked += 1
                    try:
                        item = future.result()
                    except Exception:
                        item = None
                    if item:
                        working.append(item)
                    visible_working = min(len(working), count)
                    self.events.put(("stats", {"checked": checked, "working": visible_working}))
                    self.events.put(("progress", checked))
                    if checked % 25 == 0:
                        self.events.put(("log", f"Checked {checked:,}/{len(candidate_list):,} | working {visible_working:,}/{count:,}"))
                    if len(working) >= count:
                        self.events.put(("log", f"Target reached: {count:,} working proxies. Cancelling excess checks."))
                        break
            finally:
                for future in jobs:
                    future.cancel()
                pool.shutdown(wait=False, cancel_futures=True)
            working.sort(key=lambda item: item.latency)
            selected = working[:count]
            suffix = kind.lower()
            output = output_dir / f"proxies_{suffix}.txt"
            output.write_text("\n".join(item.address for item in selected) + ("\n" if selected else ""), encoding="utf-8")
            self.events.put(("stats", {"saved": len(selected)}))
            self.events.put(("log", f"Saved {len(selected):,} fastest working proxies to {output}"))
            self.events.put(("success", f"WORKING PROXIES SAVED: {len(selected):,}\nFOLDER: {output_dir}\nFILE: {output.name}"))
            self.events.put(("done", f"Finished. {len(selected):,} of {count:,} requested proxies saved automatically."))
        except Exception as exc:
            self.events.put(("error", str(exc)))

    def _poll_events(self):
        try:
            while True:
                kind, payload = self.events.get_nowait()
                if kind == "log":
                    self.log_line(payload)
                elif kind == "stats":
                    for key, value in payload.items():
                        if key in self.card_values:
                            self.card_values[key].set(f"{value:,}")
                elif kind == "progress_max":
                    self.progress.configure(maximum=max(1, payload))
                elif kind == "progress":
                    self.progress.configure(value=payload)
                    self.status_var.set(f"Validating candidates: {payload:,} checked")
                elif kind == "success":
                    for line in str(payload).splitlines():
                        self.log_line("✓ " + line)
                    self.status_var.set("Collection complete — working proxies saved successfully.")
                elif kind == "done":
                    self.status_var.set(payload)
                    self.start_btn.configure(state="normal")
                    self.stop_btn.configure(state="disabled")
                elif kind == "error":
                    self.log_line("ERROR: " + payload)
                    self.status_var.set("Collection stopped with an error.")
                    self.start_btn.configure(state="normal")
                    self.stop_btn.configure(state="disabled")
                    messagebox.showerror(APP_NAME, payload)
        except queue.Empty:
            pass
        self.after(100, self._poll_events)


if __name__ == "__main__":
    BlackcatApp().mainloop()

# Public source repositories used by this app:
# https://github.com/proxifly/free-proxy-list
# https://github.com/monosans/proxy-list
# https://github.com/TheSpeedX/PROXY-List
# https://github.com/iplocate/free-proxy-list
# https://github.com/VPSLabCloud/VPSLab-Free-Proxy-List

# Build on Windows with:
# pyinstaller --noconfirm --clean --onefile --windowed --name BlackcatProxyStudio blackcat_proxy_app.py
# For SOCKS4/SOCKS5 support, install PySocks before building:
# python -m pip install PySocks pyinstaller

# Note: a packaged Windows build should include PySocks for SOCKS support. HTTP
# mode works with Python's standard library and needs no API key.
