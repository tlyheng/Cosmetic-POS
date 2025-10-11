# pos_tab.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QMessageBox, QSplitter
)
from PyQt6.QtCore import Qt

class POSTab(QWidget):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.cart = []
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left: product browser
        left = QWidget()
        left_layout = QVBoxLayout(left)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by name or barcode...")
        self.btn_search = QPushButton("Search")
        self.btn_search.setStyleSheet("""
            QPushButton {
                background: #8B7B8B;
                color: white;
                padding: 8px;
                border: none;
            }
            QPushButton:hover {
                background: #7A6A7A;
            }
        """)
        search_row = QHBoxLayout()
        search_row.addWidget(self.search_input)
        search_row.addWidget(self.btn_search)
        left_layout.addLayout(search_row)
        
        self.product_table = QTableWidget(0, 5)
        self.product_table.setHorizontalHeaderLabels(["ID","Name","Barcode","Price","Stock"])
        self.product_table.setStyleSheet("""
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
        left_layout.addWidget(self.product_table)
        
        self.qty_input = QLineEdit()
        self.qty_input.setText("1")
        self.btn_add_selected = QPushButton("Add Selected to Cart")
        self.btn_add_selected.setStyleSheet("""
            QPushButton {
                background: #4CAF50;
                color: white;
                padding: 8px;
                border: none;
            }
            QPushButton:hover {
                background: #45a049;
            }
        """)
        add_row = QHBoxLayout()
        add_row.addWidget(QLabel("Qty:"))
        add_row.addWidget(self.qty_input)
        add_row.addWidget(self.btn_add_selected)
        left_layout.addLayout(add_row)
        
        # Right: cart
        right = QWidget()
        right_layout = QVBoxLayout(right)
        self.cart_table = QTableWidget(0, 5)
        self.cart_table.setHorizontalHeaderLabels(["ProductID","Name","Qty","UnitPrice","LineTotal"])
        self.cart_table.setStyleSheet("""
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
        right_layout.addWidget(self.cart_table)
        
        self.btn_remove = QPushButton("Remove Selected from Cart")
        self.btn_remove.setStyleSheet("""
            QPushButton {
                background: #f44336;
                color: white;
                padding: 8px;
                border: none;
            }
            QPushButton:hover {
                background: #d32f2f;
            }
        """)
        right_layout.addWidget(self.btn_remove)
        
        pay = QHBoxLayout()
        self.lbl_total = QLabel("Total: 0.00")
        self.lbl_total.setStyleSheet("font-weight: bold; color: #8B7B8B; font-size: 16px;")
        self.paid = QLineEdit()
        self.paid.setPlaceholderText("Paid amount")
        self.customer_phone = QLineEdit()
        self.customer_phone.setPlaceholderText("Customer Phone (for loyalty points)")
        self.btn_checkout = QPushButton("Checkout")
        self.btn_checkout.setStyleSheet("""
            QPushButton {
                background: #8B7B8B;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #7A6A7A;
            }
        """)
        for w in (self.lbl_total, self.paid, self.customer_phone, self.btn_checkout):
            pay.addWidget(w)
        right_layout.addLayout(pay)
        
        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setSizes([400, 600])
        
        main = QVBoxLayout(self)
        main.addWidget(splitter)
        
        self.btn_search.clicked.connect(self.search_products)
        self.btn_add_selected.clicked.connect(self.add_selected_to_cart)
        self.btn_remove.clicked.connect(self.remove_from_cart)
        self.btn_checkout.clicked.connect(self.checkout)
        
        self.search_products()

    def search_products(self):
        term = self.search_input.text().strip()
        if term:
            rows = self.db.query_all(
                "SELECT productid, name, category, barcode, price, stock FROM Product WHERE name LIKE ? OR barcode LIKE ? ORDER BY name;",
                (f"%{term}%", f"%{term}%")
            )
        else:
            rows = self.db.list_products()
        self.product_table.setRowCount(0)
        for r in rows:
            row = self.product_table.rowCount()
            self.product_table.insertRow(row)
            self.product_table.setItem(row, 0, QTableWidgetItem(str(r[0])))
            self.product_table.setItem(row, 1, QTableWidgetItem(str(r[1])))
            self.product_table.setItem(row, 2, QTableWidgetItem(str(r[3]) if r[3] else ""))
            self.product_table.setItem(row, 3, QTableWidgetItem(f"{r[4]:.2f}"))
            self.product_table.setItem(row, 4, QTableWidgetItem(str(r[5])))

    def add_selected_to_cart(self):
        row = self.product_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Selection", "Please select a product from the list")
            return
        try:
            qty = int(self.qty_input.text() or "1")
        except ValueError:
            QMessageBox.warning(self, "Qty", "Quantity invalid")
            return
        if qty <= 0:
            QMessageBox.warning(self, "Qty", "Quantity must be > 0")
            return
        
        pid = int(self.product_table.item(row, 0).text())
        name = self.product_table.item(row, 1).text()
        price = float(self.product_table.item(row, 3).text())
        stock = int(self.product_table.item(row, 4).text())
        
        if qty > stock:
            QMessageBox.warning(self, "Stock", "Insufficient stock")
            return
        
        for it in self.cart:
            if it["productid"] == pid:
                it["qty"] += qty
                break
        else:
            self.cart.append({"productid": pid, "name": name, "qty": qty, "unitprice": price})
        self.refresh_cart()

    def remove_from_cart(self):
        row = self.cart_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Selection", "Please select an item from cart")
            return
        del self.cart[row]
        self.refresh_cart()

    def refresh_cart(self):
        self.cart_table.setRowCount(0)
        total = 0.0
        for it in self.cart:
            lt = round(it["qty"] * it["unitprice"], 2)
            total += lt
            row = self.cart_table.rowCount()
            self.cart_table.insertRow(row)
            self.cart_table.setItem(row, 0, QTableWidgetItem(str(it["productid"])))
            self.cart_table.setItem(row, 1, QTableWidgetItem(it["name"]))
            self.cart_table.setItem(row, 2, QTableWidgetItem(str(it["qty"])))
            self.cart_table.setItem(row, 3, QTableWidgetItem(f"{it['unitprice']:.2f}"))
            self.cart_table.setItem(row, 4, QTableWidgetItem(f"{lt:.2f}"))
        self.lbl_total.setText(f"Total: {total:.2f}")

    def checkout(self):
        try:
            paid = float(self.paid.text() or "0")
        except ValueError:
            QMessageBox.warning(self, "Paid", "Paid amount invalid")
            return
        
        # Get customer by phone number
        phone = self.customer_phone.text().strip()
        customerid = None
        customer_name = None
        current_points = 0
        
        if phone:
            customer = self.db.find_customer_by_phone(phone)
            if customer:
                customerid = customer[0]
                customer_name = customer[1]
                current_points = customer[2]
            else:
                QMessageBox.warning(self, "Customer Not Found", 
                    f"No customer found with phone: {phone}\n\nPlease check the Customers tab to add them first.")
                return
        
        if not self.cart:
            QMessageBox.warning(self, "Cart", "Cart is empty")
            return
        
        items = [{"productid": it["productid"], "qty": it["qty"], "unitprice": it["unitprice"]} for it in self.cart]
        try:
            saleid, total, change, points_earned = self.db.checkout(items, customerid, paid)
            msg = f"Sale #{saleid}\nTotal: ${total:.2f}\nChange: ${change:.2f}"
            if customerid:
                new_points = current_points + points_earned
                msg += f"\n\n Loyalty Reward "
                msg += f"\nCustomer: {customer_name}"
                msg += f"\nPoints Earned: +{points_earned}"
                msg += f"\nTotal Points: {new_points}"
            QMessageBox.information(self, "Success", msg)
            self.cart.clear()
            self.refresh_cart()
            self.paid.clear()
            self.customer_phone.clear()
            self.search_products()
        except Exception as e:
            QMessageBox.critical(self, "Checkout error", str(e))
