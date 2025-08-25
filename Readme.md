# 🚗 Commfleet Data Migrator Pro

Eine professionelle Streamlit-Anwendung für die Datenmigration von Commfleet-Systemen mit verbesserter Benutzerfreundlichkeit und robuster Authentifizierung.

## ✨ Neue Features & UX-Verbesserungen

### 🎯 Benutzerführung
- **Sidebar-Guide**: Schritt-für-Schritt Anleitung für den Migrationsprozess
- **Schnellstart-Bereich**: Übersichtliche Darstellung der 5 Hauptschritte
- **Hilfe-Bereich**: Detaillierte Erklärungen zu Mapping-Typen und Pflichtfeldern

### ⚙️ Erweiterte Einstellungen
- **Fuzzy-Match Sensitivität**: Konfigurierbare Ähnlichkeitsschwelle (0.1 - 1.0)
- **"Nur Unzugeordnete" Toggle**: Fokussierte Ansicht auf nicht zugeordnete Spalten
- **Export-Optionen**: Wählbare Metadaten und Mapping-Übersichten

### 📊 Verbesserte Visualisierung
- **Mapping-Fortschritt**: Fortschrittsbalken mit detaillierten Metriken
- **Status-Indikatoren**: Farbkodierte Zuordnungsstatus (✅/❌)
- **Erweiterte Statistiken**: 4-Spalten-Layout mit Delta-Anzeigen
- **Responsive Tabs**: Bessere Organisation der Vorschau-Daten

### 🔐 Robuste Authentifizierung
- **Graceful Fallbacks**: Funktioniert auch ohne st.secrets Konfiguration
- **Fehlerbehandlung**: Sichere Behandlung von fehlenden Konfigurationen
- **Session-Management**: Verbesserte Login/Logout-Flows
- **Rollenverwaltung**: Admin/User-Berechtigungen

### 🚀 Verbesserte Benutzerfreundlichkeit
- **Leere Zustände**: Hilfreiche Nachrichten wenn keine Datei hochgeladen ist
- **Validierung**: Export nur verfügbar wenn alle Pflichtfelder zugeordnet sind
- **Fehlerbehandlung**: Detaillierte Fehlermeldungen mit Expandern
- **Responsive Design**: Optimiert für verschiedene Bildschirmgrößen

## 🛠️ Installation

### Voraussetzungen
- Python 3.8+
- pip

### Abhängigkeiten installieren
```bash
pip install -r requirements.txt
```

### Anwendung starten
```bash
streamlit run streamlit_app.py
```

## 🔧 Konfiguration

### Benutzerverwaltung
Die Anwendung unterstützt zwei Authentifizierungsmethoden:

1. **Lokale Benutzer** (`users.json`)
2. **Admin-Benutzer** (`secrets.toml`)

#### Lokale Benutzer erstellen
```python
from utils.auth import add_user
add_user("username", "password", role="user")
```

#### Admin-Benutzer in secrets.toml
```toml
[admin_users]
admin = "hashed_password_here"
```

### Templates konfigurieren
Bearbeiten Sie `templates.json` um neue Migrations-Templates hinzuzufügen:

```json
{
  "templates": {
    "Template_Name": {
      "file": "path/to/template.xlsx",
      "required": ["Pflichtfeld1", "Pflichtfeld2"],
      "description": "Beschreibung des Templates"
    }
  }
}
```

## 🧪 Tests ausführen

```bash
# Alle Tests ausführen
pytest

# Spezifische Test-Datei
pytest tests/test_auth.py

# Mit Coverage
pytest --cov=utils --cov=streamlit_app
```

## 📁 Projektstruktur

```
commfleet-migrator/
├── streamlit_app.py          # Hauptanwendung
├── config.py                 # Konfigurationsdatei
├── requirements.txt          # Python-Abhängigkeiten
├── templates.json            # Template-Konfiguration
├── logo.svg                  # App-Logo
├── utils/
│   └── auth.py              # Authentifizierung
├── templates/                # Excel-Templates
├── tests/                    # Test-Dateien
└── pages/                    # Zusätzliche Seiten
```

## 🚀 Verwendung

### 1. Anmeldung
- Benutzername und Passwort eingeben
- Unterstützt lokale Benutzer und Admin-Accounts

### 2. Template auswählen
- Wählen Sie das passende Template für Ihre Daten
- Pflichtfelder werden automatisch angezeigt

### 3. Datei hochladen
- Unterstützt Excel (.xlsx) und CSV-Dateien
- Maximale Dateigröße: 100MB

### 4. Mapping überprüfen
- Automatische Spaltenzuordnung mit konfigurierbarer Sensitivität
- Manuelle Anpassung bei Bedarf
- Fortschrittsanzeige und Validierung

### 5. Export
- Excel-Export mit Metadaten und Mapping-Übersicht
- Nur verfügbar wenn alle Pflichtfelder zugeordnet sind

## 🔍 Troubleshooting

### Häufige Probleme

**Authentifizierung funktioniert nicht**
- Überprüfen Sie die `users.json` Datei
- Stellen Sie sicher, dass `secrets.toml` korrekt konfiguriert ist

**Templates werden nicht geladen**
- Überprüfen Sie die `templates.json` Datei
- Stellen Sie sicher, dass Template-Dateien existieren

**Export schlägt fehl**
- Überprüfen Sie, ob alle Pflichtfelder zugeordnet sind
- Stellen Sie sicher, dass genügend Speicherplatz verfügbar ist

### Logs aktivieren
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🤝 Beitragen

1. Fork des Repositories
2. Feature-Branch erstellen (`git checkout -b feature/AmazingFeature`)
3. Änderungen committen (`git commit -m 'Add some AmazingFeature'`)
4. Branch pushen (`git push origin feature/AmazingFeature`)
5. Pull Request erstellen

## 📄 Lizenz

Dieses Projekt steht unter der MIT-Lizenz. Siehe `LICENSE` Datei für Details.

## 📞 Support

Bei Fragen oder Problemen:
- Erstellen Sie ein Issue im Repository
- Kontaktieren Sie das Entwicklungsteam
- Konsultieren Sie die Dokumentation

---

**Version**: 2.0.0  
**Letzte Aktualisierung**: Dezember 2024  
**Entwickelt für**: Commfleet-Systeme
