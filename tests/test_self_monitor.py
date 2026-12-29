from __future__ import annotations

import subprocess
from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest

from dns_environment import self_monitor as monitor


def test_alert_requires_three_failures_and_sends_recovery() -> None:
    state: dict[str, dict[str, object]] = {}
    with patch.object(monitor, "notify") as notify:
        for _ in range(2):
            assert monitor.update(state, {"named": "not active"})
        notify.assert_not_called()
        assert monitor.update(state, {"named": "not active"})
        notify.assert_called_once_with("named", "not active")
        assert monitor.update(state, {"named": "still not active"})
        assert notify.call_count == 1
        assert monitor.update(state, {"named": None})
        assert notify.call_args_list[-1].args == ("named", None)
        assert state["named"] == {"failures": 0, "active": False}


def test_failed_enqueue_is_retried_without_claiming_success() -> None:
    state = {"named": {"failures": 2, "active": False}}
    with patch.object(
        monitor, "notify", side_effect=[OSError("queue unavailable"), None]
    ) as notify:
        assert not monitor.update(state, {"named": "not active"})
        assert state["named"]["active"] is False
        assert monitor.update(state, {"named": "not active"})
        assert state["named"]["active"] is True
        assert notify.call_count == 2


def test_failed_recovery_is_retried() -> None:
    state = {"named": {"failures": 3, "active": True}}
    with patch.object(
        monitor, "notify", side_effect=[subprocess.TimeoutExpired("sendmail", 20), None]
    ):
        assert not monitor.update(state, {"named": None})
        assert state["named"]["active"] is True
        assert monitor.update(state, {"named": None})
        assert state["named"]["active"] is False


def test_rejects_invalid_state() -> None:
    with pytest.raises(ValueError):
        monitor.update({"named": {"failures": True, "active": False}}, {"named": None})


def test_expiry_threshold_and_serial_mismatch() -> None:
    now = datetime(2026, 11, 12, tzinfo=UTC)
    with (
        patch.object(monitor, "command", return_value="status: NOERROR\n;; flags: qr rd ra ad;\nexample. 300 IN A 192.0.2.1"),
        patch.object(monitor, "soa", side_effect=lambda server, zone, key_file: 1 if server == "127.0.0.1" else 2),
        patch.object(monitor, "expiry", return_value=now + timedelta(days=2)),
    ):
        checks = monitor.inspect(now)
    assert checks["serial:intelisis.com.ar"] == "serial mismatch: local 1, primary 2"
    assert "zone expires" in checks["expiry:intelisis.com.ar"]
    assert checks["External:serial:intelisis.com.ar"] == "serial mismatch: local 1, primary 2"
    assert "zone expires" in checks["External:expiry:intelisis.com.ar"]


def test_split_views_use_separate_serial_queries_and_expiry() -> None:
    now = datetime(2026, 11, 13, tzinfo=UTC)
    with (
        patch.object(monitor, "command", return_value="status: NOERROR\n;; flags: qr rd ra ad;\nexample. 300 IN A 192.0.2.1"),
        patch.object(monitor, "soa", return_value=123) as soa,
        patch.object(monitor, "expiry", return_value=now + timedelta(days=10)) as expiry,
    ):
        checks = monitor.inspect(now)
    assert len(checks) == 24
    assert all(value is None for value in checks.values())
    soa.assert_any_call("127.0.0.1", "intelisis.com.ar", None)
    soa.assert_any_call(monitor.PRIMARY, "intelisis.com.ar", monitor.EXTERNAL_KEY)
    expiry.assert_any_call("intelisis.com.ar", "Internal")
    expiry.assert_any_call("intelisis.com.ar", "External")


def test_external_soa_uses_key_without_exposing_its_contents() -> None:
    output = "status: NOERROR\n;; flags: qr aa;\nexample. 300 IN SOA ns. host. 123 1 1 1 1\n"
    with patch.object(monitor, "command", return_value=output) as command:
        assert monitor.soa("127.0.0.1", "example", monitor.EXTERNAL_KEY) == 123
    assert command.call_args.args[1:3] == ("-k", str(monitor.EXTERNAL_KEY))


def test_expiry_selects_explicit_view() -> None:
    with patch.object(
        monitor, "command", return_value="expires: Tue, 01 Dec 2026 12:00:00 GMT\n"
    ) as command:
        assert monitor.expiry("example", "External") == datetime(2026, 12, 1, 12, tzinfo=UTC)
    command.assert_called_once_with("/usr/sbin/rndc", "zonestatus", "example", "IN", "External")


def test_soa_requires_authoritative_answer() -> None:
    output = ";; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 1\n;; flags: qr rd ra;\nexample. 300 IN SOA ns. host. 123 1 1 1 1\n"
    with patch.object(monitor, "command", return_value=output):
        with pytest.raises(ValueError, match="authoritative"):
            monitor.soa("127.0.0.1", "example")


@pytest.mark.parametrize("hostname", ["dns-cor", "dns-tic"])
def test_notification_identifies_originating_dns_server(hostname: str) -> None:
    with (
        patch.object(monitor.socket, "gethostname", return_value=hostname),
        patch.object(monitor.subprocess, "run") as run,
    ):
        monitor.notify("named", "not active")
    message = run.call_args.kwargs["input"].decode()
    assert f"From: {hostname} <infrastructure@intelisis.com.ar>" in message
    assert f"Subject: [{hostname}] DNS alert: named" in message
    assert f"DNS self-monitor: {hostname}.intelisis.com.ar" in message


def test_notification_rejects_unknown_host() -> None:
    with patch.object(monitor.socket, "gethostname", return_value="unknown"):
        with pytest.raises(ValueError, match="Unrecognized"):
            monitor.notify("named", "not active")
