# ========================================
# D：系統共用設定（config.py）
# ========================================

from pathlib import Path
from zoneinfo import ZoneInfo

# 專案根目錄
BASE_DIR = Path(__file__).resolve().parent

# 資料庫設定
DATABASE_PATH = BASE_DIR / "data" / "parking.db"

# 停車位設定
TOTAL_SPACES = 20
SPACE_IDS = [f"A{i:02d}" for i in range(1, 21)]

# 主視窗設定
WINDOW_TITLE = "社區停車管理系統"
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 700

# 時間設定
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"
TIMEZONE = ZoneInfo("Asia/Taipei")

# 車位狀態
AVAILABLE = "available"
OCCUPIED = "occupied"
