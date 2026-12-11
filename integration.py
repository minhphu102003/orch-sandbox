"""Kịch bản tích hợp cuối (spec 008-integration).

Nối ``report`` và ``strings`` thành một hàm thuần: chạy event qua
``report.build_report``, dựng ba dòng đếm/tổng chi phí rồi nối thêm dòng
``slug=`` từ tên event allowed đầu tiên. Không in ra stdout, không đọc file,
không gọi mạng; lỗi từ ``build_report`` (ví dụ ``config`` thiếu ``rate``)
được truyền thẳng lên caller.
"""

from __future__ import annotations

from report import build_report
from strings import slugify


def format_report(report: dict) -> str:
    """Render báo cáo thành đúng ba dòng, mỗi dòng kết thúc bằng ``\\n``.

    Gồm ``allowed=<n>``, ``blocked=<n>`` (số event) và ``total_cost=<n>``.
    """
    return (
        f"allowed={len(report['allowed'])}\n"
        f"blocked={len(report['blocked'])}\n"
        f"total_cost={report['total_cost']}\n"
    )


def run_scenario(config: dict, events: list[dict]) -> str:
    """Chạy ``events`` theo ``config`` và trả về báo cáo dạng text tất định.

    Trả về ``format_report`` cộng thêm một dòng ``slug=<slug>`` với slug là
    ``strings.slugify`` của tên event allowed đầu tiên (theo thứ tự xử lý);
    không có event allowed thì ``slug=``.
    """
    report = build_report(config, events)
    allowed = report["allowed"]
    slug = slugify(allowed[0]) if allowed else ""
    return f"{format_report(report)}slug={slug}\n"
