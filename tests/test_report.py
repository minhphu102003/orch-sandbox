"""Tests tất định cho report.build_report / write_report — clock giả, không sleep."""

import json

import pytest

from report import build_report, write_report

CONFIG_NO_REFILL = {"rate": {"capacity": 5, "refill_per_second": 0.0}}


def ev(ts: float, cost: int, name: str) -> dict:
    return {"ts": ts, "cost": cost, "name": name}


# --- Hành vi cơ bản ---------------------------------------------------------


def test_empty_events_returns_empty_report() -> None:
    report = build_report(CONFIG_NO_REFILL, [])
    assert report == {"allowed": [], "blocked": [], "total_cost": 0}


def test_blocked_when_bucket_depleted() -> None:
    events = [ev(0, 3, "A"), ev(0, 3, "B"), ev(0, 2, "C")]
    report = build_report(CONFIG_NO_REFILL, events)
    assert report == {"allowed": ["A", "C"], "blocked": ["B"], "total_cost": 5}


def test_total_cost_is_int_and_sums_allowed_only() -> None:
    report = build_report(CONFIG_NO_REFILL, [ev(0, 3, "A"), ev(0, 4, "B")])
    assert report["total_cost"] == 3
    assert isinstance(report["total_cost"], int)


# --- Sắp xếp theo ts --------------------------------------------------------


def test_events_processed_in_ts_order_not_input_order() -> None:
    # Nếu xử lý theo thứ tự input thì B (cost 2) sẽ được duyệt trước;
    # theo ts tăng dần thì A chạy trước và B bị chặn.
    events = [ev(5.0, 2, "B"), ev(0.0, 1, "A")]
    config = {"rate": {"capacity": 2, "refill_per_second": 0.0}}
    report = build_report(config, events)
    assert report == {"allowed": ["A"], "blocked": ["B"], "total_cost": 1}


def test_equal_ts_keeps_input_order() -> None:
    # Cùng ts: A xuất hiện trước nên được tiêu token trước, B thiếu token bị chặn.
    config = {"rate": {"capacity": 3, "refill_per_second": 0.0}}
    events = [ev(1.0, 2, "A"), ev(1.0, 2, "B"), ev(1.0, 1, "C")]
    report = build_report(config, events)
    assert report["allowed"] == ["A", "C"]
    assert report["blocked"] == ["B"]


# --- Refill bằng clock giả (ts của event) ------------------------------------


def test_refill_between_events_allows_later_event() -> None:
    config = {"rate": {"capacity": 5, "refill_per_second": 2.0}}
    events = [ev(0, 5, "A"), ev(1.0, 3, "B"), ev(2.0, 2, "C")]
    report = build_report(config, events)
    # A tiêu hết 5 token; B tại ts=1 mới được refill 2 (<3) nên bị chặn;
    # C tại ts=2 đủ 2 token nên được duyệt.
    assert report == {"allowed": ["A", "C"], "blocked": ["B"], "total_cost": 7}


def test_refill_caps_at_capacity() -> None:
    config = {"rate": {"capacity": 5, "refill_per_second": 100.0}}
    events = [ev(0, 5, "A"), ev(1000.0, 5, "B"), ev(1000.0, 1, "C")]
    report = build_report(config, events)
    assert report == {"allowed": ["A", "B"], "blocked": ["C"], "total_cost": 10}


def test_no_sleep_required_result_is_deterministic() -> None:
    config = {"rate": {"capacity": 4, "refill_per_second": 1.0}}
    events = [ev(0, 4, "A"), ev(2.0, 2, "B"), ev(2.5, 1, "C")]
    first = build_report(config, events)
    second = build_report(config, events)
    assert first == second
    assert first == {"allowed": ["A", "B"], "blocked": ["C"], "total_cost": 6}


# --- Event lỗi ---------------------------------------------------------------


def test_missing_name_reports_index_in_message() -> None:
    with pytest.raises(ValueError, match="index 0") as excinfo:
        build_report(CONFIG_NO_REFILL, [{"ts": 0.0, "cost": 1}])
    assert "ts" not in str(excinfo.value)  # lỗi do thiếu 'name', không phải 'ts'


def test_missing_cost_reports_name_in_message() -> None:
    with pytest.raises(ValueError, match="thiếu") as excinfo:
        build_report(CONFIG_NO_REFILL, [{"ts": 0.0, "name": "alpha"}])
    assert "alpha" in str(excinfo.value)


def test_missing_ts_raises_value_error_not_key_error() -> None:
    with pytest.raises(ValueError, match="ts") as excinfo:
        build_report(CONFIG_NO_REFILL, [{"cost": 1, "name": "beta"}])
    assert "beta" in str(excinfo.value)


@pytest.mark.parametrize("cost", [0, -3])
def test_non_positive_cost_raises_with_name(cost: int) -> None:
    with pytest.raises(ValueError) as excinfo:
        build_report(CONFIG_NO_REFILL, [ev(0, cost, "gamma")])
    assert "gamma" in str(excinfo.value)


def test_invalid_last_event_raises_before_any_processing() -> None:
    events = [ev(0, 1, "ok"), {"ts": 1.0, "name": "broken"}]
    with pytest.raises(ValueError, match="broken"):
        build_report(CONFIG_NO_REFILL, events)


def test_non_dict_event_raises_with_index() -> None:
    with pytest.raises(ValueError, match="index 1"):
        build_report(CONFIG_NO_REFILL, [ev(0, 1, "ok"), "not-a-dict"])


def test_invalid_capacity_propagates_token_bucket_error() -> None:
    config = {"rate": {"capacity": 0, "refill_per_second": 0.0}}
    with pytest.raises(ValueError, match="capacity must be positive"):
        build_report(config, [ev(0, 1, "A")])


# --- write_report -------------------------------------------------------------


def test_write_report_roundtrip(tmp_path) -> None:
    report = build_report(CONFIG_NO_REFILL, [ev(0, 3, "A"), ev(0, 3, "B")])
    path = tmp_path / "report.json"
    write_report(str(path), report)
    assert json.loads(path.read_text(encoding="utf-8")) == report


def test_write_report_utf8_sorted_keys_trailing_newline(tmp_path) -> None:
    report = {
        "total_cost": 2,
        "blocked": ["chặn"],
        "allowed": ["duyệt"],
    }
    path = tmp_path / "out.json"
    write_report(str(path), report)

    raw = path.read_bytes()
    assert raw.endswith(b"\n")
    assert raw.count(b"\n") == 1
    # UTF-8 với ký tự Việt không bị escape.
    assert "chặn".encode("utf-8") in raw
    text = raw.decode("utf-8")
    # Key sắp xếp: allowed < blocked < total_cost.
    assert (
        text.index('"allowed"') < text.index('"blocked"') < text.index('"total_cost"')
    )
