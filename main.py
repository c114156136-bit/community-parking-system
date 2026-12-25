import sys

from PyQt6.QtWidgets import QApplication, QMessageBox

from database import init_database
from interface import create_main_window


def main():
    # 建立 PyQt6 應用程式
    app = QApplication(sys.argv)

    # 初始化資料庫
    try:
        init_database()
    except Exception as error:
        QMessageBox.critical(
            None,
            "資料庫初始化失敗",
            str(error)
        )
        return 1

    # 建立並顯示主視窗
    try:
        window = create_main_window()
        window.show()
    except Exception as error:
        QMessageBox.critical(
            None,
            "系統啟動失敗",
            str(error)
        )
        return 1

    # 啟動事件循環
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
