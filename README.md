# XtremeTool
Windows process monitor &amp; autorun manager
<p align="center">
  <img src="banner.png" alt="XtremeTool Banner" width="420">
</p>

<h1 align="center">XtremeTool</h1>

<p align="center">
  Lightweight Windows process monitor and autorun manager.
</p>

> **Status:** test build (`v1.0`). Bugs and ongoing improvements may occur.

## Features
* **Real-time process interception** — tracks newly launched processes with configurable default actions (`Notify only` / `Suspend` / `Kill`).
* **Smart whitelist** — protects critical Windows system paths and processes out of the box, with support for custom entries.
* **Autorun manager** — view and remove startup entries from `HKCU\Run` and `HKLM\Run`.
* **Settings & localization** — persistent configuration in `config.json`, optional Windows autostart, adjustable polling interval, event log limit, and live language switching (`RU` / `EN`).
* **Windows Toast notifications** — instant pop-up alerts for captured events with a custom monochrome icon.

## Tech Stack
* Python 3
* CustomTkinter
* psutil
* Pillow
* winotify
* PyInstaller

## Installation & Usage
Download the latest standalone `.exe` from the **Releases** section on the right.

Or run from source:
```bash
git clone [https://github.com/YOUR_USERNAME/XtremeTool.git](https://github.com/YOUR_USERNAME/XtremeTool.git)
cd XtremeTool
pip install customtkinter psutil pillow winotify
python app.py
