"""Tiện ích chuỗi thuần: slugify và summarize (chỉ dùng stdlib)."""

import re
import unicodedata

# 'đ'/'Đ' không phân tách được theo NFD nên phải map thủ công.
_D_VIETNAMESE = str.maketrans({"đ": "d", "Đ": "D"})


def _strip_accents(text: str) -> str:
    """Bỏ dấu tiếng Việt: phân tách NFD rồi xoá các mark không có viền."""
    decomposed = unicodedata.normalize("NFD", text.translate(_D_VIETNAMESE))
    return "".join(
        char for char in decomposed if unicodedata.category(char) != "Mn"
    )


def slugify(text: str) -> str:
    """Chuyển thành slug chữ thường, chỉ giữ ``[a-z0-9-]``.

    >>> slugify("ĐÂY là Ví Dụ!")
    'day-la-vi-du'
    """
    ascii_text = _strip_accents(text).lower()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text)
    return slug.strip("-")


def summarize(text: str, max_words: int) -> str:
    """Trả về tối đa ``max_words`` từ đầu tiên, chuẩn hoá khoảng trắng."""
    if max_words <= 0:
        raise ValueError("max_words must be positive")
    return " ".join(text.split()[:max_words])
