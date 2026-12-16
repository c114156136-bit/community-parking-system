# 智慧社區停車管理與分析系統 — 組員 B

## 執行（Windows / VS Code）
在本資料夾開啟終端機：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe test_parking.py
.\.venv\Scripts\python.exe parking_demo.py
```

- `parking_manager.py`：正式 B 模組；使用 Python 標準函式庫 sqlite3，不依賴 PyQt6。
- `parking_demo.py`：獨立 PyQt6 測試視窗，使用 parking_demo.db（自動建立），不納入小組正式四個 Python 檔案。
- `test_parking.py`：獨立測試工具，使用暫存資料庫；不納入正式四個 Python 檔案。
- `test_results.txt`：本次實際執行的核心測試結果，26/26 通過。
- `requirements.txt`：此測試視窗所需套件；正式專案的套件清單由 D 統一管理。

PyQt6 測試視窗已通過 Python 語法檢查，但製作環境沒有 PyQt6，未實際啟動視窗。請在自己的電腦執行確認。

## 給 A、C、D 的介面契約
```python
from parking_manager import ParkingManager
manager = ParkingManager()  # 自動建立同目錄 parking.db
manager.get_all_spaces()  # list[dict]
manager.get_available_spaces('resident', False)  # list[dict]
manager.recommend_space('resident')  # 車位編號或 None
manager.vehicle_entry('ABC-1234', 'resident', None, False)  # dict
manager.vehicle_exit('ABC-1234')  # dict
manager.get_active_vehicles()  # list[dict]
manager.get_parking_records()  # list[dict]
```
`vehicle_entry` 參數依序為 plate, vehicle_type, space_id=None, accessible_eligible=False；None 表示自動分配。身分為 resident / visitor，無障礙車位需有資格並手動選擇。
進出回傳 `success`, `message`, `data`。成功 data 為停車紀錄字典；離場另回傳 duration_seconds。失敗 data 為 None。車位字典包含 space_id, space_type, status, plate_number, vehicle_type, entry_time。紀錄包含 record_id, plate_number, vehicle_type, accessible_eligible, space_id, entry_time, exit_time。時間格式 YYYY-MM-DD HH:MM:SS；未離場為 None；車位狀態 available / occupied。

## 講義對照
Week 2 Python物件導向：類別、封裝、繼承、多型（第 20、38、52 頁）。
Week 3 Python設計模式：策略模式（第 54–56 頁）；SpaceAllocationStrategy 共用介面、AutoAllocationStrategy 與 ManualAllocationStrategy 具體策略，ParkingManager 作為 Context 呼叫策略。SQLite 是本專題額外技術，非講義原範例。
Week 6 PyQt基礎：PyQt6（第 5、12 頁）、佈局管理。
Week 7 PyQt基礎 II：視窗控制、文字方塊、按鈕、對話框。
Week 8 PyQt進階：Signal/Slot（第 3–5、7–8、12 頁）、下拉選單（第 29–30 頁）。

## 交付
只將新版 parking_manager.py 交給 D 納入正式四個 Python 檔案；測試檔案及測試結果可另作測試佐證。不要上傳含有真實車牌的資料庫；使用模擬資料。正式 PyQt6 GUI 由 A、D 整合。保留 AI Prompt、Git Commit 及本機測試截圖。
