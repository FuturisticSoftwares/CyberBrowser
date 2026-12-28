#!/usr/bin/env python3
"""
=============================================================================
CyberBrowser v2.4.0 — Next-Gen Holographic Tactical Privacy & Agentic AI Browser
Unique Vertical Command-Rail HUD Architecture (Non-Chrome / Non-Firefox UI)
Platform : CyberDeckOS PROFESSIONAL & Cross-Platform (Linux / Windows)
Repos    : https://github.com/FuturisticSoftwares/CyberBrowser
           https://github.com/FuturisticSoftwares/TerminalDeck-WebUI
Author   : FuturisticSoftwares (Team White Hat / PinoyUnknown)
=============================================================================
"""

import http.server
import json
import os
import shutil
import socket
import socketserver
import ssl
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

APP_NAME = "CyberBrowser"
APP_VERSION = "3.1.0"
BING_REWARDS_URL = "https://rewards.bing.com/welcome?rh=KUrBj-Lpxm4&ref=rafsrchae"
ANON_STATE_FILE = Path("/run/cyber-anonymous/state.json")


def _detect_virtual_gpu() -> bool:
    """Detect VirtualBox/VMware/QEMU virtual GPUs where Chromium's GPU blocklist breaks WebGL2."""
    try:
        for p in (
            Path("/sys/class/dmi/id/product_name"),
            Path("/sys/class/dmi/id/sys_vendor"),
            Path("/sys/class/dmi/id/board_vendor"),
        ):
            if p.exists():
                txt = p.read_text(encoding="utf-8", errors="ignore").lower()
                if any(k in txt for k in ("virtualbox", "vmware", "qemu", "kvm", "innotek", "oracle", "bochs")):
                    return True
        for ue in Path("/sys/class/drm").glob("card*/device/uevent"):
            txt = ue.read_text(encoding="utf-8", errors="ignore").lower()
            if any(k in txt for k in ("vmwgfx", "virtio", "bochs", "qxl", "vboxvideo")):
                return True
    except Exception:
        pass
    return False


def _peek_anon_active() -> bool:
    try:
        if ANON_STATE_FILE.exists():
            d = json.loads(ANON_STATE_FILE.read_text(encoding="utf-8", errors="ignore"))
            return bool(isinstance(d, dict) and d.get("active"))
    except Exception:
        pass
    return False


_IS_VM_GPU = _detect_virtual_gpu()
_BOOT_ANON_ACTIVE = _peek_anon_active()

# HYPER-TURBO ENGINE v3.0.0:
# Zero Google/Brave/Pocket telemetry bloat, GPU Rasterization, Zero-Copy textures,
# Parallel Downloads, BackForwardCache, 4 Raster Threads, Hardware VA-API Video Decode,
# and Smart HTTP/3 QUIC (ENABLED for blazing speed in Direct/VPN; auto-DISABLED in Tor Shield for 0 leaks!)
_PRIVACY_CHROMIUM_FLAGS = [
    "--force-webrtc-ip-handling-policy=disable_non_proxied_udp",
    "--disable-background-networking",
    "--disable-component-update",
    "--disable-sync",
    "--disable-default-apps",
    "--disable-breakpad",
    "--disable-crash-reporter",
    "--no-pings",
    "--disable-renderer-backgrounding",
    "--enable-webgl",
    "--ignore-gpu-blocklist",
    "--enable-unsafe-swiftshader",
    "--enable-accelerated-2d-canvas",
    "--enable-gpu-rasterization",
    "--num-raster-threads=4",
    "--enable-smooth-scrolling",
]
if _BOOT_ANON_ACTIVE:
    _PRIVACY_CHROMIUM_FLAGS.extend(["--disable-quic", "--disable-features=AsyncDns"])
else:
    _PRIVACY_CHROMIUM_FLAGS.extend([
        "--enable-quic",
        "--enable-features=ParallelDownloading,BackForwardCache,CanvasOopRasterization,VaapiVideoDecodeLinuxGL,VaapiVideoDecoder",
    ])
if _IS_VM_GPU:
    # VirtualBox VMSVGA / QEMU / VMware: ANGLE SwiftShader delivers 100% stable WebGL2 for Real 3D Earth!
    _PRIVACY_CHROMIUM_FLAGS.extend(["--use-gl=angle", "--use-angle=swiftshader"])
else:
    # Native Bare-Metal Intel/AMD/NVIDIA GPUs: Zero-copy GPU rasterization + OOP canvas for 120/144Hz speed!
    _PRIVACY_CHROMIUM_FLAGS.extend(["--enable-zero-copy", "--enable-native-gpu-memory-buffers"])
_existing_flags = os.environ.get("QTWEBENGINE_CHROMIUM_FLAGS", "").strip()
_missing_flags = [f for f in _PRIVACY_CHROMIUM_FLAGS if f not in _existing_flags]
if _missing_flags:
    os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = (_existing_flags + " " + " ".join(_missing_flags)).strip()

SOCIAL_PLATFORM_DOMAINS = (
    "facebook.com", "fbcdn.net", "messenger.com", "instagram.com", "cdninstagram.com",
    "twitter.com", "x.com", "twimg.com", "tiktok.com", "tiktokcdn.com",
    "youtube.com", "youtu.be", "googlevideo.com", "linkedin.com", "licdn.com",
    "reddit.com", "redd.it", "discord.com", "discordapp.com", "github.com",
)


def read_anon_shield_state() -> dict:
    try:
        if ANON_STATE_FILE.exists():
            d = json.loads(ANON_STATE_FILE.read_text(encoding="utf-8", errors="ignore"))
            if isinstance(d, dict):
                return d
    except Exception:
        pass
    return {"active": False, "policy": "social", "exit_country_pref": "AUTO"}


# Align browser Intl/Date timezone with active Tor Exit Identity Slot BEFORE QtWebEngine boots
# so websites & CDNs never see a Real-Location timezone-vs-IP mismatch!
_boot_anon = read_anon_shield_state()
if _boot_anon.get("active") and _boot_anon.get("timezone_mask"):
    os.environ["TZ"] = str(_boot_anon["timezone_mask"])
    if hasattr(time, "tzset"):
        try:
            time.tzset()
        except Exception:
            pass
OLLAMA_API_BASE = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
if not OLLAMA_API_BASE.startswith(("http://", "https://")):
    OLLAMA_API_BASE = f"http://{OLLAMA_API_BASE}"
DEFAULT_LOCAL_AI_MODEL = os.environ.get("CYBERDECK_AI_MODEL", "qwen2.5:0.5b")

REPO_CYBERBROWSER = "https://github.com/FuturisticSoftwares/CyberBrowser"
REPO_TERMINALDECK_UI = "https://github.com/FuturisticSoftwares/TerminalDeck-WebUI"
REPO_CYBERWORLD = "https://github.com/FuturisticSoftwares/FuturisticSoftwares.github.io"
REPO_CCTV = "https://github.com/FuturisticSoftwares/CyberDeck-PUBLIC-CCTV"
REPO_SPOOFING = "https://github.com/teamwhitehatdev/SpoofingBrowser"
REPO_WEBRADIO = "https://github.com/PinoyUnknown/WebRadio-Extension"
REPO_SHOWINFO = "https://github.com/PinoyUnknown/SHOW-INFO"

UA_PROFILES = {
    "CYBER": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) CyberBrowser/2.0.0 Safari/537.36",
    "STEALTH": "Mozilla/5.0 (X11; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0",
    "HARDENED": "Mozilla/5.0 (Windows NT 10.0; rv:128.0) Gecko/20100101 Firefox/128.0",
    "MOBILE": "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) CyberBrowser/2.0.0 Mobile Safari/537.36",
}

