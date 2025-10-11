# main.py
import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QTabWidget, QLabel, QVBoxLayout, 
    QWidget, QPushButton, QHBoxLayout, QMessageBox, QDialog
)
from PyQt6.QtCore import Qt
from db import DatabaseManager
from entity_manager import ProductManager, CustomerManager
from pos_tab import POSTab
from reports_tab import ReportsTab
from login_dialog import LoginDialog

class MainWindow(QMainWindow):
    def __init__(self, user_info):
        super().__init__()
        self.user_info = user_info  # (userid, username, role)
        self.db = DatabaseManager()
        self.setWindowTitle("Aura Cosmetics POS")
        
        # Main container
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Title header with user info
        header = QWidget()
        header.setStyleSheet("background-color: #8B7B8B; padding: 10px;")
        header_layout = QHBoxLayout(header)
        
        title = QLabel("Aura Cosmetics POS")
        title.setStyleSheet("color: white; font-size: 24px; font-weight: bold;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        user_label = QLabel(f"User: {user_info[1]} ({user_info[2].capitalize()})")
        user_label.setStyleSheet("color: white; font-size: 14px;")
        header_layout.addWidget(user_label)
        
        btn_logout = QPushButton("Logout")
        btn_logout.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                padding: 8px 16px;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
        """)
        btn_logout.clicked.connect(self.logout)
        header_layout.addWidget(btn_logout)
        
        layout.addWidget(header)
        
        # Tabs
        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background: white;
            }
            QTabBar::tab {
                background: #f5f5f5;
                color: #666;
                padding: 10px 20px;
                margin-right: 2px;
                border: none;
            }
            QTabBar::tab:selected {
                background: white;
                color: #8B7B8B;
                border-bottom: 3px solid #8B7B8B;
            }
            QTabBar::tab:hover {
                background: #e8e8e8;
            }
        """)
        
        # Both admin and cashier see POS and Customers
        tabs.addTab(POSTab(self.db), "Point of Sale")
        tabs.addTab(CustomerManager(self.db), "Customers")
        
        # Only admin sees Products and Reports
        if user_info[2] == "admin":
            tabs.addTab(ProductManager(self.db), "Products")
            tabs.addTab(ReportsTab(self.db), "Reports")
        
        layout.addWidget(tabs)
        
        self.setCentralWidget(container)
        self.resize(1200, 700)

    def logout(self):
        reply = QMessageBox.question(
            self, "Logout", 
            "Are you sure you want to logout?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.close()
            sys.exit(0)

def main():
    app = QApplication(sys.argv)
    
    db = DatabaseManager()
    
    # Show login dialog
    login = LoginDialog(db)
    if login.exec() == QDialog.DialogCode.Accepted:
        # Login successful, show main window
        w = MainWindow(login.user_info)
        w.show()
        sys.exit(app.exec())
    else:
        # Login cancelled
        sys.exit(0)

if __name__ == "__main__":
    main()
