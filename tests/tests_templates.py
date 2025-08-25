import pytest
from pathlib import Path
import shutil
import sys
import os

# Add the parent directory to the path to import from streamlit_app
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from streamlit_app import load_templates

TEMPLATE_FILE = Path("templates.json")
TEMPLATE_BACKUP = Path("templates_backup.json")

@pytest.fixture(scope="module", autouse=True)
def restore_templates():
    if TEMPLATE_FILE.exists():
        shutil.copy(TEMPLATE_FILE, TEMPLATE_BACKUP)
    yield
    if TEMPLATE_BACKUP.exists():
        shutil.copy(TEMPLATE_BACKUP, TEMPLATE_FILE)

def test_load_templates_success():
    templates = load_templates()
    assert isinstance(templates, dict)
    assert len(templates) > 0

def test_load_templates_missing():
    TEMPLATE_FILE.rename("templates_temp.json")
    try:
        result = load_templates()
        assert result == {}
    finally:
        Path("templates_temp.json").rename(TEMPLATE_FILE)

def test_load_templates_invalid_json():
    # Test with invalid JSON
    original_content = TEMPLATE_FILE.read_text(encoding="utf-8") if TEMPLATE_FILE.exists() else "{}"
    
    # Write invalid JSON
    TEMPLATE_FILE.write_text('{"invalid": json}', encoding="utf-8")
    try:
        result = load_templates()
        assert result == {}
    finally:
        # Restore original
        TEMPLATE_FILE.write_text(original_content, encoding="utf-8")

def test_load_templates_missing_templates_key():
    # Test with JSON missing 'templates' key
    original_content = TEMPLATE_FILE.read_text(encoding="utf-8") if TEMPLATE_FILE.exists() else "{}"
    
    # Write JSON without templates key
    TEMPLATE_FILE.write_text('{"other_key": "value"}', encoding="utf-8")
    try:
        result = load_templates()
        assert result == {}
    finally:
        # Restore original
        TEMPLATE_FILE.write_text(original_content, encoding="utf-8")
