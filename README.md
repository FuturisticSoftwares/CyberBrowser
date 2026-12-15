# CyberBrowser v2.0.0 — Tactical Privacy, OSINT & Agentic AI Browser

Standalone, bespoke **PyQt6 QtWebEngine** web browser engineered for **CyberDeckOS PROFESSIONAL** and cross-platform Linux/Windows workstations by **FuturisticSoftwares (Team White Hat / PinoyUnknown)**.

- **Official Repository:** `https://github.com/FuturisticSoftwares/CyberBrowser`
- **Ecosystem Sync:** `https://github.com/FuturisticSoftwares/TerminalDeck-WebUI`

## Key Capabilities
- **Original Vertical Tactical Command Rail** (non-Chrome, non-Firefox sci-fi workstation chrome)
- **Multi-Layer Privacy Shield:** Real-time ad/tracker/fingerprinting request blocker (`QWebEngineUrlRequestInterceptor`), enforced `DNT: 1` & `Sec-GPC: 1`, WebRTC IP-leak protection, User-Agent Cloak Profiles (`CYBER`, `STEALTH`, `HARDENED`, `MOBILE`), and RAM-only Zero-Trace **Ghost Tabs**
- **Built-In `SHOW-INFO` Passive OSINT Inspector:** Live DNS A/AAAA resolution, TLS certificate inspection, HTTP Security Header audit & tracker logs
- **Built-In Local Agentic AI Sidekick:** Connects strictly to local Ollama (`127.0.0.1:11434`) with zero cloud telemetry
- **Built-In `WebRadio` Tuner, `CyberWorld 3D`, `SpoofingBrowser`, `VirtualDisplay`, `CyberKeyboard` & `↻ UPDATE` GitHub Trigger**

## Run Locally
```bash
# Linux / CyberDeckOS
sudo apt install -y python3-pyqt6 python3-pyqt6.qtwebengine
./launch-cyberbrowser.sh

# Windows PowerShell
powershell -ExecutionPolicy Bypass -File .\launch-cyberbrowser.ps1 -InstallDeps
```
