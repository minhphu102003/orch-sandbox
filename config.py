"""Đọc cấu hình JSON với override từ biến môi trường (spec 007-config-loader).

Quy tắc override: biến môi trường có tiền tố ``APP__`` được coi là một ghi đè.
Phần còn lại của tên biến là đường dẫn lồng nhau, ngăn bởi ``__``, ví dụ
``APP__RATE__CAPACITY=10`` gộp thành ``{"rate": {"capacity": 10}}``.
"""

from __future__ import annotations

import json
import os
import re
from collections.abc import Mapping
from typing import Any

ENV_PREFIX = "APP__"
PATH_SEP = "__"
REQUIRED_KEY = "rate"

_INTEGER_RE = re.compile(r"[+-]?[0-9]+")


class ConfigError(ValueError):
    """Cấu hình không đọc được hoặc không hợp lệ."""


def _type_name(value: Any) -> str:
    """Tên kiểu thân thiện dùng trong thông báo lỗi."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return type(value).__name__


def _read_json(path: str) -> Any:
    """Đọc và parse file JSON, dịch lỗi hệ thống/lỗi cú pháp sang ConfigError."""
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except FileNotFoundError as exc:
        raise ConfigError(f"không tìm thấy file cấu hình: {path}") from exc
    except OSError as exc:
        raise ConfigError(f"không đọc được file cấu hình {path}: {exc}") from exc
    except ValueError as exc:
        raise ConfigError(f"file cấu hình {path} không phải JSON hợp lệ: {exc}") from exc


def _parse_value(raw: str) -> Any:
    """Parse giá trị override: true/false -> bool, số nguyên -> int, còn lại -> str."""
    text = raw.strip()
    lowered = text.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if _INTEGER_RE.fullmatch(text):
        return int(text)
    return raw


def _split_path(name: str) -> list[str]:
    """Tách phần sau tiền tố ``APP__`` thành các đoạn path (chuẩn hoá chữ thường)."""
    return [segment.lower() for segment in name.split(PATH_SEP) if segment]


def _resolve_key(table: dict[str, Any], key: str) -> str:
    """Trả về key đang tồn tại khớp không phân biệt hoa/thường, nếu không thì dùng key mới."""
    if key in table:
        return key
    for existing in table:
        if existing.lower() == key:
            return existing
    return key


def _overrides(env: Mapping[str, str] | None) -> list[tuple[list[str], Any]]:
    """Thu thập danh sách ghi đè từ env (hoặc os.environ khi env là None).

    Không mutate mapping truyền vào và không đụng tới ``os.environ`` khi đã
    có env. Thứ tự path được sắp xếp để việc gộp là tất định.
    """
    source: Mapping[str, str] = os.environ if env is None else env
    collected: list[tuple[list[str], Any]] = []
    for name in sorted(source):
        if not name.startswith(ENV_PREFIX):
            continue
        segments = _split_path(name[len(ENV_PREFIX) :])
        if not segments:
            continue
        collected.append((segments, _parse_value(source[name])))
    return collected


def _apply_override(config: dict[str, Any], segments: list[str], value: Any) -> None:
    """Gộp một ghi đè vào config; key hoặc nhánh mới được tạo khi cần."""
    table = config
    for segment in segments[:-1]:
        key = _resolve_key(table, segment)
        child = table.get(key)
        if not isinstance(child, dict):
            child = {}
            table[key] = child
        table = child
    table[_resolve_key(table, segments[-1])] = value


def _validate(config: Any, path: str, *, require_rate_object: bool) -> dict[str, Any]:
    """Kiểm tra root là object và key bắt buộc ``rate``; sau khi gộp thì ``rate`` phải là object."""
    if not isinstance(config, dict):
        raise ConfigError(
            f"root của file cấu hình {path} phải là JSON object, nhận được {_type_name(config)}"
        )
    if REQUIRED_KEY not in config:
        raise ConfigError(f"file cấu hình {path} thiếu key bắt buộc '{REQUIRED_KEY}'")
    if require_rate_object and not isinstance(config[REQUIRED_KEY], dict):
        raise ConfigError(
            f"file cấu hình {path} có key bắt buộc '{REQUIRED_KEY}' không phải "
            f"JSON object (nhận được {_type_name(config[REQUIRED_KEY])})"
        )
    return config


def load_config(path: str, env: Mapping[str, str] | None = None) -> dict[str, Any]:
    """Đọc cấu hình JSON từ ``path`` rồi áp các ghi đè có tiền tố ``APP__``.

    Args:
        path: đường dẫn file JSON.
        env: mapping biến môi trường; ``None`` nghĩa là dùng ``os.environ``.

    Returns:
        dict cấu hình đã merge.

    Raises:
        ConfigError: file không tồn tại, JSON hỏng, root không phải object,
            thiếu ``rate``, hoặc ``rate`` không còn là object sau khi merge.
    """
    config = _validate(_read_json(path), path, require_rate_object=False)
    for segments, value in _overrides(env):
        _apply_override(config, segments, value)
    return _validate(config, path, require_rate_object=True)