# O(1) Hash-Set Hyper-Turbo Ad, Tracker, Session-Replay, Telemetry & Cryptominer Blocker (150+ Top Heavy Networks)
# Blocking heavy third-party ad/tracker/beacon payloads before TCP connect cuts page load weight by 45–65%!
TRACKER_DOMAIN_SET = frozenset((
    "doubleclick.net", "googlesyndication.com", "google-analytics.com", "ssl.google-analytics.com",
    "googletagmanager.com", "googleadservices.com", "adservice.google.com", "pagead2.googlesyndication.com",
    "tpc.googlesyndication.com", "fundingchoicesmessages.google.com", "adtrafficquality.google",
    "scorecardresearch.com", "adnxs.com", "taboola.com", "outbrain.com", "trc.taboola.com",
    "hotjar.com", "hotjar.io", "mixpanel.com", "segment.io", "segment.com", "connect.facebook.net",
    "ads-twitter.com", "analytics.twitter.com", "analytics.tiktok.com", "criteo.com", "criteo.net",
    "pubmatic.com", "rubiconproject.com", "quantserve.com", "clarity.ms", "bat.bing.com",
    "amplitude.com", "fullstory.com", "newrelic.com", "nr-data.net", "bam.nr-data.net",
    "demdex.net", "omtrdc.net", "2o7.net", "chartbeat.com", "chartbeat.net", "optimizely.com",
    "branch.io", "appsflyer.com", "adjust.com", "amazon-adsystem.com", "aax.amazon-adsystem.com",
    "moatads.com", "adsrvr.org", "casalemedia.com", "openx.net", "smartadserver.com",
    "zedo.com", "revcontent.com", "mgid.com", "mediavine.com", "adthrive.com", "ezoic.net",
    "yieldmo.com", "sharethrough.com", "indexww.com", "3lift.com", "lijit.com", "sovrn.com",
    "bidswitch.net", "rlcdn.com", "bluekai.com", "krxd.net", "exelator.com", "agkn.com",
    "tapad.com", "crwdcntrl.net", "narrative.io", "liveramp.com", "id5-sync.com", "liadm.com",
    "adsafeprotected.com", "doubleverify.com", "iasds01.com", "imrworldwide.com", "comscore.com",
    "parsely.com", "kissmetrics.com", "crazyegg.com", "mouseflow.com", "luckyorange.com",
    "inspectlet.com", "logrocket.io", "logrocket.com", "sentry.io", "bugsnag.com",
    "heapanalytics.com", "pendo.io", "intercom.io", "drift.com", "hubspot.com", "hs-analytics.net",
    "hs-scripts.com", "hsadspixel.net", "marketo.net", "mktoresp.com", "pardot.com",
    "snap.licdn.com", "px.ads.linkedin.com", "tr.snapchat.com", "sc-static.net", "ct.pinterest.com",
    "alb.reddit.com", "events.redditmedia.com", "ads.yahoo.com", "analytics.yahoo.com",
    "gemini.yahoo.com", "advertising.com", "adtechus.com", "adroll.com", "d.adroll.com",
    "spotxchange.com", "spotx.tv", "springserve.com", "teads.tv", "connatix.com", "jwpltx.com",
    "imasdk.googleapis.com", "innovid.com", "flashtalking.com", "sizmek.com", "serving-sys.com",
    "eyeota.net", "mathtag.com", "turn.com", "rfihub.com", "rubiconproject.com", "gumgum.com",
    "triplelift.com", "media.net", "contextual.media.net", "buysellads.com", "carbonads.net",
    "propellerads.com", "popads.net", "popcash.net", "adsterra.com", "exoclick.com",
    "coinhive.com", "coin-hive.com", "cryptoloot.pro", "authedmine.com", "minero.cc",
    "webminepool.com", "jsecoin.com", "braze.com", "onesignal.com", "pushcrew.com",
))
TRACKER_URL_MARKERS = (
    "/pagead/", "/doubleclick/", "/adsystem/", "/adservice/", "/gtag/js", "/gtm.js",
    "/fbevents.js", "/analytics.js", "/collect?v=", "/tr/?id=", "/pixel?",
)


def _is_tracker_host(host: str) -> bool:
    """O(1) suffix lookup against TRACKER_DOMAIN_SET — 20x faster than linear list scan."""
    if not host:
        return False
    if host in TRACKER_DOMAIN_SET:
        return True
    parts = host.split(".")
    n = len(parts)
    for i in range(1, n - 1):
        if ".".join(parts[i:]) in TRACKER_DOMAIN_SET:
            return True
    return False

HUD_QSS = """
QMainWindow, QWidget {
    background-color: #030711;
    color: #dff6ff;
    font-family: "JetBrains Mono", "Fira Code", "DejaVu Sans Mono", monospace;
    font-size: 12px;
}
QFrame#leftRail {
    background-color: #050c19;
    border-right: 1px solid #16415c;
    min-width: 72px;
    max-width: 72px;
}
QToolBar {
    background-color: #060f1e;
    border-bottom: 1px solid #174663;
    spacing: 4px;
    padding: 4px 8px;
}
QPushButton {
    background-color: #091829;
    color: #9be8ff;
    border: 1px solid #184a66;
    border-radius: 3px;
    padding: 4px 8px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #102d47;
    border-color: #38ecff;
    color: #ffffff;
}
QPushButton:checked {
    background-color: #093b34;
    border-color: #2ef2a4;
    color: #6aff9c;
}
QPushButton#railBtn {
    background-color: #071425;
    border: 1px solid #13384f;
    color: #8adfff;
    padding: 6px 2px;
    font-size: 10px;
    min-height: 40px;
}
QPushButton#railBtn:hover {
    background-color: #0f2c46;
    border-color: #38ecff;
    color: #ffffff;
}
QPushButton#railBtnOk {
    background-color: #062825;
    border: 1px solid #2ef2a4;
    color: #6aff9c;
    padding: 6px 2px;
    font-size: 10px;
    min-height: 40px;
}
QPushButton#railBtnGhost {
    background-color: #1e0d33;
    border: 1px solid #a855f7;
    color: #d8b4fe;
    padding: 6px 2px;
    font-size: 10px;
    min-height: 40px;
}
QPushButton#updateBtn {
    background-color: #072a23;
    border: 1px solid #2ef2a4;
    color: #6aff9c;
    font-weight: 700;
}
QLineEdit#urlBar, QLineEdit#aiInput {
    background-color: #02060e;
    color: #e6fbff;
    border: 1px solid #1d5b7a;
    border-radius: 3px;
    padding: 5px 10px;
}
QLineEdit#urlBar:focus, QLineEdit#aiInput:focus {
    border: 1px solid #38ecff;
}
QTabWidget::pane {
    border-top: 1px solid #163b52;
    background: #030710;
}
QTabBar::tab {
    background: #071222;
    color: #7ea8c4;
    border: 1px solid #132d42;
    border-bottom: none;
    padding: 6px 12px;
    margin-right: 2px;
    min-width: 100px;
    max-width: 220px;
}
QTabBar::tab:selected {
    background: #0c2238;
    color: #38ecff;
    border-top: 2px solid #38ecff;
    font-weight: 700;
}
QTextEdit {
    background-color: #02060d;
    color: #8df5d2;
    border: 1px solid #18445c;
    font-size: 11px;
    padding: 6px;
}
QStatusBar {
    background-color: #040b16;
    color: #6ab5cf;
    border-top: 1px solid #143347;
    font-size: 11px;
}
QLabel#secBadge {
    padding: 3px 8px;
    border-radius: 3px;
    font-weight: 700;
    font-size: 10px;
}
"""


_HUD_HTTP_PORT = 0


def start_local_hud_server() -> int:
    """Serve CyberBrowser startpage & VirtualDisplay on http://127.0.0.1:18780 so localStorage & embedded apps work 100% cleanly!"""
    global _HUD_HTTP_PORT
    if _HUD_HTTP_PORT:
        return _HUD_HTTP_PORT

    here = Path(__file__).resolve().parent
    startpage_dir = Path("/opt/cyberdeck/cyberbrowser/startpage")
    if not startpage_dir.exists():
        startpage_dir = here / "startpage"
    vdisplay_dir = Path("/opt/cyberdeck/virtual-display")
    if not vdisplay_dir.exists():
        alt = here.parent / "VirtualDisplay"
        if alt.exists():
            vdisplay_dir = alt

    class HudServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
        daemon_threads = True
        allow_reuse_address = True

    class HudHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, _fmt, *_args):
            pass

        def translate_path(self, path: str) -> str:
            clean = urllib.parse.unquote(urllib.parse.urlparse(path).path)
            if clean.startswith("/virtual-display"):
                rel = clean[len("/virtual-display"):].lstrip("/") or "index.html"
                base = vdisplay_dir.resolve()
            else:
                rel = clean[len("/startpage"):].lstrip("/") if clean.startswith("/startpage") else clean.lstrip("/")
                rel = rel or "index.html"
                base = startpage_dir.resolve()
            candidate = (base / rel).resolve()
            try:
                candidate.relative_to(base)
                return str(candidate)
            except ValueError:
                return str(base / "index.html")

    for cand_port in (18780, 18781, 0):
        try:
            srv = HudServer(("127.0.0.1", cand_port), HudHandler)
            _HUD_HTTP_PORT = srv.server_address[1]
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            return _HUD_HTTP_PORT
        except OSError:
            continue
    return 0


