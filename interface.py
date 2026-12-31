# -*- coding: utf-8 -*-
"""
社區停車管理系統｜組員 A：操作介面
正式整合版本：透過 main.py 啟動完整系統，亦可直接執行 interface.py。

安裝：
    pip install -r requirements.txt

執行：
    python main.py

整合說明：
- create_main_window() 會回傳 QMainWindow。
- 所有指定元件皆可由 window.<元件名稱> 取得。
- 車位及進出場資料直接讀取組員 B 的 SQLite 資料。
- 停車紀錄與統計圖表直接讀取組員 C 的分析模組。
- 不建立或使用示範資料。
"""

import sys
from datetime import datetime
from config import (
    TIMEZONE, TIME_FORMAT, WINDOW_TITLE, WINDOW_WIDTH, WINDOW_HEIGHT,
    SPACE_IDS, TOTAL_SPACES, AVAILABLE, OCCUPIED,
)

from PyQt6.QtCore import Qt, QTimer, QDate
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFrame, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QGridLayout, QStackedWidget, QLineEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QSizePolicy, QAbstractItemView, QListView, QDateEdit
)


# ============================================================
# 正式串接組員 B / C：不使用示範資料或備援假資料
# ============================================================
from database import init_database
from parking_manager import (
    vehicle_entry, vehicle_exit, get_parking_spaces, get_active_vehicles
)
from analysis import search_records, get_statistics, create_statistics_chart

# ============================================================
# 共用設定
# ============================================================

