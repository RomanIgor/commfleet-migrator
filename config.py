"""
Configuration file for Commfleet Data Migrator Pro
"""

# App Configuration
APP_CONFIG = {
    "name": "Commfleet Data Migrator Pro",
    "version": "2.0.0",
    "description": "Professionelle Datenmigration für Commfleet",
    "icon": "🚗",
    "layout": "wide",
    "initial_sidebar_state": "expanded"
}

# Default Settings
DEFAULT_SETTINGS = {
    "fuzzy_sensitivity": 0.6,
    "show_unmapped_only": False,
    "include_metadata": True,
    "include_mapping": True,
    "max_preview_rows": 10
}

# UI Configuration
UI_CONFIG = {
    "sidebar_width": 300,
    "logo_width": 200,
    "progress_bar_height": 20,
    "metric_columns": 4
}

# Export Configuration
EXPORT_CONFIG = {
    "default_filename_prefix": "migration",
    "date_format": "%Y%m%d_%H%M",
    "excel_engine": "openpyxl",
    "sheet_names": {
        "mapped_data": "Mapped_Data",
        "metadata": "Metadata",
        "mapping": "Mapping",
        "unmapped": "Nicht_zugeordnet"
    }
}

# Validation Configuration
VALIDATION_CONFIG = {
    "min_password_length": 3,
    "max_username_length": 50,
    "supported_file_types": ["xlsx", "csv"],
    "max_file_size_mb": 100
}

# Help Text
HELP_TEXTS = {
    "fuzzy_sensitivity": "Höhere Werte = strengere Übereinstimmung bei der Spaltenzuordnung",
    "show_unmapped_only": "Zeigt nur Spalten an, die noch nicht zugeordnet wurden",
    "include_metadata": "Fügt Metadaten und Statistiken zum Export hinzu",
    "include_mapping": "Fügt eine Übersicht der Spaltenzuordnung zum Export hinzu",
    "file_upload": "Unterstützte Formate: .xlsx, .csv (max. 100MB)"
}

# Error Messages
ERROR_MESSAGES = {
    "file_not_found": "Datei wurde nicht gefunden",
    "invalid_format": "Ungültiges Dateiformat",
    "empty_file": "Die hochgeladene Datei ist leer",
    "template_missing": "Template-Datei wurde nicht gefunden",
    "validation_failed": "Validierung fehlgeschlagen",
    "export_failed": "Export fehlgeschlagen"
}

# Success Messages
SUCCESS_MESSAGES = {
    "login": "✅ Anmeldung erfolgreich!",
    "mapping_complete": "🎉 Alle Spalten sind erfolgreich zugeordnet!",
    "validation_passed": "✅ Alle Pflichtfelder sind zugeordnet",
    "export_ready": "✅ Export erfolgreich vorbereitet!"
}