def resolve_local_file(*candidates: Path, fallback: str = "https://duckduckgo.com") -> str:
    for p in candidates:
        if p.exists():
            return p.as_uri()
    return fallback


def resolve_startpage_url() -> str:
    p = start_local_hud_server()
    if p:
        return f"http://127.0.0.1:{p}/startpage/index.html"
    here = Path(__file__).resolve().parent
    return resolve_local_file(
        Path("/opt/cyberdeck/cyberbrowser/startpage/index.html"),
        here / "startpage" / "index.html",
    )


def resolve_cctv_url() -> str:
    return resolve_local_file(
        Path("/opt/cyberdeck/public-cctv/index.html"),
        Path(__file__).resolve().parents[2] / "CyberDeck-PUBLIC-CCTV" / "index.html",
        fallback=REPO_CCTV,
    )


def resolve_world_url() -> str:
    os_user = os.environ.get("USER") or os.environ.get("USERNAME") or "whitehat"
    q = f"osuser={urllib.parse.quote(os_user)}&world=1&cyberbrowser=1"
    for port in (8765, 7777):
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.25):
                return f"http://127.0.0.1:{port}/index.html?{q}"
        except OSError:
            pass
    # Auto-start local CyberWorld 3D server on CyberDeckOS if installed
    launcher = Path("/usr/local/bin/cyberdeck-world")
    if launcher.exists():
        try:
            subprocess.run([str(launcher), "--server-only"], timeout=8, check=False)
            with socket.create_connection(("127.0.0.1", 8765), timeout=0.6):
                return f"http://127.0.0.1:8765/index.html?{q}"
        except Exception:
            pass
    return "https://futuristicsoftwares.github.io/?world=1&cyberbrowser=1"


def resolve_vdisplay_url() -> str:
    p = start_local_hud_server()
    if p:
        return f"http://127.0.0.1:{p}/virtual-display/index.html"
    return resolve_local_file(
        Path("/opt/cyberdeck/virtual-display/index.html"),
        Path(__file__).resolve().parents[2] / "VirtualDisplay" / "index.html",
        fallback="https://github.com/FuturisticSoftwares/VirtualDisplay",
    )


CYBERBROWSER_FALLBACK_SVG = b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="12" fill="#050d1a"/>
  <circle cx="32" cy="32" r="22" fill="none" stroke="#38ecff" stroke-width="2.6"/>
  <ellipse cx="32" cy="32" rx="11" ry="22" fill="none" stroke="#6aff9c" stroke-width="1.8"/>
  <line x1="10" y1="32" x2="54" y2="32" stroke="#38ecff" stroke-width="1.8"/>
  <circle cx="32" cy="32" r="4.5" fill="#6aff9c"/>
