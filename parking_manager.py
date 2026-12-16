"""智慧社區停車管理系統：組員 B 的 SQLite 與停車管理模組。"""
import re
from abc import ABC, abstractmethod
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path


# Week 3 策略模式：共用介面與兩種具體分配策略。
class SpaceAllocationStrategy(ABC):
    @abstractmethod
    def select_space(self, spaces, vehicle_type):
        """回傳車位編號，無可選車位時回傳 None。"""
        pass


class AutoAllocationStrategy(SpaceAllocationStrategy):
    def select_space(self, spaces, vehicle_type):
        # 自動分配不占用無障礙專用車位。
        available = sorted(
            (s for s in spaces if s['status'] == 'available'
             and s['space_type'] == vehicle_type),
            key=lambda s: s['space_id']
        )
        return available[0]['space_id'] if available else None


class ManualAllocationStrategy(SpaceAllocationStrategy):
    def __init__(self, space_id):
        self.space_id = space_id

    def select_space(self, spaces, vehicle_type):
        # 回傳管理員指定的車位，由 ParkingManager 統一檢查資格和占用狀態。
        return self.space_id


class ParkingManager:
    def __init__(self, db_path=None):
        self.db_path = Path(db_path) if db_path is not None else Path(__file__).resolve().with_name('parking.db')
        self.initialize_database()

    @contextmanager
    def _connection(self):
        conn = sqlite3.connect(self.db_path, timeout=5)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute('PRAGMA foreign_keys = ON')
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize_database(self):
        """首次執行建立資料表；再次執行不會清除舊紀錄。"""
        with self._connection() as conn:
            conn.executescript('''
                CREATE TABLE IF NOT EXISTS parking_spaces (
                    space_id TEXT PRIMARY KEY,
                    space_type TEXT NOT NULL CHECK (space_type IN ('resident', 'visitor', 'accessible'))
                );
                CREATE TABLE IF NOT EXISTS parking_records (
                    record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    plate_number TEXT NOT NULL,
                    vehicle_type TEXT NOT NULL CHECK (vehicle_type IN ('resident', 'visitor')),
                    accessible_eligible INTEGER NOT NULL DEFAULT 0 CHECK (accessible_eligible IN (0, 1)),
                    space_id TEXT NOT NULL REFERENCES parking_spaces(space_id),
                    entry_time TEXT NOT NULL,
                    exit_time TEXT,
                    CHECK (exit_time IS NULL OR exit_time >= entry_time)
                );
                CREATE UNIQUE INDEX IF NOT EXISTS unique_active_plate
                    ON parking_records(REPLACE(plate_number, '-', '')) WHERE exit_time IS NULL;
                CREATE UNIQUE INDEX IF NOT EXISTS unique_active_space
                    ON parking_records(space_id) WHERE exit_time IS NULL;
            ''')
            spaces = [(f'{prefix}{n:02d}', kind)
                      for prefix, kind, count in [('A', 'resident', 12), ('B', 'visitor', 6), ('C', 'accessible', 2)]
                      for n in range(1, count + 1)]
            conn.executemany('INSERT OR IGNORE INTO parking_spaces (space_id, space_type) VALUES (?, ?)', spaces)

    @staticmethod
    def validate_plate(plate):
        """回傳標準化車牌；不合簡化格式時回傳 None。"""
        if not isinstance(plate, str):
            return None
        plate = plate.strip().upper()
        if not re.fullmatch(r'[A-Z0-9]+(?:-[A-Z0-9]+)?', plate):
            return None
        if not 4 <= len(plate.replace('-', '')) <= 8:
            return None
        if not any(c.isdigit() for c in plate) or not any(c.isalpha() for c in plate):
            return None
        return plate

    @staticmethod
    def _result(success, message, data=None):
        return {'success': success, 'message': message, 'data': data}

    @staticmethod
    def _records(rows):
        results = [dict(row) for row in rows]
        for record in results:
            record['accessible_eligible'] = bool(record['accessible_eligible'])
        return results

    @staticmethod
    def _all_spaces(conn):
        rows = conn.execute('''
            SELECT s.space_id, s.space_type,
                   CASE WHEN r.record_id IS NULL THEN 'available' ELSE 'occupied' END AS status,
                   r.plate_number, r.vehicle_type, r.entry_time
            FROM parking_spaces s
            LEFT JOIN parking_records r ON r.space_id = s.space_id AND r.exit_time IS NULL
            ORDER BY s.space_id
        ''').fetchall()
        return [dict(row) for row in rows]

    def get_all_spaces(self):
        with self._connection() as conn:
            return self._all_spaces(conn)

    @staticmethod
    def _eligible(space, vehicle_type, accessible_eligible):
        return (space['space_type'] == vehicle_type or
                (space['space_type'] == 'accessible' and accessible_eligible))

    def get_available_spaces(self, vehicle_type=None, accessible_eligible=False):
        """回傳空位字典列表；指定身分時只列出符合資格者。"""
        if vehicle_type is not None and vehicle_type not in ('resident', 'visitor'):
            return []
        return [s for s in self.get_all_spaces()
                if s['status'] == 'available' and
                (vehicle_type is None or self._eligible(s, vehicle_type, accessible_eligible))]

    @staticmethod
    def _recommend(spaces, vehicle_type):
        return AutoAllocationStrategy().select_space(spaces, vehicle_type)

    def recommend_space(self, vehicle_type):
        if vehicle_type not in ('resident', 'visitor'):
            return None
        return self._recommend(self.get_all_spaces(), vehicle_type)

    def vehicle_entry(self, plate, vehicle_type, space_id=None, accessible_eligible=False):
        """登記進場；space_id=None 代表自動分配。"""
        plate = self.validate_plate(plate)
        if plate is None:
            return self._result(False, '請輸入符合格式的車牌號碼')
        if vehicle_type not in ('resident', 'visitor'):
            return self._result(False, '車輛身分必須為住戶或訪客')
        if not isinstance(accessible_eligible, bool):
            return self._result(False, '無障礙車位資格必須為布林值')
        if space_id is not None:
            if not isinstance(space_id, str) or not space_id.strip():
                return self._result(False, '請選擇有效的車位')
            space_id = space_id.strip().upper()
        try:
            with self._connection() as conn:
                # 將檢查及寫入放在同一交易，防止同時操作造成重複占用。
                conn.execute('BEGIN IMMEDIATE')
                if conn.execute('SELECT 1 FROM parking_records WHERE REPLACE(plate_number, ?, ?) = ? AND exit_time IS NULL', ('-', '', plate.replace('-', ''))).fetchone():
                    return self._result(False, '該車輛已經進場')
                spaces = self._all_spaces(conn)
                # Context 根據本次操作選擇策略，共用後續驗證與儲存流程。
                strategy = (AutoAllocationStrategy() if space_id is None
                            else ManualAllocationStrategy(space_id))
                space_id = strategy.select_space(spaces, vehicle_type)
                if space_id is None:
                    return self._result(False, '該身分無可自動分配的空車位')
                space = next((s for s in spaces if s['space_id'] == space_id), None)
                if space is None:
                    return self._result(False, '車位不存在')
                if not self._eligible(space, vehicle_type, accessible_eligible):
                    return self._result(False, '不符合該車位使用資格')
                if space['status'] != 'available':
                    return self._result(False, '該車位已被使用')
                entry_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                cursor = conn.execute('''INSERT INTO parking_records
                    (plate_number, vehicle_type, accessible_eligible, space_id, entry_time)
                    VALUES (?, ?, ?, ?, ?)''',
                    (plate, vehicle_type, int(accessible_eligible), space_id, entry_time))
                data = {'record_id': cursor.lastrowid, 'plate_number': plate,
                        'vehicle_type': vehicle_type, 'accessible_eligible': accessible_eligible,
                        'space_id': space_id, 'entry_time': entry_time, 'exit_time': None}
            return self._result(True, '車輛進場成功', data)
        except sqlite3.IntegrityError:
            return self._result(False, '資料不符限制，可能為車牌或車位重複使用')
        except sqlite3.Error:
            return self._result(False, '資料庫操作失敗，請稍後重試')

    def vehicle_exit(self, plate):
        """更新原紀錄的離場時間，而非刪除紀錄。"""
        plate = self.validate_plate(plate)
        if plate is None:
            return self._result(False, '請輸入符合格式的車牌號碼')
        try:
            with self._connection() as conn:
                conn.execute('BEGIN IMMEDIATE')
                row = conn.execute('SELECT * FROM parking_records WHERE REPLACE(plate_number, ?, ?) = ? AND exit_time IS NULL', ('-', '', plate.replace('-', ''))).fetchone()
                if row is None:
                    return self._result(False, '查無此車輛的進場紀錄')
                data = self._records([row])[0]
                now = datetime.now()
                exit_time = now.strftime('%Y-%m-%d %H:%M:%S')
                duration_seconds = int((datetime.fromisoformat(exit_time) - datetime.fromisoformat(data['entry_time'])).total_seconds())
                if duration_seconds < 0:
                    return self._result(False, '目前時間早於進場時間，請檢查系統時間')
                conn.execute('UPDATE parking_records SET exit_time=? WHERE record_id=?', (exit_time, data['record_id']))
                data.update(exit_time=exit_time, duration_seconds=duration_seconds)
            return self._result(True, '車輛離場成功', data)
        except sqlite3.Error:
            return self._result(False, '資料庫操作失敗，請稍後重試')

    def get_active_vehicles(self):
        with self._connection() as conn:
            return self._records(conn.execute('SELECT * FROM parking_records WHERE exit_time IS NULL ORDER BY entry_time DESC, record_id DESC').fetchall())

    def get_parking_records(self):
        with self._connection() as conn:
            return self._records(conn.execute('SELECT * FROM parking_records ORDER BY entry_time DESC, record_id DESC').fetchall())
