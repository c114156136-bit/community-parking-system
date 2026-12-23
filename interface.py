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
