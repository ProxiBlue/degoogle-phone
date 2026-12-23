"""Local stdio MCP. No phone mutations, credentials, user files or provisioning tools."""
import hashlib
import json
import math
import os
import re
import ssl
import subprocess
import tempfile
from http.client import HTTPSConnection
from pathlib import Path
from typing import Any, Literal
from urllib.parse import urlsplit
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Android migration rehearsal", log_level="WARNING")
Service = Literal["nextcloud", "immich"]
Fixture = Literal["contacts", "calendar", "photos"]
KEEP = {"keep_source": True, "cutover_authorized": False}
ADAPTERS = {"com.android.contacts": "contacts", "com.android.calendar": "calendar",
            "com.google.android.gms.chromesync": "chrome", "com.google.android.gms.games": "games",
            "com.google.android.location.reporting": "location_reporting"}


def summarize(content):
    active = False
    rows = []
    accounts = 0
    for line in content.splitlines():
        if line.startswith("Account "):
            active = line.rstrip().endswith(" u0 com.google")
            accounts += int(active)
        fields = line.split()
        if active and len(fields) >= 4 and fields[0] in ADAPTERS and fields[3] == "Total":
            rows.append(dict(service=ADAPTERS[fields[0]], enabled=fields[2] == 'true',
                             recorded_success="SUCCESS" in fields))
    match = re.search(r'Auto sync:.*?\bu0=(true|false)', content)
    return {**KEEP, "google_sync_sections": accounts or "unknown",
            "master_sync": match[1] if match else "unknown", "adapters": rows,
            "warning": "Sync records cannot establish what data moved. Missing rows are inconclusive."}


@mcp.tool()
def phone_sync_report() -> dict[str, Any]:
    """Read aggregate sync status on the locally pinned personal Android device. No identifiers returned."""
    serial, model = os.getenv("DEMO_SERIAL"), os.getenv("DEMO_MODEL")
    if not serial or not model:
        return {**KEEP, "status": "no device configured"}
    def read(*args):
        return subprocess.check_output(["adb", "-s", serial, "shell", *args], stderr=subprocess.DEVNULL,
                                       timeout=15, text=True, errors="replace").strip()
    try:
        if read("getprop", "ro.product.model") != model or read("am", "get-current-user") != "0":
            return {**KEEP, "status": "device or profile mismatch"}
        return summarize(read("dumpsys", "content"))
    except (OSError, subprocess.SubprocessError):
        return {**KEEP, "status": "unable to verify phone"}


@mcp.tool()
def check_destination(service: Service) -> dict[str, Any]:
    """Check a locally configured HTTPS endpoint only. Reachability never proves migration."""
    result = {**KEEP, "service": service, "migration_verified": False}
    key = service.upper()
    raw = os.getenv(key + "_URL")
    if not raw:
        return dict(result, status="customer endpoint needed")
    try:
        url = urlsplit(raw)
        if url.scheme != "https" or not url.hostname or url.username is not None or url.query or url.fragment:
            return dict(result, status="expected HTTPS base URL without credentials")
        context = ssl.create_default_context(cafile=os.getenv(key + "_CA") or None)
        conn = HTTPSConnection(url.hostname, url.port, timeout=6, context=context)
        try:
            path = "/status.php" if service == "nextcloud" else "/api/server/ping"
            conn.request("GET", url.path.rstrip("/") + path)
            response = conn.getresponse()
            if response.status != 200:
                return dict(result, status="unverified response")
            info = json.loads(response.read(16384))
            if not isinstance(info, dict):
                return dict(result, status="unexpected response")
            ok = (info.get("installed") is True and info.get("maintenance") is False
                  and info.get("needsDbUpgrade") is False and info.get("productname") == "Nextcloud"
                  if service == "nextcloud" else info.get("res") == "pong")
            return dict(result, status="reachable only" if ok else "unverified or unavailable")
        finally:
            conn.close()
    except Exception:
        return dict(result, status="endpoint or TLS check failed")


@mcp.tool()
def rehearse_migration(item: Fixture, scenario: Literal["success", "unavailable", "corrupt"]) -> dict[str, Any]:
    """Exercise local synthetic copy and recovery, including failure paths. Never accesses customer files."""
    data = {"contacts": b"BEGIN:VCARD\r\nVERSION:3.0\r\nFN:Example\r\nEND:VCARD\r\n",
            "calendar": b"BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Demo//EN\r\nBEGIN:VEVENT\r\nUID:demo\r\nDTSTAMP:20300101T000000Z\r\nDTSTART:20300101T010000Z\r\nSUMMARY:Sample\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n",
            "photos": b"P6\n1 1\n255\n\x00\xa0\xff"}[item]
    with tempfile.TemporaryDirectory() as tmp:
        src, dst, restored = [Path(tmp)/p for p in ("source","destination","recovery")]
        src.write_bytes(data)
        if scenario != "unavailable":
            dst.write_bytes(src.read_bytes() if scenario == "success" else data[:-1])
            restored.write_bytes(dst.read_bytes())
        verified = restored.exists() and hashlib.sha256(restored.read_bytes()).digest() == hashlib.sha256(data).digest()
        return {**KEEP, "synthetic_only": True, "item": item, "scenario": scenario,
                "source_intact": src.read_bytes() == data, "fixture_verified": verified,
                "next": "Verify actual import, two-way behaviour and recovery with owner" if verified else "Stop and preserve originals"}


@mcp.tool()
def estimate_immich(original_gib: int, growth_gib_month: int, outbound_gib_month: int,
                    backup_retention_percent: int = 120) -> dict[str, Any]:
    """Illustrative USD monthly costs for a dedicated photo server. No purchases or provider access."""
    values = [original_gib, growth_gib_month, outbound_gib_month, backup_retention_percent]
    if min(values) < 0 or max(values) > 1000000 or backup_retention_percent < 100:
        return {**KEEP, "status": "check inputs and include at least one complete media backup"}
    def budget(size):
        # 20% derived assets, then 20% of primary capacity kept free.
        primary = math.ceil(size * 1.2 / 0.8)
        backup = math.ceil(size * backup_retention_percent / 100) + 5
        volume = round(primary * 0.10, 2)
        storage = round(5 + max(0, backup - 250) * 0.02, 2)
        traffic = round(max(0, outbound_gib_month - 5000) * 0.01, 2)
        return dict(original_gib=size, volume_gib=primary, backup_gib=backup, compute_usd=48,
                    volume_usd=volume, backup_usd=storage, traffic_usd=traffic,
                    monthly_usd=round(48 + volume + storage + traffic, 2),
                    extra_exit_traffic_usd=round((max(0, outbound_gib_month + size - 5000)
                                               - max(0, outbound_gib_month - 5000)) * .01, 2),
                    needs_capacity_review=primary > 16384)
    return {**KEEP, "now": budget(original_gib), "after_12_months": budget(original_gib + growth_gib_month * 12),
            "basis": "Illustrative DigitalOcean USD. See demo/README.md for assumptions. Excludes labour, taxes and independent provider redundancy."}


if __name__ == "__main__":
    mcp.run(transport="stdio")
