"""Test cho config.load_config (spec 007-config-loader)."""

import json
import sys
from pathlib import Path
from types import MappingProxyType

import pytest

# Repo không có pyproject/pytest.ini nên root không tự nằm trên sys.path khi
# pytest được gọi dạng console script (uv run pytest). Bootstrap ngay trong
# test để module phẳng ở root import được mà không cần sửa file ngoài vùng.
_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import ConfigError, load_config  # noqa: E402

VALID_CONFIG = {
    "rate": {"capacity": 5, "refill": 1.5},
    "name": "sandbox",
}


def write_json(tmp_path, data, name: str = "config.json") -> str:
    """Ghi file JSON tạm, trả về đường dẫn dạng str."""
    path = tmp_path / name
    if isinstance(data, str):
        path.write_text(data, encoding="utf-8")
    else:
        path.write_text(json.dumps(data), encoding="utf-8")
    return str(path)


def test_load_valid_json_without_override(tmp_path) -> None:
    path = write_json(tmp_path, VALID_CONFIG)

    assert load_config(path, env={}) == VALID_CONFIG


def test_config_error_is_value_error() -> None:
    assert issubclass(ConfigError, ValueError)


def test_missing_file_message_contains_path(tmp_path) -> None:
    path = str(tmp_path / "absent.json")

    with pytest.raises(ConfigError) as excinfo:
        load_config(path, env={})

    assert path in str(excinfo.value)


def test_broken_json_message_contains_path(tmp_path) -> None:
    path = write_json(tmp_path, '{"rate": {"capacity": 1},')

    with pytest.raises(ConfigError) as excinfo:
        load_config(path, env={})

    assert path in str(excinfo.value)


@pytest.mark.parametrize("root", ['["not", "an", "object"]', '"plain string"', "42", "null"])
def test_root_must_be_object(tmp_path, root) -> None:
    path = write_json(tmp_path, root)

    with pytest.raises(ConfigError) as excinfo:
        load_config(path, env={})

    assert path in str(excinfo.value)


def test_missing_required_rate_key(tmp_path) -> None:
    path = write_json(tmp_path, {"name": "sandbox"})

    with pytest.raises(ConfigError) as excinfo:
        load_config(path, env={})

    assert "rate" in str(excinfo.value)
    assert path in str(excinfo.value)


def test_nested_override_merges_into_existing_branch(tmp_path) -> None:
    path = write_json(tmp_path, VALID_CONFIG)

    config = load_config(path, env={"APP__RATE__CAPACITY": "10"})

    assert config["rate"]["capacity"] == 10
    assert config["rate"]["refill"] == 1.5
    assert config["name"] == "sandbox"


def test_deep_override_creates_new_keys(tmp_path) -> None:
    path = write_json(tmp_path, VALID_CONFIG)

    config = load_config(path, env={"APP__RATE__LIMITS__PER_MINUTE": "3"})

    assert config["rate"]["limits"] == {"per_minute": 3}


def test_override_can_create_key_outside_existing_branch(tmp_path) -> None:
    path = write_json(tmp_path, VALID_CONFIG)

    config = load_config(path, env={"APP__EXTRA__FLAG": "true"})

    assert config["extra"] == {"flag": True}
    assert config["rate"] == VALID_CONFIG["rate"]


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("true", True),
        ("false", False),
        ("TRUE", True),
        ("10", 10),
        ("-7", -7),
        ("+3", 3),
        ("1.5", "1.5"),
        ("1e5", "1e5"),
        ("", ""),
        ("hello world", "hello world"),
    ],
)
def test_override_value_parsing(tmp_path, raw, expected) -> None:
    path = write_json(tmp_path, VALID_CONFIG)

    config = load_config(path, env={"APP__RATE__CAPACITY": raw})

    assert config["rate"]["capacity"] == expected
    assert type(config["rate"]["capacity"]) is type(expected)


