<div align="center">

# 🚀 Free Fastest Working Proxies Hunter

### ⚡ Fast. Colorful. Simple. No API keys.

**Developed by Black Cat**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://www.microsoft.com/windows)
[![Proxy Types](https://img.shields.io/badge/Proxy%20Types-HTTP%20%7C%20SOCKS4%20%7C%20SOCKS5-8A2BE2?style=for-the-badge)](#features)
[![No API Keys](https://img.shields.io/badge/API%20Keys-Not%20Required-2EA043?style=for-the-badge)](#quick-start)

**Collect public proxies • Validate them concurrently • Save the fastest results automatically**

[Features](#features) · [Quick Start](#quick-start) · [Windows EXE](#windows-executable) · [Output](#output) · [Contact](#contact)

</div>

---

## 🌈 Overview

**Free Fastest Working Proxies Hunter** is a colorful desktop application for collecting and validating public proxy candidates from published feeds. Select how many working proxies you want, choose the proxy type, start the scan, and receive a sorted TXT list of the fastest validated results.

> **Important:** Public proxies are untrusted. Never use them for passwords, API keys, banking, payments, personal information, or other sensitive traffic.

## ✨ Features

| Feature | Description |
|---|---|
| 🎯 **Exact target** | Request between **1 and 100** working proxies. Selecting 10 saves no more than 10 results. |
| 🌐 **Multiple types** | Choose **HTTP**, **SOCKS4**, **SOCKS5**, or **ALL**. |
| ⚡ **Concurrent validation** | Test candidates using configurable validation workers. |
| 📊 **Live dashboard** | View feeds, candidates, checked, working, saved, and progress statistics. |
| 🏆 **Fastest-first output** | Working proxies are sorted by measured response latency. |
| 💾 **Automatic TXT files** | Results are saved automatically in the selected output folder. |
| 🎨 **Professional interface** | Colorful cards, status messages, highlighted save results, and Black Cat branding. |
| 📋 **Copy Telegram** | Copy `@blackcat372372` with one click from the contact panel. |
| 🔑 **No API keys** | The application uses published public feeds and requires no API credentials. |

## 🖥️ Quick Start

### Option 1: Run from Python

```bash
python -m pip install -r requirements.txt
python blackcat_proxy_app.py
```

Select the requested number, choose a proxy type, select an output folder, and press **START COLLECTION**.

### Option 2: Build the Windows executable

On Windows, double-click:

```text
build_blackcat_windows.bat
```

The executable will be created at:

```text
dist/FreeFastestWorkingProxiesHunter.exe
```

After building, launch the `.exe` directly without opening a terminal or installing Python.

## 📁 Output Files

The application creates files similar to these in the selected folder:

```text
proxies_http.txt
proxies_socks4.txt
proxies_socks5.txt
proxies_all.txt
```

Each line uses the appropriate proxy format, such as:

```text
http://IP:PORT
socks4://IP:PORT
socks5://IP:PORT
```

The completion panel shows the exact number saved, folder path, and filename:

```text
✓ WORKING PROXIES SAVED: 10
✓ FOLDER: C:\Your\Selected\Folder
✓ FILE: proxies_http.txt
```

## 🎛️ Recommended Settings

For a normal scan, start with **10–30 workers** and request **10–50 proxies**. Increasing workers may improve speed on a reliable connection, but excessive concurrency can cause more timeouts because public feeds and proxy servers are unstable.

## 🧰 Project Files

```text
blackcat_proxy_app.py        Desktop application source
requirements.txt             Python dependency list
build_blackcat_windows.bat   Windows executable build script
README.md                    Project documentation
```

## 📞 Contact

Need a custom application, automation tool, desktop program, or software created for your requirements?

<div align="center">

### 💬 Contact Black Cat on Telegram

# **[@blackcat372372](https://t.me/blackcat372372)**

**Custom software created to your requirements.**

</div>

## ⚖️ Responsible Use

Use this project only for lawful, authorized purposes. The project uses publicly published proxy feeds and does not authorize bypassing access controls, evading restrictions, abusing services, or collecting private data. Proxy availability and quality are not guaranteed.

---

<div align="center">

**Free Fastest Working Proxies Hunter** · **Developed by Black Cat**

⭐ If this project helps you, consider starring the repository.

</div>
