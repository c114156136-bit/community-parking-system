# -*- coding: utf-8 -*-
"""
社區停車管理系統｜組員 A：操作介面
單檔版本：只需要此 interface.py 即可啟動介面。

安裝：
    pip install PyQt6

執行：
    python interface.py

整合說明：
- create_main_window() 會回傳 QMainWindow。
- 所有指定元件皆可由 window.<元件名稱> 取得。
- 目前以示範資料呈現介面；正式整合時由 B/D 將資料邏輯接入。
- 統計分析頁僅預留 chart_layout 與 statistics_button，交由 C 製作。
"""

import sys
from datetime import datetime

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFrame, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QGridLayout, QStackedWidget, QLineEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QSizePolicy, QAbstractItemView
)


# ============================================================
# 組員 B / C 功能串接預留區
# ------------------------------------------------------------
# B 請在 parking_manager.py 提供：
#   vehicle_entry(plate: str, space: str) -> dict
#   vehicle_exit(plate: str) -> dict
#   get_parking_spaces() -> dict，例如 {"A01": "occupied", "A02": "empty"}
#
# C 請在 analysis.py 提供：
#   search_records(plate: str | None) -> list[dict]
#   get_statistics() -> dict，欄位：
#       occupied_spaces, available_spaces, usage_rate
#   create_statistics_chart() -> matplotlib.figure.Figure
#
# 函式尚未完成時，介面仍可啟動；對應功能會顯示提示。
# ============================================================

try:
    from parking_manager import (
        vehicle_entry, vehicle_exit, get_parking_spaces
    )
except (ImportError, AttributeError):
    vehicle_entry = vehicle_exit = get_parking_spaces = None

try:
    from analysis import (
        search_records, get_statistics, create_statistics_chart
    )
except (ImportError, AttributeError):
    search_records = get_statistics = create_statistics_chart = None

# ============================================================
# 共用設定
# ============================================================

APP_TITLE = "社區停車管理系統"
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 700

PARKING_SPACES = [f"A{i:02d}" for i in range(1, 21)]

# 首頁初始示範狀態
DEMO_OCCUPIED = {
    "A01": "ABC-1234",
    "A05": "XYZ-5678",
    "A06": "TWD-9999",
    "A08": "AAA-1111",
    "A12": "BBB-2222",
    "A15": "CCC-3333",
    "A16": "DDD-4444",
    "A19": "EEE-5555",
}

COLORS = {
    "sidebar": "#687f98",
    "sidebar_hover": "#8298b0",
    "header": "#687f98",
    "background": "#f4f7fb",
    "text": "#34465a",
    "muted": "#7c8da0",
    "border": "#cbd8e6",
    "occupied": "#d96b6b",       # 使用中：紅色
    "occupied_light": "#f8dddd",
    "empty": "#75a77c",          # 空位：綠色
    "empty_light": "#e0f0e2",
    "purple": "#8791c9",
}


