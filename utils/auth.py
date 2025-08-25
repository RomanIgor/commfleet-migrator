import streamlit as st
import json
import hashlib
from pathlib import Path

USER_FILE = Path("users.json")

def hash_password(password):
    """Hash a password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    """Load users from users.json file"""
    if not USER_FILE.exists():
        return {}
    try:
        with open(USER_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return {}

def load_admins_from_secrets():
    """Load admin users from st.secrets with fallback"""
    try:
        # Check if st.secrets is available and has admin_users
        if hasattr(st, 'secrets') and st.secrets is not None:
            return st.secrets.get("admin_users", {})
        return {}
    except Exception:
        # Fallback if st.secrets is not available
        return {}

def validate_user(username, password):
    """Validate user credentials"""
    if not username or not password:
        return False
    
    password_hash = hash_password(password)

    # Priority: Admins from secrets.toml
    try:
        admin_users = load_admins_from_secrets()
        if username in admin_users and admin_users[username] == password_hash:
            return True
    except Exception:
        # Continue with local users if secrets fail
        pass

    # Fallback: Check in users.json
    try:
        users = load_users()
        if username in users:
            return users[username]["password"] == password_hash
    except Exception:
        # Log error but don't expose it
        pass

    return False

def get_user_role(username):
    """Get user role with fallback"""
    if not username:
        return "user"
    
    try:
        # Admins from secrets always have "admin" role
        admin_users = load_admins_from_secrets()
        if username in admin_users:
            return "admin"
    except Exception:
        pass
    
    # Fallback to local users
    try:
        users = load_users()
        return users.get(username, {}).get("role", "user")
    except Exception:
        return "user"

def save_users(users):
    """Save users to users.json file"""
    try:
        with open(USER_FILE, "w", encoding="utf-8") as f:
            json.dump(users, f, indent=2)
        return True
    except Exception:
        return False

def add_user(username, password, role="user"):
    """Add a new user"""
    if not username or not password:
        return False
    
    try:
        users = load_users()
        users[username] = {
            "password": hash_password(password),
            "role": role
        }
        return save_users(users)
    except Exception:
        return False

def create_default_admin():
    """Create a default admin user if no users exist"""
    try:
        users = load_users()
        if not users:
            # Create default admin user
            default_admin = {
                "admin": {
                    "password": hash_password("admin"),
                    "role": "admin"
                }
            }
            save_users(default_admin)
            return True
    except Exception:
        return False
    return False

def get_auth_status():
    """Get authentication system status"""
    status = {
        "secrets_available": False,
        "local_users": False,
        "admin_users": 0,
        "total_users": 0
    }
    
    try:
        # Check secrets availability
        if hasattr(st, 'secrets') and st.secrets is not None:
            status["secrets_available"] = True
            admin_users = st.secrets.get("admin_users", {})
            status["admin_users"] = len(admin_users)
    except Exception:
        pass
    
    try:
        # Check local users
        users = load_users()
        status["local_users"] = len(users) > 0
        status["total_users"] = len(users)
    except Exception:
        pass
    
    return status
