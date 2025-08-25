import pytest
import json
from pathlib import Path
import streamlit as st
from utils.auth import validate_user, add_user, hash_password

USERS_FILE = Path("users.json")

@pytest.fixture(scope="module")
def setup_test_user():
    username = "testuser"
    password = "testpass"
    # Backup users.json
    original = USERS_FILE.read_text(encoding="utf-8") if USERS_FILE.exists() else "{}"
    add_user(username, password, role="user")
    yield username, password
    # Restore original
    USERS_FILE.write_text(original, encoding="utf-8")

def test_validate_user_success(setup_test_user):
    username, password = setup_test_user
    assert validate_user(username, password) == True

def test_validate_user_fail():
    assert validate_user("wronguser", "wrongpass") == False

def test_validate_user_empty_credentials():
    assert validate_user("", "password") == False
    assert validate_user("username", "") == False
    assert validate_user("", "") == False

def test_admin_from_secrets(monkeypatch):
    # Mock st.secrets with correct hash for "fleet"
    correct_hash = hash_password("fleet")
    fake_secrets = {
        "admin_users": {
            "admin": correct_hash
        }
    }
    monkeypatch.setattr(st, "secrets", fake_secrets)
    assert validate_user("admin", "fleet") == True
    assert validate_user("admin", "wrongpass") == False

def test_admin_from_secrets_unavailable(monkeypatch):
    # Mock st.secrets as unavailable
    monkeypatch.setattr(st, "secrets", None)
    assert validate_user("admin", "fleet") == False

def test_hash_password_consistency():
    # Test that password hashing is consistent
    password = "testpassword123"
    hash1 = hash_password(password)
    hash2 = hash_password(password)
    assert hash1 == hash2
    assert len(hash1) == 64  # SHA-256 hex digest length

def test_add_user_success():
    # Test adding a new user
    username = "newuser"
    password = "newpass"
    result = add_user(username, password, role="user")
    assert result == True
    
    # Verify user was added
    assert validate_user(username, password) == True
    
    # Cleanup
    users = json.loads(USERS_FILE.read_text(encoding="utf-8"))
    if username in users:
        del users[username]
        USERS_FILE.write_text(json.dumps(users, indent=2), encoding="utf-8")

def test_add_user_empty_credentials():
    # Test adding user with empty credentials
    assert add_user("", "password") == False
    assert add_user("username", "") == False
    assert add_user("", "") == False
