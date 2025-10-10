# auth.py
import hashlib

class AuthValidator:
    @staticmethod
    def validate_credentials(username, password):
        errors = []
        if not username or len(username.strip()) < 3:
            errors.append("Username must be at least 3 characters")
        if not password or len(password) < 4:
            errors.append("Password must be at least 4 characters")
        return errors

def hash_password(password: str) -> str:
    """Hash password with SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()
