# login_dialog.py
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt
from auth import AuthValidator

class LoginDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.user_info = None
        self.setWindowTitle("Aura Cosmetics POS - Login")
        self.resize(500, 450)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(25)
        layout.setContentsMargins(50, 50, 50, 50)
        
        # Title
        title = QLabel("Aura Cosmetics POS")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            QLabel {
                font-size: 32px;
                font-weight: bold;
                color: #8B7B8B;
                padding: 15px;
            }
        """)
        layout.addWidget(title)
        
        subtitle = QLabel("Login to continue")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #666; font-size: 16px; padding-bottom: 10px;")
        layout.addWidget(subtitle)
        
        layout.addSpacing(20)
        
        # Username
        self.username = QLineEdit()
        self.username.setPlaceholderText("Username")
        self.username.setMinimumHeight(50)
        self.username.setStyleSheet("""
            QLineEdit {
                padding: 14px;
                border: 2px solid #ddd;
                border-radius: 6px;
                font-size: 16px;
                background: white;
                color: #333;
            }
            QLineEdit:focus {
                border: 2px solid #8B7B8B;
            }
        """)
        layout.addWidget(self.username)
        
        # Password
        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setMinimumHeight(50)
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setStyleSheet("""
            QLineEdit {
                padding: 14px;
                border: 2px solid #ddd;
                border-radius: 6px;
                font-size: 16px;
                background: white;
                color: #333;
            }
            QLineEdit:focus {
                border: 2px solid #8B7B8B;
            }
        """)
        layout.addWidget(self.password)
        
        layout.addSpacing(15)
        
        # Info label
        info = QLabel("Default credentials:\n\nAdmin - Username: admin | Password: admin123\nCashier - Username: cashier | Password: cashier123")
        info.setStyleSheet("color: #999; font-size: 13px; line-height: 1.5;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info)
        
        layout.addSpacing(15)
        
        # Login button
        self.btn_login = QPushButton("Login")
        self.btn_login.setMinimumHeight(50)
        self.btn_login.setStyleSheet("""
            QPushButton {
                background-color: #8B7B8B;
                color: white;
                padding: 15px;
                border: none;
                border-radius: 6px;
                font-size: 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #7A6A7A;
            }
        """)
        self.btn_login.clicked.connect(self.do_login)
        layout.addWidget(self.btn_login)
        
        # Connect Enter key
        self.username.returnPressed.connect(self.do_login)
        self.password.returnPressed.connect(self.do_login)
        
        layout.addStretch()

    def do_login(self):
        username = self.username.text().strip()
        password = self.password.text()
        
        # Only validate if user actually entered something
        if not username or not password:
            QMessageBox.warning(self, "Login", "Please enter both username and password")
            return
        
        # Authenticate
        result = self.db.authenticate(username, password)
        if result:
            self.user_info = result
            QMessageBox.information(self, "Success", f"Welcome, {result[1]}!")
            self.accept()
        else:
            QMessageBox.critical(self, "Login Failed", "Invalid username or password")
            self.password.clear()
            self.password.setFocus()
