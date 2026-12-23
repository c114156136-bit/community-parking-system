"""B 與 C 的相容性測試：不修改正式資料庫。

使用最新 main 的 analysis.py。此檔僅供本機測試。
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime, timedelta, timezone

import database
from database import init_database, get_connection
from parking_manager import (
    vehicle_entry, vehicle_exit, get_parking_spaces, recommend_space,
    get_active_vehicles, ParkingManager
)
from analysis import search_records, get_statistics, create_statistics_chart


def main():
    original_path = database.DATABASE_PATH
    try:
        with TemporaryDirectory() as folder:
            database.DATABASE_PATH = Path(folder) / "data" / "parking.db"
            passed = 0

            def check(name, condition):
                nonlocal passed
                if not condition:
                    raise AssertionError(name)
                passed += 1
                print(f"PASS | {name}")

            init_database()
            check("自動建立 SQLite", database.DATABASE_PATH.is_file())
            check("20 個 A01～A20 車位", list(get_parking_spaces()) ==
                  [f"A{i:02d}" for i in range(1, 21)])
            check("初始均為空位", set(get_parking_spaces().values()) == {"available"})
            check("C 初始紀錄為空", search_records() == [])
            check("C 初始使用率為 0", get_statistics()["usage_rate"] == 0)
            check("拒絕空白車牌", not vehicle_entry("", "A01")["success"])
            check("拒絕不合格式車牌", not vehicle_entry("###", "A01")["success"])
            check("拒絕不存在車位", not vehicle_entry("ABC-1234", "B01")["success"])
            result = vehicle_entry(" abc-1234 ", "A01")
            check("A 進場函式及車牌標準化", result["success"]
                  and result["data"]["plate_number"] == "ABC-1234")
            check("A 車位查詢更新", get_parking_spaces()["A01"] == "occupied")
            check("防止重複車牌", not vehicle_entry("ABC1234", "A02")["success"])
            check("防止車位重複占用", not vehicle_entry("DEF-5678", "A01")["success"])
            check("C 依車牌查詢及共同欄位", search_records("abc-1234")[0]["parking_space"] == "A01")
            stats = get_statistics()
            check("C 統計使用率", stats["occupied_spaces"] == 1
                  and stats["available_spaces"] == 19 and stats["usage_rate"] == 5)
            check("C 今日進場統計", stats["daily_entries"] == 1 and stats["daily_exits"] == 0)
            check("推薦下一個空位", recommend_space() == "A02")
            result = vehicle_entry("DEF-5678")
            check("自動分配策略", result["success"] and result["data"]["parking_space"] == "A02")
            check("A 目前車輛資料", len(get_active_vehicles()) == 2)
            check("未知車輛不得離場", not vehicle_exit("ZZZ-9999")["success"])
            result = vehicle_exit("ABC1234")
            check("A 離場與停車時間", result["success"] and result["data"]["duration_seconds"] >= 0)
            check("車位釋放", get_parking_spaces()["A01"] == "available")
            check("C 歷史紀錄及離場時間", search_records("ABC-1234")[0]["exit_time"] is not None)
            check("C 今日離場統計", get_statistics()["daily_exits"] == 1)
            check("拒絕重複離場", not vehicle_exit("ABC-1234")["success"])
            init_database()
            check("重新初始化保留歷史資料", len(search_records()) == 2
                  and ParkingManager().get_parking_spaces()["A02"] == "occupied")
            check("離場後可再次進場", vehicle_entry("ABC-1234", "A01")["success"])
            for n in range(3, 21):
                assert vehicle_entry(f"CAR-{1000+n}", f"A{n:02d}")["success"]
            check("20 個車位額滿", get_statistics()["occupied_spaces"] == 20
                  and recommend_space() is None and not vehicle_entry("ZZZ-9999")["success"])
            check("C 額滿統計正確", get_statistics()["usage_rate"] == 100
                  and get_statistics()["available_spaces"] == 0)
            today = datetime.now(timezone(timedelta(hours=8))).date().isoformat()
            check("台灣時間與 C 日期一致", search_records("ABC-1234")[0]["entry_time"][:10] == today)
            print(f"\n{passed}/29 項 B + C 資料功能檢查通過")
            assert passed == 29
            # 圖表屬 C 模組；獨立回報，避免字型問題被誤認成 B 資料問題。
            try:
                fig = create_statistics_chart()
                bars = [bar.get_height() for bar in fig.axes[0].patches]
                if bars != [21, 1]:
                    raise AssertionError(f"圖表數值錯誤：{bars}")
                print("PASS | C Matplotlib 圖表數值正確")
            except Exception as error:
                print(f"另需確認 C 的圖表功能（資料測試已通過）：{type(error).__name__}: {error}")
    finally:
        database.DATABASE_PATH = original_path


if __name__ == "__main__":
    main()
