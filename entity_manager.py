# entity_manager.py
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem, QMessageBox
from dialogs import ProductDialog, CustomerDialog

class ProductManager(QWidget):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        layout = QVBoxLayout(self)
        btns = QHBoxLayout()
        self.btn_add = QPushButton("Add")
        self.btn_add.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; padding: 8px; border: none; }")
        self.btn_edit = QPushButton("Edit")
        self.btn_edit.setStyleSheet("QPushButton { padding: 8px; }")
        self.btn_del = QPushButton("Delete")
        self.btn_del.setStyleSheet("QPushButton { background-color: #f44336; color: white; padding: 8px; border: none; }")
        self.btn_refresh = QPushButton("Refresh")
        self.btn_refresh.setStyleSheet("QPushButton { padding: 8px; }")
        for b in (self.btn_add, self.btn_edit, self.btn_del, self.btn_refresh):
            btns.addWidget(b)
        layout.addLayout(btns)
        self.tbl = QTableWidget(0, 6)
        self.tbl.setHorizontalHeaderLabels(["ID","Name","Category","Barcode","Price","Stock"])
        self.tbl.setStyleSheet("""
            QTableWidget {
                background-color: white;
                gridline-color: #e0e0e0;
                color: #333;
            }
            QTableWidget::item {
                background-color: white;
                color: #333;
                padding: 5px;
            }
            QTableWidget::item:selected {
                background-color: #D3CCD3;
                color: #333;
            }
            QHeaderView::section {
                background-color: #8B7B8B;
                color: white;
                padding: 8px;
                font-weight: bold;
                border: none;
            }
        """)
        layout.addWidget(self.tbl)
        self.btn_add.clicked.connect(self.add_item)
        self.btn_edit.clicked.connect(self.edit_item)
        self.btn_del.clicked.connect(self.delete_item)
        self.btn_refresh.clicked.connect(self.refresh)
        self.refresh()

    def refresh(self):
        rows = self.db.list_products()
        self.tbl.setRowCount(0)
        for r in rows:
            row = self.tbl.rowCount()
            self.tbl.insertRow(row)
            for c, val in enumerate(r):
                self.tbl.setItem(row, c, QTableWidgetItem(str(val) if val is not None else ""))

    def _selected_id(self):
        idx = self.tbl.currentRow()
        if idx < 0:
            return None
        return int(self.tbl.item(idx, 0).text())

    def add_item(self):
        dlg = ProductDialog(self)
        if dlg.exec():
            data, errs = dlg.get_data()
            if errs:
                QMessageBox.warning(self, "Validation", "\n".join(errs))
                return
            try:
                self.db.add_product(**data)
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def edit_item(self):
        pid = self._selected_id()
        if not pid:
            return
        row = self.tbl.currentRow()
        data = {
            "name": self.tbl.item(row,1).text(),
            "category": self.tbl.item(row,2).text(),
            "barcode": self.tbl.item(row,3).text(),
            "price": float(self.tbl.item(row,4).text()),
            "stock": int(self.tbl.item(row,5).text())
        }
        dlg = ProductDialog(self, data)
        if dlg.exec():
            new_data, errs = dlg.get_data()
            if errs:
                QMessageBox.warning(self, "Validation", "\n".join(errs))
                return
            try:
                self.db.update_product(pid, **new_data)
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def delete_item(self):
        pid = self._selected_id()
        if not pid:
            return
        if QMessageBox.question(self, "Confirm", "Delete selected product?") == QMessageBox.StandardButton.Yes:
            try:
                self.db.delete_product(pid)
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

class CustomerManager(QWidget):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        layout = QVBoxLayout(self)
        btns = QHBoxLayout()
        self.btn_add = QPushButton("Add")
        self.btn_add.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; padding: 8px; border: none; }")
        self.btn_edit = QPushButton("Edit")
        self.btn_edit.setStyleSheet("QPushButton { padding: 8px; }")
        self.btn_del = QPushButton("Delete")
        self.btn_del.setStyleSheet("QPushButton { background-color: #f44336; color: white; padding: 8px; border: none; }")
        self.btn_refresh = QPushButton("Refresh")
        self.btn_refresh.setStyleSheet("QPushButton { padding: 8px; }")
        for b in (self.btn_add, self.btn_edit, self.btn_del, self.btn_refresh):
            btns.addWidget(b)
        layout.addLayout(btns)
        self.tbl = QTableWidget(0, 5)
        self.tbl.setHorizontalHeaderLabels(["ID","Name","Phone","Email","Points"])
        self.tbl.setStyleSheet("""
            QTableWidget {
                background-color: white;
                gridline-color: #e0e0e0;
                color: #333;
            }
            QTableWidget::item {
                background-color: white;
                color: #333;
                padding: 5px;
            }
            QTableWidget::item:selected {
                background-color: #D3CCD3;
                color: #333;
            }
            QHeaderView::section {
                background-color: #8B7B8B;
                color: white;
                padding: 8px;
                font-weight: bold;
                border: none;
            }
        """)
        layout.addWidget(self.tbl)
        self.btn_add.clicked.connect(self.add_item)
        self.btn_edit.clicked.connect(self.edit_item)
        self.btn_del.clicked.connect(self.delete_item)
        self.btn_refresh.clicked.connect(self.refresh)
        self.refresh()

    def refresh(self):
        rows = self.db.list_customers()
        self.tbl.setRowCount(0)
        for r in rows:
            row = self.tbl.rowCount()
            self.tbl.insertRow(row)
            for c, val in enumerate(r):
                self.tbl.setItem(row, c, QTableWidgetItem(str(val) if val is not None else ""))

    def _selected_id(self):
        idx = self.tbl.currentRow()
        if idx < 0:
            return None
        return int(self.tbl.item(idx, 0).text())

    def add_item(self):
        dlg = CustomerDialog(self)
        if dlg.exec():
            data, errs = dlg.get_data()
            if errs:
                QMessageBox.warning(self, "Validation", "\n".join(errs))
                return
            try:
                self.db.add_customer(**data)
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def edit_item(self):
        cid = self._selected_id()
        if not cid:
            return
        row = self.tbl.currentRow()
        data = {
            "name": self.tbl.item(row,1).text(),
            "phone": self.tbl.item(row,2).text(),
            "email": self.tbl.item(row,3).text()
        }
        dlg = CustomerDialog(self, data)
        if dlg.exec():
            new_data, errs = dlg.get_data()
            if errs:
                QMessageBox.warning(self, "Validation", "\n".join(errs))
                return
            try:
                self.db.update_customer(cid, **new_data)
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def delete_item(self):
        cid = self._selected_id()
        if not cid:
            return
        if QMessageBox.question(self, "Confirm", "Delete selected customer?") == QMessageBox.StandardButton.Yes:
            try:
                self.db.delete_customer(cid)
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))
