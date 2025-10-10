# dialogs.py
from PyQt6.QtWidgets import QDialog, QFormLayout, QLineEdit, QDialogButtonBox
from validators import ProductValidator, CustomerValidator

class ProductDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("Product")
        self.name = QLineEdit()
        self.category = QLineEdit()
        self.barcode = QLineEdit()
        self.price = QLineEdit()
        self.stock = QLineEdit()
        form = QFormLayout(self)
        form.addRow("Name", self.name)
        form.addRow("Category", self.category)
        form.addRow("Barcode", self.barcode)
        form.addRow("Price", self.price)
        form.addRow("Stock", self.stock)
        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        form.addRow(btns)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        if data:
            self.name.setText(data.get("name",""))
            self.category.setText(data.get("category",""))
            self.barcode.setText(data.get("barcode",""))
            self.price.setText(str(data.get("price","")))
            self.stock.setText(str(data.get("stock","")))

    def get_data(self):
        try:
            price = float(self.price.text() or 0)
        except ValueError:
            price = -1
        try:
            stock = int(self.stock.text() or 0)
        except ValueError:
            stock = -1
        data = {
            "name": self.name.text().strip(),
            "category": self.category.text().strip(),
            "barcode": self.barcode.text().strip(),
            "price": price,
            "stock": stock
        }
        errs = ProductValidator.validate(data["name"], data["price"], data["stock"], data["barcode"])
        return data, errs

class CustomerDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("Customer")
        self.name = QLineEdit()
        self.phone = QLineEdit()
        self.email = QLineEdit()
        form = QFormLayout(self)
        form.addRow("Name", self.name)
        form.addRow("Phone", self.phone)
        form.addRow("Email", self.email)
        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        form.addRow(btns)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        if data:
            self.name.setText(data.get("name",""))
            self.phone.setText(data.get("phone",""))
            self.email.setText(data.get("email",""))

    def get_data(self):
        data = {
            "name": self.name.text().strip(),
            "phone": self.phone.text().strip(),
            "email": self.email.text().strip(),
        }
        errs = CustomerValidator.validate(data["name"], data["phone"], data["email"])
        return data, errs
