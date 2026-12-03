import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QStackedWidget, QPushButton, QHBoxLayout, QMessageBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from app.db import init_db
from app.pages import (
    DashboardPage, InventoryPage, PhonesPage, ProductsPage, CustomersPage,
    SuppliersPage, SalesPage, PurchasesPage, MaintenancePage, SoftwarePage,
    ExpensesPage, ReportsPage, SettingsPage
)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "almostaqbal.db"

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("نظام المستقبل لإدارة السنترال")
        self.resize(1280, 800)
        self.setLayoutDirection(Qt.RightToLeft)

        self.pages = {}
        central = QWidget()
        self.setCentralWidget(central)
        outer = QHBoxLayout(central)
        outer.setContentsMargins(0,0,0,0)

        self.stack = QStackedWidget()
        outer.addWidget(self.stack, 1)

        nav = QWidget()
        nav.setFixedWidth(230)
        nav_layout = QVBoxLayout(nav)
        nav_layout.setAlignment(Qt.AlignTop)
        title = QLabel("المستقبل")
        title.setObjectName("brand")
        title.setAlignment(Qt.AlignCenter)
        nav_layout.addWidget(title)

        items = [
            ("الرئيسية", DashboardPage),
            ("الجرد والإدخال الأولي", InventoryPage),
            ("الموبايلات", PhonesPage),
            ("المنتجات والإكسسوارات", ProductsPage),
            ("المبيعات", SalesPage),
            ("المشتريات", PurchasesPage),
            ("العملاء", CustomersPage),
            ("الموردون", SuppliersPage),
            ("الصيانة", MaintenancePage),
            ("خدمات السوفت", SoftwarePage),
            ("المصروفات", ExpensesPage),
            ("التقارير", ReportsPage),
            ("الإعدادات", SettingsPage),
        ]

        for name, cls in items:
            page = cls(DB_PATH, self)
            self.pages[name] = page
            self.stack.addWidget(page)
            btn = QPushButton(name)
            btn.setMinimumHeight(42)
            btn.clicked.connect(lambda checked=False, p=page: self.stack.setCurrentWidget(p))
            nav_layout.addWidget(btn)

        outer.addWidget(nav)

        self.stack.setCurrentWidget(self.pages["الرئيسية"])

        self.setStyleSheet("""
            QWidget { font-family: "Segoe UI"; font-size: 14px; }
            QMainWindow { background: #f5f6f8; }
            #brand { font-size: 28px; font-weight: 700; padding: 20px 5px; }
            QPushButton { border: none; padding: 10px; text-align: right; border-radius: 7px; }
            QPushButton:hover { background: #e7e9ee; }
            QLabel#pageTitle { font-size: 26px; font-weight: 700; }
            QFrame#card { background: white; border-radius: 12px; }
        """)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("نظام المستقبل")
    init_db(DB_PATH)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())