def test_overrides_applied_in_sorted_order(tmp_path) -> None:
    path = write_json(tmp_path, VALID_CONFIG)
    env = {"APP__RATE__CAPACITY": "1", "APP__RATE__LIMITS__PER_MINUTE": "2"}

    config = load_config(path, env=env)

    assert config["rate"] == {"capacity": 1, "refill": 1.5, "limits": {"per_minute": 2}}


def test_override_replaces_non_dict_intermediate(tmp_path) -> None:
    path = write_json(tmp_path, VALID_CONFIG)

    config = load_config(path, env={"APP__RATE__CAPACITY__SUB": "1"})

    assert config["rate"]["capacity"] == {"sub": 1}


def test_variables_without_prefix_are_ignored(tmp_path) -> None:
    path = write_json(tmp_path, VALID_CONFIG)
    env = {"RATE__CAPACITY": "99", "APP_RATE_CAPACITY": "99", "APP_": "99", "OTHER": "1"}

    assert load_config(path, env=env) == VALID_CONFIG


def test_rate_overridden_to_non_dict_is_error(tmp_path) -> None:
    path = write_json(tmp_path, VALID_CONFIG)

    with pytest.raises(ConfigError) as excinfo:
        load_config(path, env={"APP__RATE": "10"})

    assert "rate" in str(excinfo.value)
    assert path in str(excinfo.value)


@pytest.mark.parametrize("raw", ["true", "text", "1.5"])
def test_rate_overridden_to_scalar_is_error(tmp_path, raw) -> None:
    path = write_json(tmp_path, VALID_CONFIG)

    with pytest.raises(ConfigError, match="rate"):
        load_config(path, env={"APP__RATE": raw})


def test_rate_scalar_in_file_is_error(tmp_path) -> None:
    path = write_json(tmp_path, {"rate": 5})

    with pytest.raises(ConfigError, match="rate"):
        load_config(path, env={})


def test_nested_override_rescues_scalar_rate(tmp_path) -> None:
    path = write_json(tmp_path, {"rate": 5})

    config = load_config(path, env={"APP__RATE__CAPACITY": "5"})

    assert config["rate"] == {"capacity": 5}


def test_missing_rate_still_validated_after_merge(tmp_path) -> None:
    path = write_json(tmp_path, {"name": "sandbox"})

    with pytest.raises(ConfigError, match="rate"):
        load_config(path, env={"APP__OTHER__X": "1"})


def test_empty_env_does_not_read_os_environ(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("APP__RATE__CAPACITY", "999")
    path = write_json(tmp_path, VALID_CONFIG)

    assert load_config(path, env={}) == VALID_CONFIG


def test_read_only_mapping_is_accepted(tmp_path) -> None:
    path = write_json(tmp_path, VALID_CONFIG)
    env = MappingProxyType({"APP__RATE__CAPACITY": "10"})

    assert load_config(path, env=env)["rate"]["capacity"] == 10


def test_env_mapping_is_not_mutated(tmp_path) -> None:
    path = write_json(tmp_path, VALID_CONFIG)
    env = {"APP__RATE__CAPACITY": "10", "HOME": "/tmp"}

    load_config(path, env=env)

    assert env == {"APP__RATE__CAPACITY": "10", "HOME": "/tmp"}


def test_none_env_uses_os_environ(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("APP__RATE__CAPACITY", "42")
    monkeypatch.setenv("APP__NAME", "from-env")
    monkeypatch.delenv("APP__RATE__REFILL", raising=False)
    path = write_json(tmp_path, VALID_CONFIG)

    config = load_config(path)

    assert config["rate"]["capacity"] == 42
    assert config["name"] == "from-env"


def test_loaded_dict_is_fresh_object(tmp_path) -> None:
    path = write_json(tmp_path, VALID_CONFIG)

    first = load_config(path, env={"APP__RATE__CAPACITY": "1"})
    second = load_config(path, env={})

    assert first["rate"]["capacity"] == 1
    assert second["rate"]["capacity"] == 5
