# ========================================
# C：紀錄查詢及統計分析（analysis.py）
# ========================================

# 一、負責功能
# 1. 查詢所有停車紀錄。
# 2. 依照車牌號碼查詢歷史紀錄。
# 3. 統計目前停車數量。
# 4. 計算剩餘車位數量。
# 5. 計算停車位使用率。
# 6. 統計每日車輛進場及離場數量。
# 7. 使用 Matplotlib 製作統計長條圖。

# ========================================
# 二、統一函式名稱、參數及回傳格式
# ========================================

# 1. search_records(plate_number=None)
#
# 功能：查詢停車紀錄。
#
# 傳入參數：
# plate_number：車牌號碼，str，預設 None。
#
# 查詢規則：
# 不輸入車牌時，查詢所有停車紀錄。
# 輸入車牌時，查詢該車牌的所有歷史紀錄。
# 查無資料時，回傳空清單 []。
# 紀錄依進場時間由新到舊排序。
#
# 回傳格式：list[dict]
#
# 每筆紀錄包含：
# id
# plate_number
# parking_space
# entry_time
# exit_time
#
# 尚未離場的 exit_time 為 None。


# 2. get_statistics(date=None)
#
# 功能：取得停車場統計資料。
#
# 傳入參數：
# date：日期，str，格式 YYYY-MM-DD。
# 預設 None，代表今天。
#
# 回傳格式：dict。
#
# 統一回傳欄位：
# total_spaces：總車位數，int。
# occupied_spaces：目前使用車位數，int。
# available_spaces：剩餘車位數，int。
# usage_rate：使用率百分比，float。
# daily_entries：指定日期進場數，int。
# daily_exits：指定日期離場數，int。
#
# 回傳範例：
# {
#     "total_spaces": 20,
#     "occupied_spaces": 8,
#     "available_spaces": 12,
#     "usage_rate": 40.0,
#     "daily_entries": 10,
#     "daily_exits": 6
# }


# 3. create_statistics_chart(date=None)
#
# 功能：產生每日車輛進出場統計長條圖。
#
# 傳入參數：
# date：日期，str，格式 YYYY-MM-DD。
# 預設 None，代表今天。
#
# 回傳：matplotlib.figure.Figure 物件。
#
# 圖表規格：
# X 軸：進場、離場。
# Y 軸：車輛數量。
# 圖表類型：長條圖。
# 無資料時顯示 0。
# 不自行開啟圖表視窗，由 D 嵌入介面。

# ========================================
# 三、統一統計計算規則
# ========================================

# 1. 總車位固定為 20 個。
# 2. 目前停車數量：
#    exit_time 為 NULL 的紀錄數。
#
# 3. 剩餘車位：
#    20 - 目前停車數量。
#
# 4. 使用率：
#    目前停車數量 / 20 * 100。
#    結果四捨五入至小數點後兩位。
#
# 5. 每日進場數量：
#    entry_time 日期符合指定日期的紀錄數。
#
# 6. 每日離場數量：
#    exit_time 日期符合指定日期的紀錄數。
#
# 7. 目前停車數量及使用率永遠代表現在的狀態。
# 8. 每日進出場數量依照指定日期計算。

# ========================================
# 四、統一資料庫規則
# ========================================

# 資料庫位置：data/parking.db
# 資料表名稱：parking_records
#
# 使用欄位：
# id
# plate_number
# parking_space
# entry_time
# exit_time
#
# 時間格式：YYYY-MM-DD HH:MM:SS。
# 時區：台灣時間。
#
# 使用 database.py 提供的 get_connection()。
# 不另外建立資料庫。
# 不修改或刪除停車紀錄。

# ========================================
# 五、測試標準
# ========================================

# 1. 可以查詢所有停車紀錄。
# 2. 可以依照車牌查詢歷史紀錄。
# 3. 查無資料時不會發生錯誤。
# 4. 目前停車數量計算正確。
# 5. 剩餘車位計算正確。
# 6. 使用率計算正確。
# 7. 每日進場及離場數量正確。
# 8. Matplotlib 圖表可以正常產生。


"""組員 C｜停車紀錄查詢、車位統計與每日進出場圖表。"""

from contextlib import closing
from datetime import date as CalendarDate
from datetime import datetime, timedelta, timezone

from matplotlib.figure import Figure
from pathlib import Path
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
    font_path = (
            Path(__file__).resolve().parent
            / "fonts"
            / "NotoSansTC-VariableFont_wght.ttf"
        )

    if not font_path.is_file():
            raise FileNotFoundError(f"找不到中文字型：{font_path}")

    fontManager.addfont(str(font_path))
    font = FontProperties(fname=str(font_path))


    figure = Figure(figsize=(6, 4), layout="constrained")
    axes = figure.subplots()
    counts = [stats["daily_entries"], stats["daily_exits"]]
    bars = axes.bar([0, 1], counts, color=["#2468aa", "#27816d"], width=0.55)
    axes.set_xticks([0, 1], ["進場", "離場"], fontproperties=font,fontsize=12)
    axes.set_title(f"{day} 車輛進出場統計", fontproperties=font,fontsize=16)
    axes.set_ylabel("車輛數量", fontproperties=font,fontsize=12)
    axes.yaxis.set_major_locator(MaxNLocator(integer=True))
    axes.tick_params(axis="y", labelsize=11)
    axes.set_ylim(0, max(1, max(counts) * 1.25))
    axes.bar_label(bars, padding=3, fontsize=12)
    return figure
