"""組員 B：核心停車管理（與共同 main 分支相容）。"""

import re
import sqlite3
from abc import ABC, abstractmethod
from contextlib import closing
from datetime import datetime, timedelta, timezone

from database import SPACE_IDS, get_connection

TAIWAN_TIME = timezone(timedelta(hours=8))
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"
AVAILABLE = "available"
OCCUPIED = "occupied"


def validate_plate(plate_number):
    """驗證及標準化車牌號碼。"""
    if not isinstance(plate_number, str):
        return None

    plate = plate_number.strip().upper()
    compact = plate.replace("-", "")

    if not re.fullmatch(r"[A-Z0-9]+(?:-[A-Z0-9]+)?", plate):
        return None

    if not 4 <= len(compact) <= 8:
        return None

    if not any(char.isalpha() for char in compact):
        return None

    if not any(char.isdigit() for char in compact):
        return None

    return plate


def _now():
    return datetime.now(TAIWAN_TIME).strftime(TIME_FORMAT)


def _result(success, message, data=None):
    return {
        "success": success,
        "message": message,
        "data": data
    }


def _read_spaces(connection):
    """取得全部車位狀態。"""
    states = dict.fromkeys(SPACE_IDS, AVAILABLE)

    rows = connection.execute(
        "SELECT parking_space FROM parking_records "
        "WHERE exit_time IS NULL"
    )

    for (space,) in rows:
        if space not in states:
            raise sqlite3.DatabaseError(
                "資料庫含有非 A01～A20 的現有車位紀錄"
            )

        states[space] = OCCUPIED

    return states


# 策略模式：共同選位介面
class SpaceAllocationStrategy(ABC):

    @abstractmethod
    def select_space(self, states):
        pass


# 自動分配策略
class AutoAllocationStrategy(SpaceAllocationStrategy):

    def select_space(self, states):
        available = sorted(
            (space for space, state in states.items()
             if state == AVAILABLE),
            key=lambda space: int(space[1:])
        )

        return available[0] if available else None


# 手動分配策略
class ManualAllocationStrategy(SpaceAllocationStrategy):

    def __init__(self, parking_space):
        self.parking_space = parking_space

    def select_space(self, states):
        return self.parking_space


class ParkingManager:
    """管理車輛進出、車位分配及停車紀錄。"""

    def get_parking_spaces(self):
        with closing(get_connection()) as connection:
            return _read_spaces(connection)

    def recommend_space(self):
        return AutoAllocationStrategy().select_space(
            self.get_parking_spaces()
        )

    def vehicle_entry(self, plate_number, parking_space=None):
        """車輛進場管理。"""

        plate = validate_plate(plate_number)

        if plate is None:
            return _result(False, "請輸入有效的車牌號碼")

        if parking_space is not None:

            if not isinstance(parking_space, str):
                return _result(False, "停車位不存在")

            parking_space = parking_space.strip().upper()

            if parking_space not in SPACE_IDS:
                return _result(False, "停車位不存在")

        strategy = (
            AutoAllocationStrategy()
            if parking_space is None
            else ManualAllocationStrategy(parking_space)
        )

        try:
            with closing(get_connection()) as connection:
                with connection:

                    connection.execute("BEGIN IMMEDIATE")

                    active = connection.execute(
                        """SELECT 1 FROM parking_records
                           WHERE UPPER(REPLACE(
                               TRIM(plate_number), '-', ''
                           )) = ?
                           AND exit_time IS NULL""",
                        (plate.replace("-", ""),)
                    ).fetchone()

                    if active:
                        return _result(False, "該車輛已經進場")

                    states = _read_spaces(connection)

                    if all(state == OCCUPIED
                           for state in states.values()):
                        return _result(False, "停車場已滿")

                    space = strategy.select_space(states)

                    if space is None:
                        return _result(False, "停車場已滿")

                    if states[space] != AVAILABLE:
                        return _result(False, "車位已被使用")

                    entry = _now()

                    cursor = connection.execute(
                        """INSERT INTO parking_records
                           (plate_number, parking_space, entry_time)
                           VALUES (?, ?, ?)""",
                        (plate, space, entry)
                    )

                    data = {
                        "id": cursor.lastrowid,
                        "plate_number": plate,
                        "parking_space": space,
                        "entry_time": entry,
                        "exit_time": None
                    }

            return _result(
                True,
                f"進場成功：{plate} 已停放於 {space}",
                data
            )

        except sqlite3.IntegrityError:
            return _result(
                False,
                "資料不符限制，可能有重複車牌或車位"
            )

        except (sqlite3.Error, OSError) as error:
            return _result(
                False,
                f"資料庫操作失敗：{error}"
            )

    def vehicle_exit(self, plate_number):
        """車輛離場管理。"""

        plate = validate_plate(plate_number)

        if plate is None:
            return _result(False, "請輸入有效的車牌號碼")

        try:
            with closing(get_connection()) as connection:
                with connection:

                    connection.execute("BEGIN IMMEDIATE")

                    row = connection.execute(
                        """SELECT id, plate_number,
                                  parking_space, entry_time
                           FROM parking_records
                           WHERE UPPER(REPLACE(
                               TRIM(plate_number), '-', ''
                           )) = ?
                           AND exit_time IS NULL""",
                        (plate.replace("-", ""),)
                    ).fetchone()

                    if row is None:
                        return _result(False, "找不到場內車輛")

                    record_id, stored_plate, space, entry = row

                    exit_time = _now()

                    duration = int(
                        (
                            datetime.strptime(exit_time, TIME_FORMAT)
                            - datetime.strptime(entry, TIME_FORMAT)
                        ).total_seconds()
                    )

                    if duration < 0:
                        return _result(
                            False,
                            "目前時間早於進場時間，請檢查系統時間"
                        )

                    connection.execute(
                        """UPDATE parking_records
                           SET exit_time = ?
                           WHERE id = ?""",
                        (exit_time, record_id)
                    )

                    data = {
                        "id": record_id,
                        "plate_number": stored_plate,
                        "parking_space": space,
                        "entry_time": entry,
                        "exit_time": exit_time,
                        "duration_seconds": duration
                    }

            return _result(
                True,
                f"離場成功：{space} 已釋放",
                data
            )

        except (sqlite3.Error, OSError, ValueError) as error:
            return _result(
                False,
                f"資料庫操作失敗：{error}"
            )

    def get_parking_records(self):
        """取得全部停車紀錄。"""

        columns = (
            "id",
            "plate_number",
            "parking_space",
            "entry_time",
            "exit_time"
        )

        with closing(get_connection()) as connection:
            return [
                dict(zip(columns, row))
                for row in connection.execute(
                    """SELECT id, plate_number, parking_space,
                              entry_time, exit_time
                       FROM parking_records
                       ORDER BY entry_time DESC, id DESC"""
                )
            ]

    def get_active_vehicles(self):
        """取得目前仍在停車場內的車輛。"""

        return [
            row for row in self.get_parking_records()
            if row["exit_time"] is None
        ]


# 提供其他組員直接呼叫的共同函式

_manager = ParkingManager()


def vehicle_entry(plate_number, parking_space=None):
    return _manager.vehicle_entry(plate_number, parking_space)


def vehicle_exit(plate_number):
    return _manager.vehicle_exit(plate_number)


def get_parking_spaces():
    return _manager.get_parking_spaces()


def recommend_space():
    return _manager.recommend_space()


def get_active_vehicles():
    return _manager.get_active_vehicles()