"""Self-generated health alerts for a split-view DNS secondary."""

from __future__ import annotations

import fcntl
import json
import logging
import os
import re
import socket
import subprocess
import sys
import tempfile
from datetime import UTC, datetime, timedelta
from email.message import EmailMessage
from pathlib import Path

ZONES = (
    "intelisis.com.ar",
    "aero.com.ar",
    "polodesalud.com.ar",
    "15.168.192.in-addr.arpa",
)
EXTERNAL_ZONES = ZONES[:3] + (
    "100.121.138.in-addr.arpa",
    "101.121.138.in-addr.arpa",
    "102.121.138.in-addr.arpa",
    "103.121.138.in-addr.arpa",
)
EXTERNAL_KEY = Path("/etc/bind/dns-public-transfer.key")
PRIMARY = "192.168.25.100"
STATE_DIR = Path("/var/lib/dns-self-monitor")
FAILURE_THRESHOLD = 3
EXPIRY_WARNING = timedelta(days=3)
LOGGER = logging.getLogger("dns-self-monitor")


def command(*args: str) -> str:
    result = subprocess.run(
        args, check=True, capture_output=True, text=True, timeout=15
    )
    return result.stdout


def soa(server: str, zone: str, key_file: Path | None = None) -> int:
    key_args = ("-k", str(key_file)) if key_file is not None else ()
    output = command(
        "/usr/bin/dig",
        *key_args,
        "+norecurse",
        "+time=3",
        "+tries=1",
        "+noall",
        "+comments",
        "+answer",
        f"@{server}",
        zone,
        "SOA",
    )
    if "status: NOERROR" not in output or not re.search(
        r"^;; flags:.*\baa\b", output, re.MULTILINE
    ):
        raise ValueError(f"{server} did not return an authoritative SOA for {zone}")
    match = re.search(
        r"^\S+\s+\d+\s+IN\s+SOA\s+\S+\s+\S+\s+(\d+)\b",
        output,
        re.MULTILINE,
    )
    if not match:
        raise ValueError(f"{server} returned no SOA serial for {zone}")
    return int(match.group(1))


def expiry(zone: str, view: str = "Internal") -> datetime:
    output = command("/usr/sbin/rndc", "zonestatus", zone, "IN", view)
    match = re.search(r"^expires:\s*(.+)$", output, re.MULTILINE)
    if not match:
        raise ValueError(f"Zone expiry is unavailable for {zone}")
    return datetime.strptime(match.group(1), "%a, %d %b %Y %H:%M:%S GMT").replace(
        tzinfo=UTC
    )


def inspect(now: datetime) -> dict[str, str | None]:
    checks: dict[str, str | None] = {}
    try:
        command("/usr/bin/systemctl", "is-active", "--quiet", "named")
        checks["named"] = None
    except (OSError, subprocess.SubprocessError) as error:
        checks["named"] = f"BIND is not active: {error}"
        return checks

    for view, zones, key_file in (
        ("Internal", ZONES, None),
        ("External", EXTERNAL_ZONES, EXTERNAL_KEY),
    ):
        prefix = "" if view == "Internal" else "External:"
        for zone in zones:
            try:
                local = soa("127.0.0.1", zone, key_file)
                primary = soa(PRIMARY, zone, key_file)
                if local != primary:
                    raise ValueError(f"serial mismatch: local {local}, primary {primary}")
                checks[f"{prefix}serial:{zone}"] = None
            except (OSError, subprocess.SubprocessError, ValueError) as error:
                checks[f"{prefix}serial:{zone}"] = str(error)
            try:
                expires = expiry(zone, view)
                if expires - now < EXPIRY_WARNING:
                    raise ValueError(f"zone expires at {expires.isoformat()}")
                checks[f"{prefix}expiry:{zone}"] = None
            except (OSError, subprocess.SubprocessError, ValueError) as error:
                checks[f"{prefix}expiry:{zone}"] = str(error)

    try:
        output = command(
            "/usr/bin/dig",
            "+time=5",
            "+tries=1",
            "+noall",
            "+comments",
            "+answer",
            "@127.0.0.1",
            "ietf.org",
            "A",
        )
        if "status: NOERROR" not in output or not re.search(
            r"^;; flags:.*\bad\b", output, re.MULTILINE
        ) or not re.search(r"\sIN\s+A\s+\d+\.\d+\.\d+\.\d+", output):
            raise ValueError("DNSSEC-validating external resolution failed")
        checks["external-resolution"] = None
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        checks["external-resolution"] = str(error)
    return checks


def notify(name: str, detail: str | None) -> None:
    hostname = socket.gethostname().split(".", 1)[0].lower()
    if hostname not in {"dns-cor", "dns-tic"}:
        raise ValueError(f"Unrecognized DNS self-monitor hostname: {hostname}")
    message = EmailMessage()
    message["From"] = f"{hostname} <infrastructure@intelisis.com.ar>"
    message["To"] = "sistemas@intelisis.com.ar"
    message["Subject"] = (
        f"[{hostname}] DNS {'recovered' if detail is None else 'alert'}: {name}"
    )
    message.set_content(
        f"DNS self-monitor: {hostname}.intelisis.com.ar\n"
        f"Check: {name}\n"
        f"Status: {'recovered' if detail is None else detail}\n"
        "Mail was queued locally; delivery depends on the network and mail service.\n"
    )
    subprocess.run(
        [
            "/usr/sbin/sendmail",
            "-oi",
            "-t",
            "-f",
            "infrastructure@intelisis.com.ar",
        ],
        input=message.as_bytes(),
        check=True,
        capture_output=True,
        timeout=20,
    )


def update(
    state: dict[str, dict[str, object]], checks: dict[str, str | None]
) -> bool:
    delivery_failed = False
    for name, detail in checks.items():
        item = state.setdefault(name, {"failures": 0, "active": False})
        failures = item.get("failures")
        active = item.get("active")
        if type(failures) is not int or failures < 0 or type(active) is not bool:
            raise ValueError(f"Invalid persisted alert state for {name}")
        item["failures"] = 0 if detail is None else failures + 1
        should_send = (detail is not None and not active and item["failures"] >= FAILURE_THRESHOLD) or (
            detail is None and active
        )
        if should_send:
            try:
                notify(name, detail)
            except (OSError, subprocess.SubprocessError, ValueError) as error:
                LOGGER.error("Alert enqueue failed for %s: %s", name, error)
                delivery_failed = True
            else:
                item["active"] = detail is not None
                LOGGER.warning("Alert transition queued for %s", name)
        if detail is not None:
            LOGGER.warning("%s: %s", name, detail)
    return not delivery_failed


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    STATE_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    state_file = STATE_DIR / "state.json"
    with (STATE_DIR / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = json.loads(state_file.read_text()) if state_file.exists() else {}
        if not isinstance(state, dict):
            raise ValueError("Invalid persisted DNS monitor state")
        ok = update(state, inspect(datetime.now(UTC)))
        fd, temporary = tempfile.mkstemp(prefix=".state-", dir=STATE_DIR)
        try:
            with os.fdopen(fd, "w") as stream:
                json.dump(state, stream, sort_keys=True)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, state_file)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
        return 0 if ok else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, subprocess.SubprocessError, ValueError, json.JSONDecodeError) as error:
        LOGGER.error("DNS self-monitor failed: %s", error)
        sys.exit(1)
