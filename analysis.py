"""組員 C｜停車紀錄查詢、車位統計與每日進出場圖表。"""

from contextlib import closing
from datetime import date as CalendarDate
from datetime import datetime, timedelta, timezone

from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties, fontManager
from matplotlib.ticker import MaxNLocator

from database import get_connection


TOTAL_SPACES = 20
TAIWAN_TIME = timezone(timedelta(hours=8))


def search_records(plate_number=None) -> list[dict]:
    """查詢全部或指定車牌的停車紀錄，依進場時間由新到舊排序。"""
    columns = ("id", "plate_number", "parking_space", "entry_time", "exit_time")
    query = "SELECT id, plate_number, parking_space, entry_time, exit_time FROM parking_records"
    params = ()
    if plate_number is not None:
        plate_number = plate_number.strip().upper()
        if plate_number:
            query += " WHERE plate_number = ?"
            params = (plate_number,)
    query += " ORDER BY entry_time DESC, id DESC"
    with closing(get_connection()) as connection:
        return [dict(zip(columns, row)) for row in connection.execute(query, params)]


def _date_string(value: str | None) -> str:
    if value is None:
        return datetime.now(TAIWAN_TIME).date().isoformat()
    try:
        parsed = CalendarDate.fromisoformat(value)
        if parsed.isoformat() == value:
            return value
    except (TypeError, ValueError):
        pass
    raise ValueError("日期格式須為 YYYY-MM-DD")


def _read_statistics(day: str) -> dict:
    # 資料庫已經使用台灣時間，前十個字元就是進場或離場日期。
    with closing(get_connection()) as connection:
        occupied, entries, exits = connection.execute(
            """
            SELECT COUNT(CASE WHEN exit_time IS NULL THEN 1 END),
                   COUNT(CASE WHEN SUBSTR(entry_time, 1, 10) = :day THEN 1 END),
                   COUNT(CASE WHEN SUBSTR(exit_time, 1, 10) = :day THEN 1 END)
            FROM parking_records
            """,
            {"day": day},
        ).fetchone()
    return {
        "total_spaces": TOTAL_SPACES,
        "occupied_spaces": occupied,
        "available_spaces": TOTAL_SPACES - occupied,
        "usage_rate": round(occupied / TOTAL_SPACES * 100, 2),
        "daily_entries": entries,
        "daily_exits": exits,
    }


def get_statistics(date=None) -> dict:
    """取得目前車位狀態與指定日期的進出場數量。"""
    return _read_statistics(_date_string(date))


def create_statistics_chart(date=None) -> Figure:
    """回傳指定日期的進出場長條圖，由呼叫端嵌入介面。"""
    day = _date_string(date)
    stats = _read_statistics(day)
    installed_fonts = {font.name for font in fontManager.ttflist}
    preferred_fonts = ("Microsoft JhengHei", "Noto Sans CJK TC", "PingFang TC")
    family = next((name for name in preferred_fonts if name in installed_fonts), "sans-serif")
    font = FontProperties(family=family)

    figure = Figure(figsize=(6, 4), layout="constrained")
    axes = figure.subplots()
    counts = [stats["daily_entries"], stats["daily_exits"]]
    bars = axes.bar([0, 1], counts, color=["#2468aa", "#27816d"], width=0.55)
    axes.set_xticks([0, 1], ["進場", "離場"], fontproperties=font)
    axes.set_title(f"{day} 車輛進出場統計", fontproperties=font)
    axes.set_ylabel("車輛數量", fontproperties=font)
    axes.yaxis.set_major_locator(MaxNLocator(integer=True))
    axes.set_ylim(0, max(1, max(counts) * 1.25))
    axes.bar_label(bars, padding=3)
    return figure