APP_TITLE = WINDOW_TITLE
PARKING_SPACES = SPACE_IDS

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
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.setMinimumSize(900, 620)

        self.occupied = {}
        self.records_per_page = 10
        self.current_records_page = 1
        self.filtered_records = []

        self._build_ui()

        # 與 B 的停車紀錄採相同台灣時區與秒級格式。
        # 每次讀取實際時間，不自行累加秒數，避免累積誤差。
        self.clock_timer = QTimer(self)
        self.clock_timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.clock_timer.timeout.connect(self.update_clock)
        self.update_clock()
        self.clock_timer.start(200)

        self.search_records()
        self.switch_page(0)

    def update_clock(self):
        self.clock_label.setText(datetime.now(TIMEZONE).strftime(TIME_FORMAT))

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

        self.clock_label = QLabel()
        self.clock_label.setToolTip("台灣時間（UTC+8）")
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
            font-size: 20px; font-weight: bold; color: #344e70;
        }}
        QLabel#muted {{ color: {c['muted']}; }}
        QLabel {{
            color: #34465a;
        }}

        QFrame#panel, QGroupBox {{
            background: white; border: 1px solid {c['border']};
            border-radius: 10px;
        }}
        QLabel#statValue {{
            font-size: 25px; font-weight: bold; color: #344e70;
        }}
        QLabel#statCaption {{ color: #667b91; font-size: 13px; }}
        QPushButton#actionButton, QPushButton#entry_button {{
            background: #779fce; color: white; border: none;
            border-radius: 8px; padding: 10px 18px;
            font-size: 14px; font-weight: bold;
        }}
        QPushButton#actionButton:hover, QPushButton#entry_button:hover {{ background: #648bb9; }}
        QPushButton#entry_button:disabled {{ background: #aab4bf; color: #f5f6f8; }}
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
        QLineEdit, QComboBox, QDateEdit {{
            background: white;
            color: #34465a;
            border: 1px solid #bac9da;
            border-radius: 6px;
            padding: 8px;
            min-height: 20px;
            font-size: 13px;
        }}

        QComboBox QAbstractItemView {{
            background-color: #ffffff;
            color: #34465a;
            selection-background-color: #e5e7eb;
            selection-color: #34465a;
            border: none;
            outline: none;
        }}

        QComboBox QAbstractItemView::item {{
            background-color: #ffffff;
            color: #34465a;
            min-height: 28px;
        }}

        QComboBox QAbstractItemView::item:hover {{
            background-color: #e5e7eb;
            color: #34465a;
        }}

        QComboBox QAbstractItemView::item:selected {{
            background-color: #e5e7eb;
            color: #34465a;
        }}

        QTableWidget {{
            background-color: #ffffff;
            color: #34465a;
            alternate-background-color: #f4f7fb;
            border: 1px solid {c['border']};
            border-radius: 7px;
            gridline-color: #d9e2ec;
            selection-background-color: #dceafa;
            selection-color: #34465a;
        }}

        QTableWidget::item {{
            color: #34465a;
        }}

        QTableWidget::item:selected {{
            background-color: #dceafa;
            color: #34465a;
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
            "目前停車數量", "0 輛", "#e4effb"
        )
        stats_row.addWidget(card)

        card, self.available_label = self._stat_card(
            "剩餘車位", f"{TOTAL_SPACES} 格", "#e5f1e5"
        )
        stats_row.addWidget(card)

        card, self.usage_label = self._stat_card(
            "使用率", "0%", "#ecebfa"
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
        self.space_combo.addItem("請選擇空車位", None)
        self.space_combo.setView(QListView())

        form.addWidget(self.space_combo, 1, 1)
        panel_layout.addLayout(form)

        button_row = QHBoxLayout()
        self.entry_button = QPushButton("車輛進場")
        self.entry_button.setObjectName("entry_button")
        self.entry_button.clicked.connect(self.handle_vehicle_entry)

        self.exit_button = QPushButton("車輛離場")
        self.exit_button.setObjectName("exitButton")
        self.exit_button.clicked.connect(self.handle_vehicle_exit)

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

    def handle_vehicle_entry(self):
        """呼叫組員 B 的正式進場功能。"""
        plate = self.plate_input.text().strip().upper()
        space = self.space_combo.currentData()

        if not plate:
            QMessageBox.warning(self, "資料不足", "請先輸入車牌號碼。")
            return
        if not space:
            QMessageBox.warning(self, "資料不足", "請選擇空車位。")
            return

        try:
            result = vehicle_entry(plate, space)
            self.update_clock()
            if result.get("success"):
                self.plate_input.clear()
                self.refresh_all()
                self.search_records()
                QMessageBox.information(self, "完成", result.get("message", "進場成功"))
            else:
                self.refresh_all()
                QMessageBox.warning(self, "無法進場", result.get("message", "進場失敗"))
        except Exception as exc:
            QMessageBox.critical(self, "進場錯誤", str(exc))

    def handle_vehicle_exit(self):
        """呼叫組員 B 的正式離場功能。"""
        plate = self.plate_input.text().strip().upper()
        if not plate:
            QMessageBox.warning(self, "資料不足", "請輸入要離場的車牌號碼。")
            return

        try:
            result = vehicle_exit(plate)
            self.update_clock()
            if result.get("success"):
                self.plate_input.clear()
                self.refresh_all()
                self.search_records()
                QMessageBox.information(self, "完成", result.get("message", "離場成功"))
            else:
                QMessageBox.warning(self, "無法離場", result.get("message", "離場失敗"))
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
        self.search_input.returnPressed.connect(self.search_records)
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

        self.page_info_label = QLabel("第 1 / 1 頁　共 0 筆")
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
        """直接讀取組員 C 的資料庫查詢結果，不使用示範紀錄。"""
        keyword = self.search_input.text().strip().upper() or None
        try:
            rows = search_records(keyword)
            self.filtered_records = [
                {
                    "id": str(row.get("id", "")),
                    "plate": row.get("plate_number", ""),
                    "space": row.get("parking_space", ""),
                    "entry": row.get("entry_time", ""),
                    "exit": row.get("exit_time") or "",
                }
                for row in rows
            ]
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
    # 統計分析頁：嵌入組員 C 的正式統計圖表
    # --------------------------------------------------------

    def _build_analysis_page(self):
        page, layout = self._page_container("每日車輛進出場統計")

        controls = QHBoxLayout()
        controls.addWidget(QLabel("統計日期："))
        today = datetime.now(TIMEZONE).date()
        self.statistics_date = QDateEdit(QDate(today.year, today.month, today.day))
        self.statistics_date.setDisplayFormat("yyyy-MM-dd")
        self.statistics_date.setCalendarPopup(True)
        controls.addWidget(self.statistics_date)
        today_button = QPushButton("今天")
        today_button.setObjectName("pageButton")
        today_button.clicked.connect(self.show_today_statistics)
        controls.addWidget(today_button)
        controls.addStretch()

        self.statistics_button = QPushButton("更新統計")
        self.statistics_button.setObjectName("pageButton")
        self.statistics_button.clicked.connect(self.refresh_analysis)
        controls.addWidget(self.statistics_button)
        layout.addLayout(controls)

        chart_panel, chart_panel_layout = self._panel()
        self.chart_layout = QVBoxLayout()
        self.chart_status_label = QLabel("載入統計圖表中……")
        self.chart_status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.chart_status_label.setStyleSheet(
            "color: #7c8da0; font-size: 14px; padding: 18px;"
        )
        self.chart_layout.addWidget(self.chart_status_label)
        chart_panel_layout.addLayout(self.chart_layout)
        layout.addWidget(chart_panel, 1)
        self.statistics_date.dateChanged.connect(self.refresh_analysis)
        return page

    def show_today_statistics(self):
        today = datetime.now(TIMEZONE).date()
        target = QDate(today.year, today.month, today.day)
        if target == self.statistics_date.date():
            self.refresh_analysis()
        else:
            self.statistics_date.setDate(target)

    # --------------------------------------------------------
    # 介面更新與頁面切換
    # --------------------------------------------------------

    def refresh_all(self):
        """從組員 B、C 的正式資料來源更新首頁與空車位選單。"""
        try:
            states = get_parking_spaces()
            active_vehicles = get_active_vehicles()
            self.occupied = {
                row["parking_space"]: row["plate_number"]
                for row in active_vehicles
            }

            stats = get_statistics()
            occupied_count = int(stats["occupied_spaces"])
            available_count = int(stats["available_spaces"])
            usage_rate = float(stats["usage_rate"])

            self.occupied_label.setText(f"{occupied_count} 輛")
            self.available_label.setText(f"{available_count} 格")
            self.usage_label.setText(f"{usage_rate:.1f}%")

            for index, space in enumerate(PARKING_SPACES):
                row, col = divmod(index, 5)
                item = self.parking_table.item(row, col)
                is_occupied = states.get(space) == OCCUPIED
                item.setText(f"{space}\n使用中" if is_occupied else f"{space}\n空位")
                item.setBackground(
                    QColor(COLORS["occupied_light"] if is_occupied else COLORS["empty_light"])
                )
                item.setForeground(
                    QColor("#963f3f" if is_occupied else "#477a50")
                )
                item.setData(Qt.ItemDataRole.UserRole, space)

            # 選單只放入資料庫目前標示為空位的車位。
            current_space = self.space_combo.currentData()
            self.space_combo.blockSignals(True)
            self.space_combo.clear()
            available_spaces = [
                space for space in PARKING_SPACES if states.get(space) == AVAILABLE
            ]
            self.space_combo.addItem(
                "請選擇空車位" if available_spaces else "停車場已滿", None
            )
            for space in available_spaces:
                self.space_combo.addItem(space, space)
            if current_space:
                index = self.space_combo.findData(current_space)
                if index >= 0:
                    self.space_combo.setCurrentIndex(index)
            self.space_combo.blockSignals(False)
            self.entry_button.setEnabled(bool(available_spaces))
            self.space_combo.setEnabled(bool(available_spaces))

        except Exception as exc:
            QMessageBox.critical(self, "資料更新失敗", str(exc))

    def refresh_analysis(self):
        """直接嵌入組員 C 回傳的 Matplotlib Figure。"""
        while self.chart_layout.count():
            child = self.chart_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        try:
            from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
            day = self.statistics_date.date().toString("yyyy-MM-dd")
            figure = create_statistics_chart(day)
            canvas = FigureCanvasQTAgg(figure)

            canvas.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Expanding
            )

            self.chart_layout.addWidget(canvas)
        except Exception as exc:
            self.chart_status_label = QLabel(
                f"統計圖表載入失敗：{exc}\n請確認組員 C 的圖表字型設定。"
            )
            self.chart_status_label.setStyleSheet(
                "color: #c62828; background-color: #ffffff; "
                "font-size: 15px; padding: 15px;"
            )
            self.chart_status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.chart_layout.addWidget(self.chart_status_label)

    def switch_page(self, index):
        self.pages.setCurrentIndex(index)
        for i, button in enumerate(self.nav_buttons):
            button.setProperty("selected", i == index)
            button.style().unpolish(button)
            button.style().polish(button)

        if index in (0, 1):
            self.refresh_all()
        elif index == 2:
            self.search_records()
        elif index == 3:
            self.refresh_analysis()
        self.update_clock()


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

    try:
        init_database()
    except Exception as exc:
        QMessageBox.critical(None, "資料庫初始化失敗", str(exc))
        return

    window = create_main_window()
    window.show()

    if owns_app:
        sys.exit(app.exec())
    return window


if __name__ == "__main__":
    main()