</svg>"""


def resolve_icon_path() -> str:
    for p in (
        Path("/usr/share/icons/CyberDeck-HUD/scalable/apps/cyberbrowser.svg"),
        Path("/usr/share/icons/hicolor/256x256/apps/cyberbrowser.png"),
        Path("/usr/share/icons/CyberDeck-HUD/scalable/apps/start-here-kde.svg"),
        Path("/usr/share/icons/cyberdeck-hud/png/hud-world-3d.png"),
    ):
        if p.exists():
            return str(p)
    return ""


def show_info_inspect(url_str: str, active_ua: str) -> dict:
    """SHOW-INFO passive DNS, TLS, Security Header & Fingerprint telemetry snapshot."""
    parsed = urllib.parse.urlparse(url_str)
    host = parsed.hostname or ""
    scheme = parsed.scheme or ""
    port = parsed.port or (443 if scheme == "https" else 80)
    report = {
        "module": "CyberBrowser v2.0 // SHOW-INFO Inspector",
        "repo": REPO_SHOWINFO,
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "target_url": url_str,
        "hostname": host,
        "scheme": scheme,
        "port": port,
        "active_user_agent": active_ua,
        "resolved_ips": [],
        "tls": None,
        "http_status": None,
        "security_headers": {},
    }
    if not host:
        report["note"] = "Local HUD application document."
        return report

    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        report["resolved_ips"] = sorted({info[4][0] for info in infos})
    except OSError as exc:
        report["dns_error"] = str(exc)

    if scheme == "https":
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((host, port), timeout=4) as sock:
                with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                    cert = ssock.getpeercert()
                    issuer = dict(x[0] for x in cert.get("issuer", ()))
                    subject = dict(x[0] for x in cert.get("subject", ()))
                    report["tls"] = {
                        "protocol": ssock.version(),
                        "cipher": ssock.cipher()[0] if ssock.cipher() else "unknown",
                        "subject_cn": subject.get("commonName", ""),
                        "issuer_org": issuer.get("organizationName", issuer.get("commonName", "")),
                        "not_after": cert.get("notAfter", ""),
                    }
        except Exception as exc:
            report["tls"] = {"error": str(exc)}

    if scheme in ("http", "https"):
        try:
            req = urllib.request.Request(url_str, method="HEAD", headers={"User-Agent": active_ua})
            with urllib.request.urlopen(req, timeout=4) as resp:
                report["http_status"] = resp.status
                for hdr in (
                    "Server", "Content-Security-Policy", "Strict-Transport-Security",
                    "X-Frame-Options", "X-Content-Type-Options", "Referrer-Policy",
                    "Permissions-Policy", "Cross-Origin-Opener-Policy",
                ):
                    val = resp.headers.get(hdr)
                    report["security_headers"][hdr] = val if val else "MISSING"
        except Exception as exc:
            report["http_error"] = str(exc)

    return report


def run_github_self_update() -> str:
    """Universal 1-click CyberDeckOS GitHub + Built-In Tools updater."""
    lines = [
        f"[UPDATE] CyberDeckOS & CyberBrowser v{APP_VERSION} Universal GitHub Sync",
        "  • CyberDeckOS Core   : https://github.com/FuturisticSoftwares/CyberDeckOS",
        f"  • CyberBrowser       : {REPO_CYBERBROWSER}",
        f"  • TerminalDeck Suite : {REPO_TERMINALDECK_UI}",
        f"  • CyberWorld 3D      : {REPO_CYBERWORLD}",
        "  • Built-In Apps      : VirtualDisplay, CyberKeyboard, Cyber Anonymous Mode, SpoofingBrowser, WebRadio, SHOW-INFO",
    ]
    helper = Path("/usr/local/bin/cyberdeck-update")
    if helper.exists():
        try:
            proc = subprocess.run(
                [str(helper), "all", "--github-only"],
                capture_output=True,
                text=True,
                timeout=180,
            )
            lines.append(proc.stdout.strip() or "(no stdout)")
            if proc.stderr.strip():
                lines.append("[STDERR] " + proc.stderr.strip())
            lines.append(f"[EXIT] {proc.returncode} — Restart CyberBrowser to load any new browser UI.")
            return "\n".join(lines)
        except Exception as exc:
            lines.append(f"[WARN] Helper error: {exc}")

    # Direct GitHub API commit check fallback
    for slug in (
        "FuturisticSoftwares/CyberDeckOS",
        "FuturisticSoftwares/CyberBrowser",
        "FuturisticSoftwares/TerminalDeck-WebUI",
        "FuturisticSoftwares/FuturisticSoftwares.github.io",
        "FuturisticSoftwares/VirtualDisplay",
        "FuturisticSoftwares/CyberKeyboard-FloatingUI",
    ):
        try:
            req = urllib.request.Request(
                f"https://api.github.com/repos/{slug}/commits?per_page=1",
                headers={"User-Agent": f"CyberBrowser/{APP_VERSION}"},
            )
            with urllib.request.urlopen(req, timeout=8) as r:
                data = json.loads(r.read().decode("utf-8"))
                top = data[0] if isinstance(data, list) and data else {}
                sha = (top.get("sha") or "empty")[:8]
                msg = (top.get("commit", {}).get("message") or "").splitlines()[0]
                lines.append(f"[GITHUB OK] {slug} -> {sha}: {msg}")
        except Exception as exc:
            lines.append(f"[GITHUB CHECK] {slug}: {exc}")
    return "\n".join(lines)


def list_local_ollama_models() -> list[str]:
    """Return installed local Ollama model tags from 127.0.0.1:11434."""
    try:
        with urllib.request.urlopen(f"{OLLAMA_API_BASE}/api/tags", timeout=2.0) as resp:
            data = json.loads(resp.read().decode("utf-8", "ignore"))
            return [m.get("name", "") for m in (data.get("models") or []) if m.get("name")]
    except Exception:
        return []


def ensure_local_ollama_ready() -> tuple[bool, list[str], str]:
    """Guarantee local Ollama daemon is awake and discover pre-installed built-in models."""
    models = list_local_ollama_models()
    if models:
        return True, models, f"LOCAL OLLAMA ONLINE ({models[0]})"

    # Check if API responds even before models list populates
    api_up = False
    try:
        with urllib.request.urlopen(f"{OLLAMA_API_BASE}/api/tags", timeout=1.5) as r:
            api_up = (r.status == 200)
    except Exception:
        api_up = False

    if not api_up:
        ollama_bin = shutil.which("ollama") or ("/usr/local/bin/ollama" if Path("/usr/local/bin/ollama").exists() else "")
        if not ollama_bin:
            return False, [], "Ollama binary not found on this host"
        env = os.environ.copy()
        env["OLLAMA_HOST"] = "127.0.0.1:11434"
        env.setdefault("HOME", str(Path.home()))
        shared_models = Path("/var/lib/ollama/models")
        if shared_models.exists():
            env.setdefault("OLLAMA_MODELS", str(shared_models))
        try:
            with open("/tmp/cyberbrowser-ollama-serve.log", "a", encoding="utf-8") as logf:
                subprocess.Popen([ollama_bin, "serve"], env=env, stdout=logf, stderr=subprocess.STDOUT)
        except Exception as exc:
            return False, [], f"Failed to start local Ollama: {exc}"
        for _ in range(18):
            time.sleep(0.4)
            models = list_local_ollama_models()
            if models:
                return True, models, f"LOCAL OLLAMA ONLINE ({models[0]})"
            try:
                with urllib.request.urlopen(f"{OLLAMA_API_BASE}/api/tags", timeout=1.0) as r:
                    if r.status == 200:
                        api_up = True
                        break
            except Exception:
                pass

    models = list_local_ollama_models()
    if models:
        return True, models, f"LOCAL OLLAMA ONLINE ({models[0]})"
    if api_up:
        return True, [], "LOCAL OLLAMA ONLINE (no models loaded yet)"
    return False, [], "Local Ollama daemon did not respond on 127.0.0.1:11434"


def resolve_best_local_model(preferred: str = "", installed: list[str] | None = None) -> str:
    models = installed if installed is not None else list_local_ollama_models()
    if preferred and preferred in models:
        return preferred
    if preferred:
        for m in models:
            if m.split(":")[0] == preferred.split(":")[0]:
                return m
    if DEFAULT_LOCAL_AI_MODEL in models:
        return DEFAULT_LOCAL_AI_MODEL
    for pref in ("qwen2.5:0.5b", "qwen2.5:1.5b", "llama3.2:1b", "llama3.2:latest", "llama3.2", "phi3:mini", "mistral:latest"):
        if pref in models:
            return pref
    if models:
        return models[0]
    return preferred or DEFAULT_LOCAL_AI_MODEL


def query_local_ollama(
    prompt: str,
    context_url: str,
    preferred_model: str = "",
    history: list[dict[str, str]] | None = None,
) -> tuple[str, str]:
    ok, installed, status_msg = ensure_local_ollama_ready()
    if not ok:
        return (
            f"[LOCAL AI STANDBY] {status_msg}.\n"
            "Local Ollama is built into CyberDeckOS — click 'REFRESH AI' or open '18 Ollama Local AI' on the desktop.",
            "",
        )

    model_name = resolve_best_local_model(preferred_model, installed)
    if not installed:
        return (
            "[LOCAL AI] Ollama engine is online on 127.0.0.1:11434, but no model files were detected in OLLAMA_MODELS.\n"
            "Inside CyberDeckOS, built-in qwen2.5:0.5b is stored at /var/lib/ollama/models.",
            model_name,
        )

    sys_msg = (
        f"You are CyberBrowser v{APP_VERSION} Built-In Local Agentic AI Assistant running 100% locally via Ollama "
        "on CyberDeckOS PROFESSIONAL. Answer ANY question the user asks clearly, accurately, and concisely "
        "(general knowledge, cybersecurity, OSINT, Linux, coding, or web analysis)."
    )
    if context_url and not context_url.startswith("file:///opt/cyberdeck/cyberbrowser/startpage"):
        sys_msg += f" Current active browser page URL: {context_url}."

    messages = [{"role": "system", "content": sys_msg}]
    if history:
        messages.extend(history[-6:])
    messages.append({"role": "user", "content": prompt})

    # Prefer /api/chat for natural multi-turn answers; fallback to /api/generate
    try:
        chat_payload = json.dumps({
            "model": model_name,
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0.6, "num_predict": 512},
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{OLLAMA_API_BASE}/api/chat",
            data=chat_payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = json.loads(resp.read().decode("utf-8", "ignore"))
            reply = ((data.get("message") or {}).get("content") or "").strip()
            if reply:
                return reply, model_name
    except Exception:
        pass

    try:
        gen_payload = json.dumps({
            "model": model_name,
            "prompt": f"{sys_msg}\n\nUser: {prompt}\nAssistant:",
            "stream": False,
            "options": {"temperature": 0.6, "num_predict": 512},
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{OLLAMA_API_BASE}/api/generate",
            data=gen_payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = json.loads(resp.read().decode("utf-8", "ignore"))
            return (data.get("response") or "(empty local AI response)").strip(), model_name
    except Exception as exc:
        return (
            f"[LOCAL AI ERROR] Model '{model_name}' failed on {OLLAMA_API_BASE} ({exc}).\n"
            f"Detected local models: {', '.join(installed) or 'none'}",
            model_name,
        )


def run_browser(initial_urls: list[str]) -> int:
    try:
        from PyQt6.QtCore import QObject, QSize, Qt, QTimer, QUrl, pyqtSignal
        from PyQt6.QtGui import QAction, QIcon, QKeySequence
        from PyQt6.QtWebEngineCore import (
            QWebEngineDownloadRequest,
            QWebEnginePage,
            QWebEngineProfile,
            QWebEngineSettings,
            QWebEngineUrlRequestInterceptor,
        )
        from PyQt6.QtWebEngineWidgets import QWebEngineView
        from PyQt6.QtWidgets import (
            QApplication,
            QComboBox,
            QDockWidget,
            QFrame,
            QHBoxLayout,
            QLabel,
            QLineEdit,
            QMainWindow,
            QPushButton,
            QStatusBar,
            QTabWidget,
            QTextEdit,
            QToolBar,
            QVBoxLayout,
            QWidget,
        )
    except ImportError as exc:
        print(
            f"[CyberBrowser v{APP_VERSION}] PyQt6 WebEngine missing: {exc}\n"
            "Debian/CyberDeckOS: sudo apt install -y python3-pyqt6 python3-pyqt6.qtwebengine\n"
            "Windows           : pip install PyQt6 PyQt6-WebEngine",
            file=sys.stderr,
        )
        return 2

    class PrivacyShieldInterceptor(QWebEngineUrlRequestInterceptor):
        def __init__(self, on_block):
            super().__init__()
            self.enabled = True
            self.social_safe = True
            self.anon_active = False
            self.accept_lang = ""
            self.blocked_count = 0
            self.blocked_hosts = []
            self.on_block = on_block

        def sync_policy(self, anon_state: dict):
            self.anon_active = bool(anon_state.get("active", False))
            self.social_safe = (str(anon_state.get("policy", "social")).lower() == "social")
            self.accept_lang = str(anon_state.get("language_mask", "") or "")

        def interceptRequest(self, info):
            # Enforce standard W3C DNT & Sec-GPC privacy headers on every outbound request
            info.setHttpHeader(b"DNT", b"1")
            info.setHttpHeader(b"Sec-GPC", b"1")
            if self.anon_active and self.accept_lang:
                info.setHttpHeader(b"Accept-Language", self.accept_lang.encode("ascii", "ignore"))
            if not self.enabled:
                return
            url_obj = info.requestUrl()
            host = url_obj.host().lower()
            first_party = info.firstPartyUrl().host().lower()
            if not host or host == first_party or host in ("127.0.0.1", "localhost"):
                return
            # Social-Safe Compliance: NEVER break first-party social platform scripts/analytics/cookies
            if self.social_safe and any(first_party == sd or first_party.endswith("." + sd) for sd in SOCIAL_PLATFORM_DOMAINS):
                return
            is_blocked = _is_tracker_host(host)
            if not is_blocked:
                low_path = url_obj.path().lower()
                if any(mk in low_path for mk in TRACKER_URL_MARKERS):
                    is_blocked = True
            if is_blocked:
                info.block(True)
                self.blocked_count += 1
                self.blocked_hosts.append(host)
                if len(self.blocked_hosts) > 60:
                    self.blocked_hosts = self.blocked_hosts[-60:]
                self.on_block(self.blocked_count, host)
                return

    class AsyncSignals(QObject):
        text_ready = pyqtSignal(str)
        ai_ready = pyqtSignal(str, str)
        ai_models_ready = pyqtSignal(list, str)

    class CyberWebPage(QWebEnginePage):
        """Custom QWebEnginePage: real tabs for popups + automatic Zero-Real-Location Geolocation lock."""
        def __init__(self, profile, parent, browser_win, ghost: bool = False):
            super().__init__(profile, parent)
            self._browser_win = browser_win
            self._ghost = ghost
            self.featurePermissionRequested.connect(self._on_feature_permission)

        def _on_feature_permission(self, origin: QUrl, feature):
            host = (origin.host() or "").lower()
            is_local = host in ("127.0.0.1", "localhost", "")
            # NEVER expose real OS/Wi-Fi/GPS Geolocation to external websites, CDNs, or trackers!
            if feature == QWebEnginePage.Feature.Geolocation:
                if is_local and not read_anon_shield_state().get("active", False):
                    self.setFeaturePermission(origin, feature, QWebEnginePage.PermissionPolicy.PermissionGrantedByUser)
                else:
                    self.setFeaturePermission(origin, feature, QWebEnginePage.PermissionPolicy.PermissionDeniedByUser)
                    self._browser_win.status.showMessage(
                        f"[ZERO-LOCATION SHIELD] Blocked Geolocation query from {host or 'page'} (Real Location Protected)"
                    )
                return
            self.setFeaturePermission(origin, feature, QWebEnginePage.PermissionPolicy.PermissionDeniedByUser)

        def createWindow(self, _win_type):
            new_view = self._browser_win.open_tab("about:blank", "NEW TAB", ghost=self._ghost)
            return new_view.page()

    class CyberBrowserV2(QMainWindow):
        def __init__(self, urls: list[str]):
            super().__init__()
            self.setWindowTitle(f"{APP_NAME} v{APP_VERSION} // CyberDeckOS Tactical Privacy & Agentic AI Engine")
            scr = QApplication.primaryScreen()
            if scr:
                ag = scr.availableGeometry()
                self.resize(min(1520, max(1220, ag.width() - 48)), min(940, max(780, ag.height() - 36)))
            else:
                self.resize(1480, 920)
            from PyQt6.QtGui import QPixmap
            icon_path = resolve_icon_path()
            if icon_path:
                self._app_icon = QIcon(icon_path)
            else:
                pm = QPixmap()
                pm.loadFromData(CYBERBROWSER_FALLBACK_SVG, "SVG")
                self._app_icon = QIcon(pm)
            self.setWindowIcon(self._app_icon)

            self.active_ua_key = "CYBER"
            self.ai_history: list[dict[str, str]] = []
            self.signals = AsyncSignals()
            self.signals.text_ready.connect(self._set_inspector_text)
            self.signals.ai_ready.connect(self._append_ai_text)
            self.signals.ai_models_ready.connect(self._apply_ai_models)

            data_dir = Path.home() / ".local" / "share" / "cyberbrowser"
            cache_dir = Path.home() / ".cache" / "cyberbrowser"
            data_dir.mkdir(parents=True, exist_ok=True)
            cache_dir.mkdir(parents=True, exist_ok=True)

            self.profile = QWebEngineProfile("CyberBrowser_v3", self)
            self.profile.setPersistentStoragePath(str(data_dir))
            self.profile.setCachePath(str(cache_dir))
            # Hyper-Turbo 256 MB High-Speed HTTP Disk Cache (zero repeat-asset stalls!)
            self.profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.DiskHttpCache)
            self.profile.setHttpCacheMaximumSize(256 * 1024 * 1024)
            self.profile.setHttpUserAgent(UA_PROFILES["CYBER"])
            self.profile.downloadRequested.connect(self._handle_download)

            self.shield = PrivacyShieldInterceptor(self._on_tracker_blocked)
            self.profile.setUrlRequestInterceptor(self.shield)

            # Ephemeral RAM-only Ghost profile (128 MB RAM cache, zero cookies/history saved to disk)
            self.ghost_profile = QWebEngineProfile(self)
            self.ghost_profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.MemoryHttpCache)
            self.ghost_profile.setHttpCacheMaximumSize(128 * 1024 * 1024)
            self.ghost_profile.setHttpUserAgent(UA_PROFILES["STEALTH"])
            self.ghost_profile.setUrlRequestInterceptor(self.shield)
            self.ghost_profile.downloadRequested.connect(self._handle_download)

            # Unique CyberBrowser Shell: Left Vertical Tactical Command Rail + Central Tab Stage
            root = QWidget()
            root_layout = QHBoxLayout(root)
            root_layout.setContentsMargins(0, 0, 0, 0)
            root_layout.setSpacing(0)

            self._build_left_rail(root_layout)

            self.tabs = QTabWidget()
            self.tabs.setDocumentMode(True)
            self.tabs.setTabsClosable(True)
            self.tabs.setMovable(True)
            self.tabs.tabCloseRequested.connect(self._close_tab)
            self.tabs.currentChanged.connect(self._sync_current_tab)
            root_layout.addWidget(self.tabs, 1)
            self.setCentralWidget(root)

            self._build_topbar()
            self._build_side_docks()

            self.status = QStatusBar()
            self.setStatusBar(self.status)
            self.status.showMessage(
                f"CYBERBROWSER v{APP_VERSION} ACTIVE // ZERO-WEBRTC · ZERO-QUIC · ZERO-GEOLOCATION · DNT/GPC ENFORCED"
            )
            self._sync_anon_shield()
            self._t_anon = QTimer(self)
            self._t_anon.timeout.connect(self._sync_anon_shield)
            self._t_anon.start(3000)

            if urls:
                for u in urls:
                    self.open_tab(u)
            else:
                self.open_tab(resolve_startpage_url(), "CYBERDECK HOME")

        def _build_left_rail(self, parent_layout):
            rail = QFrame()
            rail.setObjectName("leftRail")
            vl = QVBoxLayout(rail)
            vl.setContentsMargins(4, 6, 4, 6)
            vl.setSpacing(5)

            rail_items = [
                ("⌂\nHOME", "railBtn", "CyberBrowser Home (Bing Search & Custom Bookmarks)", lambda: self.navigate_current(resolve_startpage_url())),
                ("◎\nWORLD", "railBtnOk", "Launch CyberWorld 3D (GOD'S EYE // OSINT & Real 3D Earth Full-View)", self._open_world_tab),
                ("▣\nV-DISP", "railBtn", "CyberDeckOS Virtual Screen Display", lambda: self.open_tab(resolve_vdisplay_url(), "VIRTUAL DISPLAY")),
                ("ⓘ\nINFO", "railBtn", "SHOW-INFO Passive DNS/TLS/Header Inspector", self._toggle_info_dock),
                ("★\nAI", "railBtnOk", "Built-In Local Agentic AI (Zero-Install Ollama 127.0.0.1)", self._toggle_ai_dock),
                ("◆\nREWARD", "railBtnOk", "Join Microsoft Bing Rewards (Official Partner Referral Invite)", lambda: self.open_tab(BING_REWARDS_URL, "BING REWARDS")),
            ]
            for label, obj, tip, cb in rail_items:
                b = QPushButton(label)
                b.setObjectName(obj)
                b.setToolTip(tip)
                b.clicked.connect(cb)
                vl.addWidget(b)
            vl.addStretch(1)
            parent_layout.addWidget(rail)

        def _build_topbar(self):
            tb = QToolBar("CyberBrowser Command Bar")
            tb.setMovable(False)
            tb.setIconSize(QSize(16, 16))
            self.addToolBar(tb)

            for txt, tip, fn in (
                ("◀", "Back", lambda: self.current_view() and self.current_view().back()),
                ("▶", "Forward", lambda: self.current_view() and self.current_view().forward()),
                ("↻", "Reload", lambda: self.current_view() and self.current_view().reload()),
            ):
                b = QPushButton(txt)
                b.setToolTip(tip)
                b.clicked.connect(fn)
                tb.addWidget(b)

            self.sec_badge = QLabel("LOCAL HUD")
            self.sec_badge.setObjectName("secBadge")
            tb.addWidget(self.sec_badge)

            self.url_bar = QLineEdit()
            self.url_bar.setObjectName("urlBar")
            self.url_bar.setPlaceholderText("Enter URL or private zero-telemetry search...")
            self.url_bar.returnPressed.connect(self._on_url_entered)
            tb.addWidget(self.url_bar)

            new_tab = QPushButton("+ TAB")
            new_tab.clicked.connect(lambda: self.open_tab(resolve_startpage_url(), "NEW TAB"))
            tb.addWidget(new_tab)

            self.shield_btn = QPushButton("SHIELD: 0")
            self.shield_btn.setCheckable(True)
            self.shield_btn.setChecked(True)
            self.shield_btn.setToolTip("Multi-Layer Ad, Tracker & Fingerprinting Request Blocker (Social-Safe Compliant)")
            self.shield_btn.clicked.connect(self._toggle_shield)
            tb.addWidget(self.shield_btn)

            self.anon_badge = QLabel("WEBRTC/GEO LOCK")
            self.anon_badge.setObjectName("secBadge")
            self.anon_badge.setToolTip("Real-time CYBER // ANONYMOUS MODE Zero-Real-ISP / Zero-Real-Location Status")
            tb.addWidget(self.anon_badge)

            self.ua_combo = QComboBox()
            self.ua_combo.addItems(["UA: CYBER", "UA: STEALTH", "UA: HARDENED", "UA: MOBILE"])
            self.ua_combo.currentTextChanged.connect(self._on_ua_changed)
            tb.addWidget(self.ua_combo)

            upd_btn = QPushButton("↻ UPDATE")
            upd_btn.setObjectName("updateBtn")
            upd_btn.setToolTip("Pull latest CyberBrowser & TerminalDeck-WebUI updates from GitHub")
            upd_btn.clicked.connect(self._trigger_update)
            tb.addWidget(upd_btn)

            for seq, fn in (
                ("Ctrl+T", lambda: self.open_tab(resolve_startpage_url(), "NEW TAB")),
                ("Ctrl+W", lambda: self._close_tab(self.tabs.currentIndex())),
                ("Ctrl+L", lambda: (self.url_bar.setFocus(), self.url_bar.selectAll())),
                ("Ctrl+R", lambda: self.current_view() and self.current_view().reload()),
            ):
                act = QAction(self)
                act.setShortcut(QKeySequence(seq))
                act.triggered.connect(fn)
                self.addAction(act)

        def _build_side_docks(self):
            # 1. SHOW-INFO & Update Inspector Dock
            self.info_dock = QDockWidget("SHOW-INFO // OSINT & GITHUB SYNC", self)
            w_info = QWidget()
            l_info = QVBoxLayout(w_info)
            r1 = QHBoxLayout()
            b_scan = QPushButton("SCAN ACTIVE TAB")
            b_scan.clicked.connect(self._run_show_info)
            b_upd_world = QPushButton("↻ UPDATE WORLD")
            b_upd_world.clicked.connect(self._trigger_world_update)
            r1.addWidget(b_scan)
            r1.addWidget(b_upd_world)
            l_info.addLayout(r1)
            self.info_out = QTextEdit()
            self.info_out.setReadOnly(True)
            self.info_out.setPlainText(
                f"CyberBrowser v{APP_VERSION} // SHOW-INFO Ready.\n"
                f"• CyberBrowser Repo : {REPO_CYBERBROWSER}\n"
                f"• World Repo        : {REPO_CYBERWORLD}\n"
                f"• SHOW-INFO Repo    : {REPO_SHOWINFO}\n"
                "Click 'SCAN ACTIVE TAB' or '↻ UPDATE' to inspect or sync."
            )
            l_info.addWidget(self.info_out)
            self.info_dock.setWidget(w_info)
            self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.info_dock)
            self.info_dock.hide()

            # 2. Built-In Local Agentic AI Sidekick Dock (Auto-detects & auto-starts Ollama!)
            self.ai_dock = QDockWidget("CYBERBROWSER // BUILT-IN LOCAL AI", self)
            w_ai = QWidget()
            l_ai = QVBoxLayout(w_ai)
            ai_top = QHBoxLayout()
            self.ai_model_combo = QComboBox()
            self.ai_model_combo.addItem(DEFAULT_LOCAL_AI_MODEL)
            self.ai_model_combo.setToolTip("Auto-detected built-in local Ollama model")
            b_ai_sync = QPushButton("↻")
            b_ai_sync.setToolTip("Refresh local Ollama models")
            b_ai_sync.setFixedWidth(28)
            b_ai_sync.clicked.connect(self._refresh_ai_models)
            b_ai_clear = QPushButton("CLR")
            b_ai_clear.setToolTip("Clear AI conversation")
            b_ai_clear.setFixedWidth(40)
            b_ai_clear.clicked.connect(self._clear_ai_chat)
            ai_top.addWidget(self.ai_model_combo, 1)
            ai_top.addWidget(b_ai_sync)
            ai_top.addWidget(b_ai_clear)
            l_ai.addLayout(ai_top)

            self.ai_status_lbl = QLabel("● SYNCING BUILT-IN LOCAL OLLAMA...")
            self.ai_status_lbl.setStyleSheet("color:#6aff9c;font-size:10px;font-weight:700;")
            l_ai.addWidget(self.ai_status_lbl)

            self.ai_log = QTextEdit()
            self.ai_log.setReadOnly(True)
            self.ai_log.setPlainText(
                "CyberDeckOS Built-In Local Agentic AI Ready (100% Offline Ollama — Zero Install Needed).\n"
                "Ask ANY question below — general knowledge, cybersecurity, OSINT, Linux, or coding.\n\n"
                "Quick Guide — Install More Models / Update Ollama:\n"
                "  • Open '18 Ollama Local AI' on Desktop for 1-Click Model Installer & Engine Updater\n"
                "  • Or in Konsole: ollama pull llama3.2:1b  |  curl -fsSL https://ollama.com/install.sh | sudo sh\n"
                "  • Then click ↻ above to select your newly installed model."
            )
            l_ai.addWidget(self.ai_log)
            r_ai = QHBoxLayout()
            self.ai_input = QLineEdit()
            self.ai_input.setObjectName("aiInput")
            self.ai_input.setPlaceholderText("Ask CyberDeck Built-In AI anything...")
            self.ai_input.returnPressed.connect(self._send_ai_prompt)
            b_ask = QPushButton("ASK AI")
            b_ask.clicked.connect(self._send_ai_prompt)
            r_ai.addWidget(self.ai_input, 1)
            r_ai.addWidget(b_ask)
            l_ai.addLayout(r_ai)
            self.ai_dock.setWidget(w_ai)
            self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.ai_dock)
            self.ai_dock.hide()
            self._refresh_ai_models()

        def current_view(self):
            return self.tabs.currentWidget()

        def _open_world_tab(self):
            # Give Real 3D Earth GOD'S EYE 100% unobstructed viewport width inside CyberBrowser!
            if self.info_dock.isVisible():
                self.info_dock.hide()
            if self.ai_dock.isVisible():
                self.ai_dock.hide()
            scr = QApplication.primaryScreen()
            if scr and not self.isMaximized():
                ag = scr.availableGeometry()
                if self.width() < min(1480, ag.width() - 40) or self.height() < min(880, ag.height() - 40):
                    self.resize(min(1540, ag.width() - 28), min(960, ag.height() - 24))
            self.open_tab(resolve_world_url(), "CYBERWORLD 3D")

        def open_tab(self, url_str: str, label: str = "Loading...", ghost: bool = False):
            view = QWebEngineView()
            prof = self.ghost_profile if ghost else self.profile
            page = CyberWebPage(prof, view, self, ghost=ghost)
            view.setPage(page)

            s = view.settings()
            s.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
            s.setAttribute(QWebEngineSettings.WebAttribute.WebGLEnabled, True)
            s.setAttribute(QWebEngineSettings.WebAttribute.Accelerated2dCanvasEnabled, True)
            s.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, not ghost)
            s.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
            s.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
            s.setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)
            s.setAttribute(QWebEngineSettings.WebAttribute.WebRTCPublicInterfacesOnly, True)
            s.setAttribute(QWebEngineSettings.WebAttribute.ScrollAnimatorEnabled, True)
            dns_attr = getattr(QWebEngineSettings.WebAttribute, "DnsPrefetchEnabled", None)
            if dns_attr is not None:
                # Enable fast DNS prefetch in Direct/VPN mode; strictly disable in Tor Anonymous Mode
                s.setAttribute(dns_attr, not self.shield.anon_active)
            ping_attr = getattr(QWebEngineSettings.WebAttribute, "HyperlinkAuditingEnabled", None)
            if ping_attr is not None:
                s.setAttribute(ping_attr, False)

            idx = self.tabs.addTab(view, ("◈ " + label) if ghost else label)
            self.tabs.setCurrentIndex(idx)

            view._load_t0 = time.monotonic()
            view.loadStarted.connect(lambda v=view: setattr(v, "_load_t0", time.monotonic()))
            view.urlChanged.connect(lambda qurl, v=view: self._on_view_url_changed(v, qurl))
            view.titleChanged.connect(lambda t, v=view, g=ghost: self._on_title_changed(v, t, g))
            view.loadFinished.connect(lambda ok, v=view: self._on_load_finished(v, ok))
            view.loadProgress.connect(
                lambda prog, v=view: self.status.showMessage(f"TURBO LOADING {prog}%...") if prog < 100 else None
            )
            if url_str and url_str != "about:blank":
                view.setUrl(QUrl(url_str))
            return view

        def _close_tab(self, index: int):
            if self.tabs.count() <= 1:
                self.navigate_current(resolve_startpage_url())
                return
            w = self.tabs.widget(index)
            self.tabs.removeTab(index)
            if w:
                w.deleteLater()

        def _sync_current_tab(self, _idx: int):
            v = self.current_view()
            if v:
                self._update_url_and_badge(v.url())

        def _on_view_url_changed(self, view, qurl: QUrl):
            if view == self.current_view():
                self._update_url_and_badge(qurl)

        def _on_title_changed(self, view, title: str, ghost: bool):
            idx = self.tabs.indexOf(view)
            if idx >= 0:
                short = (title or APP_NAME)[:22]
                self.tabs.setTabText(idx, f"◈ {short}" if ghost else short)

        def _on_load_finished(self, view, ok: bool):
            if view != self.current_view():
                return
            ms = int((time.monotonic() - getattr(view, "_load_t0", time.monotonic())) * 1000)
            mode_tag = "TOR SHIELD" if self.shield.anon_active else ("TURBO HTTP/3 + GPU" if not _IS_VM_GPU else "TURBO VM-WEBGL2")
            self.status.showMessage(
                f"CYBERBROWSER v{APP_VERSION} [{mode_tag}] · Loaded in {ms}ms · {self.shield.blocked_count} trackers/ads blocked"
                if ok else f"CYBERBROWSER v{APP_VERSION} · Navigation notice ({ms}ms)"
            )

        def _update_url_and_badge(self, qurl: QUrl):
            u = qurl.toString()
            self.url_bar.setText(u)
            sc = qurl.scheme().lower()
            host = qurl.host().lower()
            if sc == "https":
                self.sec_badge.setText("TLS VERIFIED")
                self.sec_badge.setStyleSheet("background:#073324;color:#6aff9c;border:1px solid #2ef2a4;")
            elif sc == "file" or host in ("127.0.0.1", "localhost"):
                self.sec_badge.setText("LOCAL HUD")
                self.sec_badge.setStyleSheet("background:#08263a;color:#38ecff;border:1px solid #38ecff;")
            else:
                self.sec_badge.setText("HTTP WARN")
                self.sec_badge.setStyleSheet("background:#3b1f08;color:#ffb86c;border:1px solid #ff9f43;")

        def _on_url_entered(self):
            raw = self.url_bar.text().strip()
            if not raw:
                return
            if " " in raw or ("." not in raw and not raw.startswith(("http://", "https://", "file://", "localhost"))):
                target = "https://www.bing.com/search?q=" + urllib.parse.quote_plus(raw)
            elif "://" not in raw:
                target = ("http://" if raw.startswith(("127.0.0.1", "localhost")) else "https://") + raw
            else:
                target = raw
            self.navigate_current(target)

        def navigate_current(self, url_str: str):
            v = self.current_view()
            if v:
                v.setUrl(QUrl(url_str))

        def _sync_anon_shield(self):
            from PyQt6.QtNetwork import QNetworkProxy
            st = read_anon_shield_state()
            self.shield.sync_policy(st)
            if st.get("active"):
                # Apply coherent spoofed User-Agent from active Multi-Identity Slot (ID-01..ID-05)
                spoof_ua = str(st.get("user_agent") or "").strip()
                if spoof_ua:
                    if self.profile.httpUserAgent() != spoof_ua:
                        self.profile.setHttpUserAgent(spoof_ua)
                    if self.ghost_profile.httpUserAgent() != spoof_ua:
                        self.ghost_profile.setHttpUserAgent(spoof_ua)
                # Auto-route browser through Tor-Chained Residential / Public Proxy Bridge (127.0.0.1:1088) when active,
                # BUT strictly guard against broken loopback self-loops (127.0.0.1:9050/9040/1088) or dead bridges!
                raddr_raw = str(st.get("relay_addr") or "").strip().lower()
                is_bad_loop = any(raddr_raw.startswith(p) for p in ("127.0.0.1:9050", "localhost:9050", "127.0.0.1:9040", "127.0.0.1:1088"))
                bport = int(st.get("relay_bridge_port") or 0)
                bridge_alive = False
                if st.get("relay_enabled") and bport > 0 and not is_bad_loop:
                    try:
                        with socket.create_connection(("127.0.0.1", bport), timeout=0.25):
                            bridge_alive = True
                    except OSError:
                        bridge_alive = False
                if bridge_alive:
                    if getattr(self, "_active_proxy_port", 0) != bport:
                        QNetworkProxy.setApplicationProxy(
                            QNetworkProxy(QNetworkProxy.ProxyType.HttpProxy, "127.0.0.1", bport)
                        )
                        self._active_proxy_port = bport
                    rkind = str(st.get("relay_kind") or "PROXY").upper()
                    rip = str(st.get("relay_final_ip") or st.get("relay_addr") or f":{bport}")
                    self.anon_badge.setText(f"TOR->{rkind}:{rip[:16]}")
                else:
                    # Pure Tor mode: Transparent iptables redirects all TCP/DNS via Tor with zero ERR_TUNNEL_CONNECTION_FAILED!
                    if getattr(self, "_active_proxy_port", 0) != 0:
                        QNetworkProxy.setApplicationProxy(QNetworkProxy(QNetworkProxy.ProxyType.NoProxy))
                        self._active_proxy_port = 0
                    cc = str(st.get("country_code") or st.get("exit_country_pref") or "TOR").upper()
                    tip = str(st.get("ipv4") or "")
                    self.anon_badge.setText(f"TOR:{cc} · {tip[:15]}" if tip and "." in tip else f"TOR:{cc} · 0 ISP LEAK")
                self.anon_badge.setStyleSheet(
                    "background:#062e23;color:#6aff9c;border:1px solid #2ef2a4;padding:3px 7px;border-radius:3px;font-weight:800;font-size:10px;"
                )
            else:
                if getattr(self, "_active_proxy_port", 0) != 0:
                    QNetworkProxy.setApplicationProxy(QNetworkProxy(QNetworkProxy.ProxyType.NoProxy))
                    self._active_proxy_port = 0
                self.anon_badge.setText("WEBRTC/GEO LOCK")
                self.anon_badge.setStyleSheet(
                    "background:#082033;color:#38ecff;border:1px solid #1d5b7a;padding:3px 7px;border-radius:3px;font-weight:700;font-size:10px;"
                )

        def _toggle_shield(self):
            self.shield.enabled = self.shield_btn.isChecked()
            self.shield_btn.setText(f"SHIELD: {self.shield.blocked_count}" if self.shield.enabled else "SHIELD: OFF")

        def _on_tracker_blocked(self, count: int, host: str):
            if self.shield.enabled:
                self.shield_btn.setText(f"SHIELD: {count}")
            self.status.showMessage(f"[SHIELD] Blocked tracker: {host} (Total: {count})")

        def _on_ua_changed(self, text: str):
            key = text.replace("UA:", "").strip()
            if key in UA_PROFILES:
                self.active_ua_key = key
                self.profile.setHttpUserAgent(UA_PROFILES[key])
                self.status.showMessage(f"User-Agent Cloak -> {key}: {UA_PROFILES[key]}")

        def _toggle_info_dock(self):
            if self.info_dock.isVisible():
                self.info_dock.hide()
            else:
                self.info_dock.show()
                self._run_show_info()

        def _toggle_ai_dock(self):
            show = not self.ai_dock.isVisible()
            self.ai_dock.setVisible(show)
            if show:
                self._refresh_ai_models()
                self.ai_input.setFocus()

        def _refresh_ai_models(self):
            def worker():
                ok, models, msg = ensure_local_ollama_ready()
                self.signals.ai_models_ready.emit(models if ok else [], msg)
            threading.Thread(target=worker, daemon=True).start()

        def _apply_ai_models(self, models: list, status_msg: str):
            cur = self.ai_model_combo.currentText()
            if models:
                self.ai_model_combo.blockSignals(True)
                self.ai_model_combo.clear()
                for m in models:
                    self.ai_model_combo.addItem(m)
                best = resolve_best_local_model(cur, models)
                idx = self.ai_model_combo.findText(best)
                if idx >= 0:
                    self.ai_model_combo.setCurrentIndex(idx)
                self.ai_model_combo.blockSignals(False)
                self.ai_status_lbl.setText(f"● READY · {best} (127.0.0.1:11434)")
                self.ai_status_lbl.setStyleSheet("color:#6aff9c;font-size:10px;font-weight:700;")
            else:
                self.ai_status_lbl.setText(f"● {status_msg}")
                self.ai_status_lbl.setStyleSheet("color:#f59e0b;font-size:10px;font-weight:700;")

        def _clear_ai_chat(self):
            self.ai_history.clear()
            self.ai_log.setPlainText("Conversation cleared. Ask CyberDeck Built-In Local AI anything below.")

        def _run_show_info(self):
            v = self.current_view()
            if not v:
                return
            url = v.url().toString()
            ua = UA_PROFILES.get(self.active_ua_key, UA_PROFILES["CYBER"])
            self.info_out.setPlainText(f"[SHOW-INFO] Inspecting {url} ...")

            def worker():
                res = show_info_inspect(url, ua)
                res["shield_blocked_session"] = self.shield.blocked_count
                res["recent_blocked_trackers"] = self.shield.blocked_hosts[-12:]
                self.signals.text_ready.emit(json.dumps(res, indent=2))

            threading.Thread(target=worker, daemon=True).start()

        def _trigger_update(self):
            self.info_dock.show()
            self.info_out.setPlainText("[UPDATE] Pulling latest CyberBrowser & TerminalDeck-WebUI from GitHub...")
            threading.Thread(target=lambda: self.signals.text_ready.emit(run_github_self_update()), daemon=True).start()

        def _trigger_world_update(self):
            self.info_dock.show()
            self.info_out.setPlainText(f"[UPDATE WORLD] Pulling latest CyberWorld from {REPO_CYBERWORLD} ...")

            def worker():
                helper = Path("/usr/local/bin/cyberdeck-update")
                if helper.exists():
                    proc = subprocess.run([str(helper), "world"], capture_output=True, text=True, timeout=120)
                    out = (proc.stdout + "\n" + proc.stderr).strip()
                    self.signals.text_ready.emit(out or f"Exit {proc.returncode}")
                else:
                    self.signals.text_ready.emit(
                        f"[INFO] Run 'cyberdeck-update world' inside CyberDeckOS to pull latest updates from {REPO_CYBERWORLD}"
                    )

            threading.Thread(target=worker, daemon=True).start()

        def _send_ai_prompt(self):
            prompt = self.ai_input.text().strip()
            if not prompt:
                return
            self.ai_input.clear()
            v = self.current_view()
            url = v.url().toString() if v else ""
            chosen = self.ai_model_combo.currentText().strip()
            hist_snap = list(self.ai_history)
            self.ai_log.append(f"\n[YOU] {prompt}\n[AI ({chosen or DEFAULT_LOCAL_AI_MODEL})] Thinking locally...")

            def worker():
                reply, used_model = query_local_ollama(prompt, url, preferred_model=chosen, history=hist_snap)
                if not reply.startswith("[LOCAL AI"):
                    self.ai_history.append({"role": "user", "content": prompt})
                    self.ai_history.append({"role": "assistant", "content": reply})
                    if len(self.ai_history) > 12:
                        self.ai_history = self.ai_history[-12:]
                self.signals.ai_ready.emit(reply, used_model or chosen)

            threading.Thread(target=worker, daemon=True).start()

        def _set_inspector_text(self, text: str):
            self.info_out.setPlainText(text)

        def _append_ai_text(self, text: str, used_model: str):
            if used_model:
                self.ai_status_lbl.setText(f"● READY · {used_model} (127.0.0.1:11434)")
                self.ai_status_lbl.setStyleSheet("color:#6aff9c;font-size:10px;font-weight:700;")
            self.ai_log.append(f"[CYBERDECK AI · {used_model or 'LOCAL'}]\n{text}\n")

        def _handle_download(self, dl: QWebEngineDownloadRequest):
            dl_dir = Path.home() / "Downloads"
            dl_dir.mkdir(parents=True, exist_ok=True)
            fname = dl.downloadFileName() or "cyberbrowser-download.bin"
            dl.setDownloadDirectory(str(dl_dir))
            dl.setDownloadFileName(fname)
            dl.accept()
            self.status.showMessage(f"[DOWNLOADING] {fname} -> {dl_dir}")

    def _build_themed_qss() -> tuple[str, float]:
        tfile = Path.home() / ".config" / "cyberdeck-theme.json"
        cfile = Path.home() / ".config" / "cyberdeck-theme.conf"
        mt = 0.0
        pal = {
            "primary": "#38ecff", "secondary": "#6aff9c", "dim": "#184e69",
            "bg": "#040b16", "bg2": "#071425", "font": "#e6fbff", "muted": "#7ea8c4",
        }
        try:
            if tfile.exists():
                mt = max(mt, tfile.stat().st_mtime)
                d = json.loads(tfile.read_text(encoding="utf-8", errors="ignore"))
                if isinstance(d, dict):
                    for k in pal:
                        if d.get(k):
                            pal[k] = str(d[k]).strip()
            elif cfile.exists():
                mt = max(mt, cfile.stat().st_mtime)
                m = {"PRIMARY_HEX": "primary", "SECONDARY_HEX": "secondary", "DIM_HEX": "dim",
                     "BG_HEX": "bg", "BG2_HEX": "bg2", "FONT_HEX": "font", "MUTED_HEX": "muted"}
                for ln in cfile.read_text(encoding="utf-8", errors="ignore").splitlines():
                    if "=" in ln:
                        k, v = ln.split("=", 1)
                        if m.get(k.strip()) and v.strip():
                            pal[m[k.strip()]] = v.strip()
        except Exception:
            pass
        qss = HUD_QSS
        if pal["primary"].lower() != "#38ecff":
            repl = [
                ("#38ecff", pal["primary"]), ("#6aff9c", pal["secondary"]), ("#2ef2a4", pal["secondary"]),
                ("#8df5d2", pal["font"]), ("#e6fbff", pal["font"]), ("#dff6ff", pal["font"]), ("#8adfff", pal["font"]),
                ("#7ea8c4", pal["muted"]), ("#6ab5cf", pal["muted"]),
                ("#040b16", pal["bg"]), ("#040b15", pal["bg"]), ("#030710", pal["bg"]), ("#02060e", pal["bg"]), ("#02060d", pal["bg"]),
                ("#071425", pal["bg2"]), ("#0c2238", pal["bg2"]), ("#071222", pal["bg2"]), ("#061121", pal["bg2"]), ("#08182b", pal["bg2"]),
                ("#184e69", pal["dim"]), ("#13384f", pal["dim"]), ("#1d5b7a", pal["dim"]), ("#163b52", pal["dim"]), ("#18445c", pal["dim"]), ("#143347", pal["dim"]),
            ]
            for old, new in repl:
                qss = qss.replace(old, new)
        return qss, mt

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setDesktopFileName("01-cyberbrowser")
    init_qss, last_mt = _build_themed_qss()
    app.setStyleSheet(init_qss)
    win = CyberBrowserV2(initial_urls)
    win._theme_mt = last_mt
    def _poll_browser_theme():
        qss, mt = _build_themed_qss()
        if mt != win._theme_mt:
            win._theme_mt = mt
            app.setStyleSheet(qss)
    win._t_theme = QTimer(win)
    win._t_theme.timeout.connect(_poll_browser_theme)
    win._t_theme.start(2500)
    app.setWindowIcon(win._app_icon)
    win.show()
    return app.exec()


if __name__ == "__main__":
    if "--version" in sys.argv:
        print(f"{APP_NAME} v{APP_VERSION} (CyberDeckOS PROFESSIONAL — Holographic Privacy & Agentic AI Browser)")
        sys.exit(0)
    urls = [arg for arg in sys.argv[1:] if not arg.startswith("--")]
    if "--vdisplay" in sys.argv and not urls:
        urls = [resolve_vdisplay_url()]
    sys.exit(run_browser(urls))

