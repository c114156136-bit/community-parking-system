# community-parking-system
使用 Python、PyQt5、SQLite 與 Matplotlib 開發的社區停車管理系統，提供停車位管理、車輛進出、停車紀錄查詢及統計分析功能。

# 社區停車管理系統

## 一、專題介紹
使用 Python、PyQt5、SQLite 與 Matplotlib 製作社區停車管理系統。

主要功能：
1. 停車位管理
2. 車輛進出管理
3. 停車紀錄查詢
4. 統計分析

## 二、開發環境
- Python：3.11
- PyQt5：5.15.11
- Matplotlib：3.9.2
- 資料庫：SQLite
- 開發工具：VS Code
- 版本管理：GitHub

套件統一依照 requirements.txt 安裝。

## 三、四人分工
- A：interface.py（操作介面）
- B：parking_manager.py、database.py（停車管理及資料庫）
- C：analysis.py（紀錄查詢及統計）
- D：main.py、config.py（主程式及整合）

各組員的詳細工作內容及函式規格，請查看負責檔案最上方的註解。

## 四、共同開發規則
1. 停車位固定 20 個，編號 A01～A20。
2. 每個車位同時間只能停一輛車。
3. 同一車牌尚未離場時，不可重複進場。
4. 車輛離場後，車位恢復空位。
5. 所有歷史停車紀錄必須保留。
6. 車牌英文統一大寫，並去除前後空白。
7. 時間使用台灣時間，格式為 YYYY-MM-DD HH:MM:SS。
8. 資料庫統一使用 data/parking.db。
9. 資料表統一使用 parking_records。
10. 不自行修改已統一的函式名稱、參數及回傳格式。
11. 不自行修改其他組員負責的檔案。
12. 所有介面文字使用繁體中文。

## 五、統一資料庫欄位
資料表：parking_records

- id：INTEGER PRIMARY KEY AUTOINCREMENT
- plate_number：TEXT NOT NULL
- parking_space：TEXT NOT NULL
- entry_time：TEXT NOT NULL
- exit_time：TEXT，預設 NULL

exit_time 為 NULL，代表車輛尚未離場。

## 六、統計規則
1. 目前停車數量：尚未離場的車輛數。
2. 剩餘車位：20 - 目前停車數量。
3. 使用率：目前停車數量 / 20 × 100%。
4. 每日進場數量：當日進場紀錄數。
5. 每日離場數量：當日離場紀錄數。
6. 統計圖表使用 Matplotlib 長條圖。

## 七、GitHub 合作規則
1. 每位組員使用自己的 GitHub 帳號。
2. 所有人共同使用此 Repository。
3. 各自使用自己的分支開發。
4. 不直接修改 main 分支。
5. 完成功能後 Commit 並 Push。
6. 使用 Pull Request 提交修改，由 D 整合。
7. 不上傳 parking.db 及個人虛擬環境。
8. 修改共用規格前，先通知 D。

## 八、共同測試標準
- [ ] 系統可以正常啟動。
- [ ] 可以顯示 20 個停車位。
- [ ] 車輛可以正常進場。
- [ ] 車輛可以正常離場。
- [ ] 同一車牌不能重複進場。
- [ ] 已使用的車位不能重複分配。
- [ ] 停車場已滿時不能進場。
- [ ] 可以查詢車牌及歷史紀錄。
- [ ] 目前停車數量計算正確。
- [ ] 剩餘車位及使用率計算正確。
- [ ] 每日進出場統計正確。
- [ ] 統計圖表可以正常顯示。
- [ ] 車輛進出後畫面會更新。
- [ ] 關閉並重新啟動系統後，資料仍然存在。

## 九、程式交付規定
1. 完成自己負責的功能。
2. 確認函式名稱、參數及回傳格式符合規格。
3. 自行測試功能可以正常執行。
4. 將修改 Commit 並 Push 到 GitHub。
5. 提出 Pull Request，交由 D 整合。
6. 說明尚未完成或存在問題的功能。

## 十、執行方式
1. 安裝 Python 3.11。
2. 安裝 requirements.txt 中的套件。
3. 執行 main.py 啟動系統。
