"""Static frontend contract checks for notification severity, resets, and API URL."""
from __future__ import annotations

import re
from pathlib import Path

FRONTEND = Path(__file__).resolve().parents[2] / "frontend" / "src"


def test_alert_maps_all_severities_and_supports_dismissal():
    source = (FRONTEND / "components" / "Alert.jsx").read_text(encoding="utf-8")
    assert "success: 'success'" in source
    assert "error: 'danger'" in source
    assert "warning: 'warning'" in source
    assert "info: 'info'" in source
    assert "btn-close" in source
    assert "setTimeout" in source


def test_success_notifications_are_not_red():
    for path in (FRONTEND / "pages").glob("*.jsx"):
        source = path.read_text(encoding="utf-8")
        for match in re.finditer(r"<Alert[^>]*message=\{success\}[^>]*>", source, re.DOTALL):
            tag = match.group(0)
            assert 'variant="success"' in tag or 'type="success"' in tag, f"{path.name}: success alert missing success severity"


def test_no_async_event_current_target_reset_after_await():
    for path in (FRONTEND / "pages").glob("*.jsx"):
        source = path.read_text(encoding="utf-8")
        # React sets e.currentTarget to null once the synthetic event handler
        # yields across an await; handlers must capture the form first.
        for match in re.finditer(r"await [^\n]*;\s*[^\n]*e\.currentTarget\.reset\(\)", source):
            raise AssertionError(f"{path.name}: unsafe e.currentTarget.reset() after await: {match.group(0)[:120]}")
        assert not re.search(r"\be\.currentTarget\.reset\(\)", source), f"{path.name}: raw e.currentTarget.reset() found"


def test_api_base_and_error_message_extraction():
    api = (FRONTEND / "services" / "api.js").read_text(encoding="utf-8")
    assert "http://localhost:8010" in api
    assert "VITE_API_URL" in api
    assert "error.response?.data?.detail" in api