class ParkingMainWindow(QMainWindow):
    """組員 A 的 PyQt6 操作介面。"""

    def __init__(self):
        super().__init__()

        self.setWindowTitle(APP_TITLE)
        self.setFixedSize(WINDOW_WIDTH, WINDOW_HEIGHT)

        # 示範資料；後續可由組員 B/D 改接資料庫與管理模組
        self.occupied = dict(DEMO_OCCUPIED)
        self.records = self._make_demo_records()
        self.records_per_page = 10
        self.current_records_page = 1
        self.filtered_records = list(self.records)

        self._build_ui()
        self.refresh_all()
        self.switch_page(0)

    # --------------------------------------------------------
    # 示範紀錄資料
    # --------------------------------------------------------

    def _make_demo_records(self):
        today = datetime.now().strftime("%Y-%m-%d")
        sample = [
            ("ABC-1234", "A01", "08:30:00", "10:15:00"),
            ("XYZ-5678", "A05", "09:10:00", ""),
            ("TWD-9999", "A06", "10:05:00", ""),
            ("AAA-1111", "A08", "10:30:00", ""),
            ("BBB-2222", "A12", "11:20:00", ""),
            ("CCC-3333", "A15", "07:45:00", "09:20:00"),
            ("DDD-4444", "A16", "08:05:00", "12:10:00"),
            ("EEE-5555", "A19", "08:40:00", ""),
            ("FGH-2468", "A02", "06:55:00", "08:30:00"),
            ("JKL-1357", "A03", "07:15:00", "09:45:00"),
            ("MNO-8642", "A04", "07:40:00", "11:05:00"),
            ("PQR-9753", "A07", "08:00:00", "10:50:00"),
            ("STU-1122", "A09", "08:25:00", "12:30:00"),
            ("VWX-3344", "A10", "09:00:00", "11:40:00"),
            ("YZA-5566", "A11", "09:35:00", "13:15:00"),
            ("BCD-7788", "A13", "10:10:00", "14:00:00"),
            ("EFG-9900", "A14", "10:45:00", "15:20:00"),
            ("HIJ-1234", "A17", "11:05:00", "16:10:00"),
            ("KLM-5678", "A18", "11:35:00", "17:00:00"),
            ("NOP-9012", "A20", "12:00:00", "18:25:00"),
            ("QRS-3456", "A01", "12:30:00", "14:05:00"),
            ("TUV-7890", "A05", "13:00:00", "15:35:00"),
            ("WXY-2468", "A06", "13:25:00", "16:45:00"),
            ("ZAB-1357", "A08", "14:10:00", ""),
            ("CDE-8642", "A12", "15:00:00", ""),
            ("FGH-9753", "A15", "15:35:00", ""),
            ("IJK-1122", "A16", "16:05:00", ""),
            ("LMN-3344", "A19", "16:40:00", ""),
            ("OPQ-5566", "A02", "17:10:00", "18:00:00"),
            ("RST-7788", "A03", "17:30:00", ""),
        ]
        return [
            {
                "id": f"{i:04d}",
                "plate": plate,
                "space": space,
                "entry": f"{today} {entry}",
                "exit": f"{today} {exit_time}" if exit_time else "",
            }
            for i, (plate, space, entry, exit_time)
            in enumerate(sample, start=1)
        ]

    # --------------------------------------------------------
    # 主視窗與導覽列
    # --------------------------------------------------------

    def _build_ui(self):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)

        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        header = QFrame()
        header.setObjectName("topHeader")
        header.setFixedHeight(66)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 0, 22, 0)

        title = QLabel("🅿  社區停車管理系統")
        title.setObjectName("appTitle")
        header_layout.addWidget(title)
        header_layout.addStretch()

        self.clock_label = QLabel(datetime.now().strftime("%Y-%m-%d  %H:%M"))
        self.clock_label.setObjectName("clockLabel")
        header_layout.addWidget(self.clock_label)
        main_layout.addWidget(header)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(185)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(14, 22, 14, 18)
        side_layout.setSpacing(12)

        self.nav_buttons = []
        nav_items = [
            ("⌂", "首頁"),
            ("▦", "車輛進出"),
            ("▤", "停車紀錄"),
            ("▥", "統計分析"),
        ]

        for index, (icon, name) in enumerate(nav_items):
            button = QPushButton(f"{icon}   {name}")
            button.setObjectName("navButton")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(
                lambda checked=False, i=index: self.switch_page(i)
            )
            side_layout.addWidget(button)
            self.nav_buttons.append(button)

        side_layout.addStretch()
        side_note = QLabel("社區停車管理\nParking Management")
        side_note.setObjectName("sideNote")
        side_note.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side_layout.addWidget(side_note)

        self.pages = QStackedWidget()
        self.pages.addWidget(self._build_home_page())
        self.pages.addWidget(self._build_vehicle_page())
        self.pages.addWidget(self._build_records_page())
        self.pages.addWidget(self._build_analysis_page())

        body.addWidget(sidebar)
        body.addWidget(self.pages, 1)
        main_layout.addLayout(body)

        self.setStyleSheet(self._stylesheet())

    def _stylesheet(self):
        c = COLORS
        return f"""
        QWidget#root {{
            background: {c['background']};
            color: {c['text']};
            font-family: "Microsoft JhengHei";
        }}
        QFrame#topHeader {{ background: {c['header']}; }}
        QLabel#appTitle {{
            color: white; font-size: 22px; font-weight: bold;
        }}
        QLabel#clockLabel {{ color: white; font-size: 13px; }}
        QFrame#sidebar {{ background: {c['sidebar']}; }}
        QPushButton#navButton {{
            color: white; background: transparent; border: none;
            border-radius: 9px; text-align: left; padding: 14px 12px;
            font-size: 15px; font-weight: bold;
        }}
        QPushButton#navButton:hover {{
            background: {c['sidebar_hover']};
        }}
        QPushButton#navButton[selected="true"] {{
            background: #dceafa; color: #344e70;
        }}
        QLabel#sideNote {{
            color: #e5edf5; font-size: 11px; padding: 12px;
        }}
        QLabel#pageTitle {{
            font-size: 22px; font-weight: bold; color: #344e70;
        }}
        QLabel#sectionTitle {{
            font-size: 16px; font-weight: bold; color: #344e70;
        }}
        QLabel#muted {{ color: {c['muted']}; }}
        QFrame#panel, QGroupBox {{
            background: white; border: 1px solid {c['border']};
            border-radius: 10px;
        }}
        QLabel#statValue {{
            font-size: 25px; font-weight: bold; color: #344e70;
        }}
        QLabel#statCaption {{ color: #667b91; font-size: 13px; }}
        QPushButton#actionButton {{
            background: #779fce; color: white; border: none;
            border-radius: 8px; padding: 10px 18px;
            font-size: 14px; font-weight: bold;
        }}
        QPushButton#actionButton:hover {{ background: #648bb9; }}
        QPushButton#exitButton {{
            background: #8290c5; color: white; border: none;
            border-radius: 8px; padding: 10px 18px;
            font-size: 14px; font-weight: bold;
        }}
        QPushButton#exitButton:hover {{ background: #707eaf; }}
        QPushButton#pageButton {{
            background: #edf2f8; color: #344e70;
            border: 1px solid #cbd8e6; border-radius: 6px;
            padding: 7px 13px;
        }}
        QPushButton#pageButton:disabled {{
            color: #aab4bf; background: #f5f6f8;
        }}
        QLineEdit, QComboBox {{
            background: white; border: 1px solid #bac9da;
            border-radius: 6px; padding: 8px; min-height: 20px;
            font-size: 13px;
        }}
        QTableWidget {{
            background: white; border: 1px solid {c['border']};
            border-radius: 7px; gridline-color: #d9e2ec;
            selection-background-color: #dceafa;
            selection-color: #34465a;
        }}
        QHeaderView::section {{
            background: #dceafa; color: #344e70; padding: 8px;
            border: none; border-right: 1px solid #c6d5e5;
            font-weight: bold;
        }}
        """

    # --------------------------------------------------------
    # 共用版面元件
    # --------------------------------------------------------

    def _page_container(self, title_text):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(13)

        title = QLabel(title_text)
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        return page, layout

    def _panel(self, title_text=None):
        panel = QFrame()
        panel.setObjectName("panel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(15, 13, 15, 13)
        layout.setSpacing(10)

        if title_text:
            title = QLabel(title_text)
            title.setObjectName("sectionTitle")
            layout.addWidget(title)
        return panel, layout

    def _stat_card(self, caption, value, accent):
        card = QFrame()
        card.setObjectName("panel")
        card.setStyleSheet(
            f"QFrame#panel {{ background: {accent}; "
            "border: 1px solid #d0ddeb; border-radius: 10px; }"
        )
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(15, 10, 15, 10)

        caption_label = QLabel(caption)
        caption_label.setObjectName("statCaption")
        value_label = QLabel(value)
        value_label.setObjectName("statValue")

        card_layout.addWidget(caption_label)
        card_layout.addWidget(value_label)
        return card, value_label

    # --------------------------------------------------------
    # 首頁：20 個車位總覽
    # --------------------------------------------------------

    def _build_home_page(self):
        page, layout = self._page_container("首頁｜停車場總覽")

        stats_row = QHBoxLayout()
        card, self.occupied_label = self._stat_card(
            "目前停車數量", "8 輛", "#e4effb"
        )
        stats_row.addWidget(card)

        card, self.available_label = self._stat_card(
            "剩餘車位", "12 格", "#e5f1e5"
        )
        stats_row.addWidget(card)

        card, self.usage_label = self._stat_card(
            "使用率", "40%", "#ecebfa"
        )
        stats_row.addWidget(card)
        layout.addLayout(stats_row)

        parking_panel, parking_layout = self._panel("停車位狀態")

        legend_row = QHBoxLayout()
        legend_row.addStretch()

        occupied_legend = QLabel("● 使用中")
        occupied_legend.setStyleSheet(
            f"color: {COLORS['occupied']}; font-size: 13px; font-weight: bold;"
        )
        empty_legend = QLabel("● 空位")
        empty_legend.setStyleSheet(
            f"color: {COLORS['empty']}; font-size: 13px; font-weight: bold;"
        )

        legend_row.addWidget(occupied_legend)
        legend_row.addSpacing(14)
        legend_row.addWidget(empty_legend)
        parking_layout.addLayout(legend_row)

        # 規格指定 parking_table 必須是 QTableWidget
        self.parking_table = QTableWidget(4, 5)
        self.parking_table.setObjectName("parking_table")
        self.parking_table.horizontalHeader().setVisible(False)
        self.parking_table.verticalHeader().setVisible(False)
        self.parking_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.parking_table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.parking_table.setShowGrid(False)
        self.parking_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.parking_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.parking_table.verticalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.parking_table.setMinimumHeight(330)
        self.parking_table.setMaximumHeight(390)
        self.parking_table.cellClicked.connect(self._on_parking_cell_clicked)

        for index, space in enumerate(PARKING_SPACES):
            row, col = divmod(index, 5)
            item = QTableWidgetItem(space)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.parking_table.setItem(row, col, item)

        parking_layout.addWidget(self.parking_table)
        layout.addWidget(parking_panel, 1)

        tip = QLabel("提示：紅色代表使用中，綠色代表空位。點選車位可查看狀態。")
        tip.setObjectName("muted")
        layout.addWidget(tip)
        return page

    def _on_parking_cell_clicked(self, row, column):
        index = row * 5 + column
        if 0 <= index < len(PARKING_SPACES):
            self.show_spot_info(PARKING_SPACES[index])

    def show_spot_info(self, space):
        if space in self.occupied:
            QMessageBox.information(
                self, space,
                f"{space} 目前使用中\n車牌：{self.occupied[space]}"
            )
        else:
            QMessageBox.information(self, space, f"{space} 目前為空位。")

    # --------------------------------------------------------
    # 車輛進出頁面
    # --------------------------------------------------------

    def _build_vehicle_page(self):
        page, layout = self._page_container("車輛進出管理")
        panel, panel_layout = self._panel("車輛資料")

        form = QGridLayout()
        form.setHorizontalSpacing(18)
        form.setVerticalSpacing(17)

        form.addWidget(QLabel("車牌號碼："), 0, 0)
        self.plate_input = QLineEdit()
        self.plate_input.setObjectName("plate_input")
        self.plate_input.setPlaceholderText("請輸入車牌號碼，例如 ABC-1234")
        form.addWidget(self.plate_input, 0, 1)

        form.addWidget(QLabel("停車位："), 1, 0)
        self.space_combo = QComboBox()
        self.space_combo.setObjectName("space_combo")
        self.space_combo.addItem("請選擇停車位")
        self.space_combo.addItems(PARKING_SPACES)
        form.addWidget(self.space_combo, 1, 1)
        panel_layout.addLayout(form)

        button_row = QHBoxLayout()
        self.entry_button = QPushButton("車輛進場")
        self.entry_button.setObjectName("entry_button")
        self.entry_button.setObjectName("actionButton")
        self.entry_button.clicked.connect(self.demo_entry)

        self.exit_button = QPushButton("車輛離場")
        self.exit_button.setObjectName("exitButton")
        self.exit_button.clicked.connect(self.demo_exit)

        button_row.addWidget(self.entry_button)
        button_row.addWidget(self.exit_button)
        panel_layout.addLayout(button_row)

        help_text = QLabel(
            "操作說明：\n"
            "1. 進場時輸入車牌並選擇空車位。\n"
            "2. 離場時輸入車牌，系統會尋找該車目前使用的車位。\n"
            "3. 車牌會自動轉成大寫並移除前後空白。"
        )
        help_text.setStyleSheet("color: #687d92;")
        panel_layout.addWidget(help_text)

        layout.addWidget(panel)
        layout.addStretch()
        return page

    def demo_entry(self):
        """呼叫 B 的車輛進場函式；B 尚未完成時保留提示。"""
        plate = self.plate_input.text().strip().upper()
        space = self.space_combo.currentText()

        if not plate:
            QMessageBox.warning(self, "資料不足", "請先輸入車牌號碼。")
            return
        if not space or space == "請選擇停車位":
            QMessageBox.warning(self, "資料不足", "請選擇停車位。")
            return
        if vehicle_entry is None:
            QMessageBox.information(
                self, "等待組員 B",
                "已預留 vehicle_entry(plate, space)。\n"
                "請組員 B 在 parking_manager.py 完成此函式後即可串接。"
            )
            return
        try:
            result = vehicle_entry(plate, space)
            if isinstance(result, dict) and result.get("success"):
                self.plate_input.clear()
                self.refresh_all()
                QMessageBox.information(self, "完成", result.get("message", "進場成功"))
            else:
                message = result.get("message", "進場失敗") if isinstance(result, dict) else str(result)
                QMessageBox.warning(self, "無法進場", message)
        except Exception as exc:
            QMessageBox.critical(self, "進場錯誤", str(exc))

    def demo_exit(self):
        """呼叫 B 的車輛離場函式；B 尚未完成時保留提示。"""
        plate = self.plate_input.text().strip().upper()
        if not plate:
            QMessageBox.warning(self, "資料不足", "請輸入要離場的車牌號碼。")
            return
        if vehicle_exit is None:
            QMessageBox.information(
                self, "等待組員 B",
                "已預留 vehicle_exit(plate)。\n"
                "請組員 B 在 parking_manager.py 完成此函式後即可串接。"
            )
            return
        try:
            result = vehicle_exit(plate)
            if isinstance(result, dict) and result.get("success"):
                self.plate_input.clear()
                self.refresh_all()
                QMessageBox.information(self, "完成", result.get("message", "離場成功"))
            else:
                message = result.get("message", "離場失敗") if isinstance(result, dict) else str(result)
                QMessageBox.warning(self, "無法離場", message)
        except Exception as exc:
            QMessageBox.critical(self, "離場錯誤", str(exc))

    def _build_records_page(self):
        page, layout = self._page_container("停車紀錄查詢")

        search_row = QHBoxLayout()
        search_row.addWidget(QLabel("車牌查詢："))

        self.search_input = QLineEdit()
        self.search_input.setObjectName("search_input")
        self.search_input.setPlaceholderText("輸入車牌；留空可查看全部紀錄")
        search_row.addWidget(self.search_input, 1)

        self.search_button = QPushButton("查詢")
        self.search_button.setObjectName("actionButton")
        self.search_button.clicked.connect(self.search_records)
        search_row.addWidget(self.search_button)

        reset_button = QPushButton("顯示全部")
        reset_button.setObjectName("pageButton")
        reset_button.clicked.connect(
            lambda: (self.search_input.clear(), self.search_records())
        )
        search_row.addWidget(reset_button)
        layout.addLayout(search_row)

        panel, panel_layout = self._panel("歷史停車資料")

        self.records_table = QTableWidget(0, 5)
        self.records_table.setObjectName("records_table")
        self.records_table.setHorizontalHeaderLabels(
            ["紀錄編號", "車牌號碼", "停車位", "進場時間", "離場時間"]
        )
        self._format_table(self.records_table)
        panel_layout.addWidget(self.records_table)

        pagination = QHBoxLayout()
        pagination.addStretch()

        self.prev_page_button = QPushButton("上一頁")
        self.prev_page_button.setObjectName("pageButton")
        self.prev_page_button.clicked.connect(self.previous_records_page)

        self.page_info_label = QLabel("第 1 / 3 頁")
        self.page_info_label.setObjectName("muted")

        self.next_page_button = QPushButton("下一頁")
        self.next_page_button.setObjectName("pageButton")
        self.next_page_button.clicked.connect(self.next_records_page)

        pagination.addWidget(self.prev_page_button)
        pagination.addWidget(self.page_info_label)
        pagination.addWidget(self.next_page_button)
        panel_layout.addLayout(pagination)

        layout.addWidget(panel, 1)
        return page

    def search_records(self):
        """呼叫 C 的查詢函式；資料欄位統一轉成介面使用格式。"""
        keyword = self.search_input.text().strip().upper() or None
        if search_records is None:
            # 尚未串接 C 時保留原本的示範紀錄，方便 A 展示分頁介面。
            self.filtered_records = [
                r for r in self.records
                if keyword is None or keyword in r["plate"].upper()
            ]
        else:
            try:
                rows = search_records(keyword)
                self.filtered_records = []
                for row in rows:
                    self.filtered_records.append({
                        "id": str(row.get("id", row.get("record_id", ""))),
                        "plate": row.get("plate", row.get("plate_number", "")),
                        "space": row.get("space", row.get("parking_space", "")),
                        "entry": row.get("entry", row.get("entry_time", "")),
                        "exit": row.get("exit", row.get("exit_time") or ""),
                    })
            except Exception as exc:
                QMessageBox.critical(self, "查詢錯誤", str(exc))
                self.filtered_records = []
        self.current_records_page = 1
        self._show_records_page()

    def _show_records_page(self):
        total = len(self.filtered_records)
        total_pages = max(
            1, (total + self.records_per_page - 1) // self.records_per_page
        )
        self.current_records_page = max(
            1, min(self.current_records_page, total_pages)
        )

        start = (self.current_records_page - 1) * self.records_per_page
        page_records = self.filtered_records[
            start:start + self.records_per_page
        ]

        self.records_table.setRowCount(len(page_records))
        for row, record in enumerate(page_records):
            values = [
                record["id"],
                record["plate"],
                record["space"],
                record["entry"],
                record["exit"] or "尚未離場",
            ]
            for col, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.records_table.setItem(row, col, item)

        self.page_info_label.setText(
            f"第 {self.current_records_page} / {total_pages} 頁　共 {total} 筆"
        )
        self.prev_page_button.setEnabled(self.current_records_page > 1)
        self.next_page_button.setEnabled(
            self.current_records_page < total_pages
        )

    def previous_records_page(self):
        if self.current_records_page > 1:
            self.current_records_page -= 1
            self._show_records_page()

    def next_records_page(self):
        total_pages = max(
            1,
            (len(self.filtered_records) + self.records_per_page - 1)
            // self.records_per_page,
        )
        if self.current_records_page < total_pages:
            self.current_records_page += 1
            self._show_records_page()

    def _format_table(self, table):
        table.setAlternatingRowColors(True)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setMinimumHeight(330)

    # --------------------------------------------------------
    # 統計分析頁：只預留位置，交由組員 C 完成
    # --------------------------------------------------------

    def _build_analysis_page(self):
        page, layout = self._page_container("統計分析")

        placeholder, placeholder_layout = self._panel("統計圖表顯示區")
        placeholder_label = QLabel("統計分析功能由組員 C 製作")
        placeholder_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        placeholder_label.setStyleSheet(
            "color: #9aa8b7; font-size: 15px; padding: 35px;"
        )
        placeholder_layout.addWidget(placeholder_label)

        # 統計圖表由 C 建立後，放入此 layout
        self.chart_layout = QVBoxLayout()
        placeholder_layout.addLayout(self.chart_layout)

        # 保留統一介面元件名稱；目前不連接任何統計邏輯
        self.statistics_button = QPushButton("更新統計")
        self.statistics_button.setObjectName("pageButton")
        self.statistics_button.setEnabled(True)
        self.statistics_button.clicked.connect(self.refresh_all)

        layout.addWidget(placeholder, 1)
        return page

    # --------------------------------------------------------
    # 介面更新與頁面切換
    # --------------------------------------------------------

    def _usage_rate(self):
        return round(len(self.occupied) / len(PARKING_SPACES) * 100)

    def refresh_all(self):
        """刷新首頁車位；資料來源由 B 提供，統計由 C 提供。"""
        if get_parking_spaces is not None:
            try:
                states = get_parking_spaces()
                if isinstance(states, dict):
                    self.occupied = {
                        space: state for space, state in states.items()
                        if str(state).lower() in ("occupied", "使用中", "true", "1")
                    }
            except Exception as exc:
                QMessageBox.warning(self, "車位更新失敗", str(exc))

        occupied_count = len(self.occupied)
        available_count = len(PARKING_SPACES) - occupied_count
        usage_rate = occupied_count / len(PARKING_SPACES) * 100

        if get_statistics is not None:
            try:
                stats = get_statistics()
                occupied_count = int(stats.get("occupied_spaces", occupied_count))
                available_count = int(stats.get("available_spaces", available_count))
                usage_rate = float(stats.get("usage_rate", usage_rate))
            except Exception as exc:
                QMessageBox.warning(self, "統計資料讀取失敗", str(exc))

        self.occupied_label.setText(f"{occupied_count} 輛")
        self.available_label.setText(f"{available_count} 格")
        self.usage_label.setText(f"{usage_rate:.1f}%")

        for index, space in enumerate(PARKING_SPACES):
            row, col = divmod(index, 5)
            item = self.parking_table.item(row, col)
            is_occupied = space in self.occupied
            if is_occupied:
                item.setText(f"{space}\\n使用中")
                item.setBackground(QColor(COLORS["occupied_light"]))
                item.setForeground(QColor("#963f3f"))
            else:
                item.setText(f"{space}\\n空位")
                item.setBackground(QColor(COLORS["empty_light"]))
                item.setForeground(QColor("#477a50"))
            item.setData(Qt.ItemDataRole.UserRole, space)

        # 若 C 已提供圖表函式，才將圖表放進預留區。
        if create_statistics_chart is not None and hasattr(self, "chart_layout"):
            while self.chart_layout.count():
                child = self.chart_layout.takeAt(0)
                if child.widget():
                    child.widget().deleteLater()
            try:
                from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
                figure = create_statistics_chart()
                self.chart_layout.addWidget(FigureCanvasQTAgg(figure))
            except Exception as exc:
                QMessageBox.warning(self, "圖表載入失敗", str(exc))

    def switch_page(self, index):
        self.pages.setCurrentIndex(index)
        for i, button in enumerate(self.nav_buttons):
            button.setProperty("selected", i == index)
            button.style().unpolish(button)
            button.style().polish(button)

        if index == 2:
            self.search_records()

    def mousePressEvent(self, event):
        """點選首頁車位格時顯示該格狀態。"""
        super().mousePressEvent(event)


# QColor 獨立別名，讓 refresh_all 的狀態色設定清楚易讀
from PyQt6.QtGui import QColor as QtGuiColor


def create_main_window():
    """
    建立完整操作介面。

    傳入：無
    回傳：QMainWindow 主視窗物件
    """
    return ParkingMainWindow()


def main():
    app = QApplication.instance()
    owns_app = app is None
    if owns_app:
        app = QApplication(sys.argv)
    app.setApplicationName(APP_TITLE)

    window = create_main_window()
    window.show()

    if owns_app:
        sys.exit(app.exec())
    return window


if __name__ == "__main__":
    main()
