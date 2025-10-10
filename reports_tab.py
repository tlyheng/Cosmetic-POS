# reports_tab.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTableWidget, QTableWidgetItem, QDateEdit, QFrame
)
from PyQt6.QtCore import QDate, Qt
from PyQt6.QtGui import QFont

class ReportsTab(QWidget):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        main_layout = QVBoxLayout(self)
        
        # Date filter row
        filter_row = QHBoxLayout()
        self.from_date = QDateEdit()
        self.from_date.setCalendarPopup(True)
        self.from_date.setDate(QDate.currentDate().addDays(-30))
        self.from_date.setDisplayFormat("MM/dd/yyyy")
        
        self.to_date = QDateEdit()
        self.to_date.setCalendarPopup(True)
        self.to_date.setDate(QDate.currentDate())
        self.to_date.setDisplayFormat("MM/dd/yyyy")
        
        self.btn_apply = QPushButton("Apply Filter")
        self.btn_apply.setStyleSheet("""
            QPushButton {
                background-color: #8B7B8B;
                color: white;
                padding: 8px;
                border: none;
            }
            QPushButton:hover {
                background-color: #7A6A7A;
            }
        """)
        
        filter_row.addWidget(self.from_date)
        filter_row.addWidget(self.to_date)
        filter_row.addWidget(self.btn_apply)
        filter_row.addStretch()
        main_layout.addLayout(filter_row)
        
        # Metrics cards row
        metrics_row = QHBoxLayout()
        self.card_revenue = self._create_metric_card("Total Revenue", "$0.00")
        self.card_sales = self._create_metric_card("Total Sales", "0")
        self.card_items = self._create_metric_card("Total Items Sold", "0")
        metrics_row.addWidget(self.card_revenue)
        metrics_row.addWidget(self.card_sales)
        metrics_row.addWidget(self.card_items)
        main_layout.addLayout(metrics_row)
        
        # Tables row: Sales detail (left) + Product breakdown (right)
        tables_row = QHBoxLayout()
        
        # Left: Sales detail
        left_box = QVBoxLayout()
        left_lbl = QLabel("Sales Detail")
        left_lbl.setStyleSheet("font-weight: bold; font-size: 14px; color: #333;")
        left_box.addWidget(left_lbl)
        self.sales_table = QTableWidget(0, 3)
        self.sales_table.setHorizontalHeaderLabels(["Sale ID", "Date", "Total Amount"])
        self.sales_table.setStyleSheet("""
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
        left_box.addWidget(self.sales_table)
        
        # Right: Product breakdown
        right_box = QVBoxLayout()
        right_lbl = QLabel("Product Breakdown")
        right_lbl.setStyleSheet("font-weight: bold; font-size: 14px; color: #333;")
        right_box.addWidget(right_lbl)
        self.product_table = QTableWidget(0, 2)
        self.product_table.setHorizontalHeaderLabels(["Product Name", "Quantity Sold"])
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
        right_box.addWidget(self.product_table)
        
        tables_row.addLayout(left_box, 1)
        tables_row.addLayout(right_box, 1)
        main_layout.addLayout(tables_row)
        
        # Low stock button
        self.btn_low = QPushButton("Show Low Stock Products")
        self.btn_low.setStyleSheet("QPushButton { padding: 8px; }")
        main_layout.addWidget(self.btn_low)
        
        # Connect signals
        self.btn_apply.clicked.connect(self.refresh_dashboard)
        self.btn_low.clicked.connect(self.show_low_stock)
        
        # Initial load
        self.refresh_dashboard()

    def _create_metric_card(self, title, value):
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setStyleSheet("QFrame { background-color: #f5f5f5; border: 1px solid #ddd; padding: 10px; }")
        layout = QVBoxLayout(frame)
        
        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("color: #666; font-size: 12px;")
        
        lbl_value = QLabel(value)
        lbl_value.setObjectName("metric_value")
        font = QFont()
        font.setPointSize(20)
        font.setBold(True)
        lbl_value.setFont(font)
        lbl_value.setStyleSheet("color: #333;")
        
        layout.addWidget(lbl_title)
        layout.addWidget(lbl_value)
        layout.addStretch()
        
        frame.value_label = lbl_value
        return frame

    def refresh_dashboard(self):
        fromdate = self.from_date.date().toString("yyyy-MM-dd")
        todate = self.to_date.date().toString("yyyy-MM-dd")
        
        # Metrics
        revenue, sales, items = self.db.dashboard_metrics(fromdate, todate)
        self.card_revenue.value_label.setText(f"${revenue:.2f}")
        self.card_sales.value_label.setText(str(sales))
        self.card_items.value_label.setText(str(items))
        
        # Sales detail
        sales_rows = self.db.dashboard_sales_detail(fromdate, todate)
        self.sales_table.setRowCount(0)
        for r in sales_rows:
            row = self.sales_table.rowCount()
            self.sales_table.insertRow(row)
            self.sales_table.setItem(row, 0, QTableWidgetItem(str(r[0])))
            self.sales_table.setItem(row, 1, QTableWidgetItem(str(r[1])))
            self.sales_table.setItem(row, 2, QTableWidgetItem(f"${r[2]:.2f}"))
        
        # Product breakdown
        product_rows = self.db.dashboard_product_breakdown(fromdate, todate)
        self.product_table.setRowCount(0)
        for r in product_rows:
            row = self.product_table.rowCount()
            self.product_table.insertRow(row)
            self.product_table.setItem(row, 0, QTableWidgetItem(str(r[0])))
            self.product_table.setItem(row, 1, QTableWidgetItem(str(r[1])))

    def show_low_stock(self):
        from PyQt6.QtWidgets import QMessageBox
        rows = self.db.low_stock(5)
        if not rows:
            QMessageBox.information(self, "Low Stock", "No products with low stock (threshold: 5)")
            return
        msg = "\n".join([f"{r[1]}: {r[2]} units" for r in rows])
        QMessageBox.warning(self, "Low Stock Products", msg)
