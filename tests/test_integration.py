"""Tests tất định cho integration.format_report / run_scenario (spec 008-integration)."""

import pytest

from integration import format_report, run_scenario

CONFIG_NO_REFILL = {"rate": {"capacity": 5, "refill_per_second": 0.0}}


def ev(ts: float, cost: int, name: str) -> dict:
    return {"ts": ts, "cost": cost, "name": name}


# --- format_report ------------------------------------------------------------


def test_format_report_is_exactly_three_newline_terminated_lines() -> None:
    report = {"allowed": ["A", "C"], "blocked": ["B"], "total_cost": 5}
    text = format_report(report)
    assert text == "allowed=2\nblocked=1\ntotal_cost=5\n"
    assert text.count("\n") == 3
    assert not text.startswith("\n")


def test_format_report_empty_report() -> None:
    text = format_report({"allowed": [], "blocked": [], "total_cost": 0})
    assert text == "allowed=0\nblocked=0\ntotal_cost=0\n"


# --- run_scenario: các kịch bản chấp nhận --------------------------------------


def test_run_scenario_no_events() -> None:
    assert run_scenario(CONFIG_NO_REFILL, []) == (
        "allowed=0\nblocked=0\ntotal_cost=0\nslug=\n"
    )


def test_run_scenario_all_allowed() -> None:
    events = [ev(0, 2, "alpha"), ev(0, 3, "beta")]
    assert run_scenario(CONFIG_NO_REFILL, events) == (
        "allowed=2\nblocked=0\ntotal_cost=5\nslug=alpha\n"
    )


def test_run_scenario_with_blocked_uses_first_allowed_for_slug() -> None:
    # B bị chặn (hết token), allowed = [A, C] → slug từ A.
    events = [ev(0, 3, "A"), ev(0, 3, "B"), ev(0, 2, "C")]
    assert run_scenario(CONFIG_NO_REFILL, events) == (
        "allowed=2\nblocked=1\ntotal_cost=5\nslug=a\n"
    )


def test_run_scenario_all_blocked_has_empty_slug() -> None:
    events = [ev(0, 6, "Zeta")]
    assert run_scenario(CONFIG_NO_REFILL, events) == (
        "allowed=0\nblocked=1\ntotal_cost=0\nslug=\n"
    )


def test_run_scenario_stable_order_follows_ts_and_is_deterministic() -> None:
    # ts tăng dần: "Alpha" chạy trước, "Beta" bị chặn → slug từ Alpha dù thứ tự
    # input ngược lại; chạy nhiều lần phải cho cùng kết quả.
    config = {"rate": {"capacity": 2, "refill_per_second": 0.0}}
    events = [ev(5.0, 2, "Beta"), ev(0.0, 1, "Alpha")]
    first = run_scenario(config, events)
    second = run_scenario(config, events)
    assert first == second
    assert first == "allowed=1\nblocked=1\ntotal_cost=1\nslug=alpha\n"


def test_run_scenario_slugifies_vietnamese_name() -> None:
    events = [ev(0, 1, "Tạo Đơn Hàng")]
    assert run_scenario(CONFIG_NO_REFILL, events).endswith("slug=tao-don-hang\n")


# --- Lỗi truyền lên từ build_report --------------------------------------------


def test_run_scenario_missing_rate_raises_key_error() -> None:
    with pytest.raises(KeyError):
        run_scenario({}, [ev(0, 1, "A")])


def test_run_scenario_invalid_event_raises_value_error() -> None:
    with pytest.raises(ValueError, match="alpha"):
        run_scenario(CONFIG_NO_REFILL, [{"ts": 0.0, "cost": 0, "name": "alpha"}])


# --- Không in ra stdout ----------------------------------------------------------


def test_run_scenario_prints_nothing(capsys) -> None:
    run_scenario(CONFIG_NO_REFILL, [ev(0, 1, "A")])
    format_report({"allowed": ["A"], "blocked": [], "total_cost": 1})
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""
