# ========================================
# A：操作介面（interface.py）
# ========================================

# 一、負責功能
# 1. 使用 PyQt5 製作主視窗。
# 2. 製作停車場總覽，顯示 20 個車位（A01～A20）。
# 3. 空車位顯示綠色，使用中顯示紅色。
# 4. 製作車輛進出頁面。
# 5. 提供車牌輸入、車位選擇、進場及離場按鈕。
# 6. 製作停車紀錄查詢頁面。
# 7. 製作統計分析頁面，預留圖表顯示區域。
# 8. 顯示目前停車數量、剩餘車位及使用率。

# ========================================
# 二、統一函式名稱、參數及回傳格式
# ========================================

# create_main_window()
#
# 功能：建立完整的 PyQt5 操作介面。
# 傳入參數：無。
# 回傳：QMainWindow 主視窗物件。

# ========================================
# 三、統一介面元件名稱
# ========================================

# plate_input：QLineEdit，輸入車牌。
# space_combo：QComboBox，選擇停車位。
# entry_button：QPushButton，車輛進場。
# exit_button：QPushButton，車輛離場。
#
# search_input：QLineEdit，查詢車牌。
# search_button：QPushButton，查詢紀錄。
# records_table：QTableWidget，顯示停車紀錄。
#
# parking_table：QTableWidget，顯示停車位狀態。
# occupied_label：QLabel，顯示目前停車數量。
# available_label：QLabel，顯示剩餘車位數。
# usage_label：QLabel，顯示使用率。
#
# statistics_button：QPushButton，更新統計。
# chart_layout：QVBoxLayout，放置統計圖表。
#
# 以上元件必須能透過主視窗物件取得。
# 例如：window.entry_button
# 方便 D 連接各項功能。

# ========================================
# 四、統一介面規格
# ========================================

# 1. 主視窗大小：1100 × 700。
# 2. 所有介面文字使用繁體中文。
# 3. 頁面切換使用 QStackedWidget。
# 4. 停車紀錄使用 QTableWidget。
# 5. 成功及失敗提示使用 QMessageBox。
# 6. 統計圖表由 C 製作，A 預留顯示區域。
# 7. 停車位固定 20 個，編號 A01～A20。
# 8. 車位狀態由 D 取得資料後更新介面。

