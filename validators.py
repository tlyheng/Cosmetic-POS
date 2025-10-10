# validators.py
import re

class ProductValidator:
    @staticmethod
    def validate(name, price, stock, barcode):
        errors = []
        if not name or len(name.strip()) < 2:
            errors.append("Product name required")
        if price is None or price < 0:
            errors.append("Price must be >= 0")
        if stock is None or stock < 0:
            errors.append("Stock must be >= 0")
        if barcode and len(barcode.strip()) < 3:
            errors.append("Barcode too short")
        return errors

class CustomerValidator:
    PHONE_RE = re.compile(r"^[0-9+\-\s]{6,}$")
    EMAIL_RE = re.compile(r"^[^@]+@[^@]+\.[^@]+$")

    @staticmethod
    def validate(name, phone, email):
        errors = []
        if not name or len(name.strip()) < 2:
            errors.append("Customer name required")
        if phone and not CustomerValidator.PHONE_RE.match(phone):
            errors.append("Phone format invalid")
        if email and not CustomerValidator.EMAIL_RE.match(email):
            errors.append("Email format invalid")
        return errors

class SaleValidator:
    @staticmethod
    def validate_cart(items, paid):
        errors = []
        if not items:
            errors.append("Cart is empty")
        total = sum(it["qty"] * it["unitprice"] for it in items)
        if paid is None or paid < total:
            errors.append("Paid must cover total")
        for it in items:
            if it["qty"] <= 0:
                errors.append("Quantity must be > 0")
            if it["unitprice"] < 0:
                errors.append("Unit price must be >= 0")
        return errors
