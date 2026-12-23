"""組員 B：共同 SQLite 資料庫管理（A01～A20 版本）。

配合 main 的資料庫規格：data/parking.db，parking_records。
本模組只使用 Python 標準函式庫。
"""
import sqlite3
from pathlib import Path

# 與目前 config.py 相同
DATABASE_PATH = Path(__file__).resolve().parent / "data" / "parking.db"
SPACE_IDS = tuple(f"A{i:02d}" for i in range(1, 21))
TOTAL_SPACES = len(SPACE_IDS)


def _initialize(connection):
    """建立資料表及索引，保留既有歷史資料。"""
    with connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS parking_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plate_number TEXT NOT NULL,
                parking_space TEXT NOT NULL,
                entry_time TEXT NOT NULL,
                exit_time TEXT DEFAULT NULL,
                CHECK (exit_time IS NULL OR exit_time >= entry_time)
            )
        """)

        columns = {row[1] for row in connection.execute(
            "PRAGMA table_info(parking_records)"
        )}

        required = {"id", "plate_number", "parking_space",
                    "entry_time", "exit_time"}

        if not required.issubset(columns):
            raise sqlite3.DatabaseError(
                "資料庫欄位不符合共同規格，請先備份並確認資料庫版本；未刪除原始資料。"
            )

        # 防止同一車位被重複使用
        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS uq_current_space
            ON parking_records(parking_space)
            WHERE exit_time IS NULL
        """)

        # 防止同一車輛重複進場
        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS uq_current_plate
            ON parking_records(UPPER(REPLACE(TRIM(plate_number), '-', '')))
            WHERE exit_time IS NULL
        """)


def get_connection():
    """取得已初始化的 SQLite 連線。"""
    path = Path(DATABASE_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(str(path), timeout=5)

    try:
        _initialize(connection)
        return connection
    except Exception:
        connection.close()
        raise


def init_database():
    """初始化共同資料庫，不會刪除既有紀錄。"""
    connection = get_connection()
    connection.close()