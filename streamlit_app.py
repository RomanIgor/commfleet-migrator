import streamlit as st
import pandas as pd
from difflib import get_close_matches
from datetime import datetime
import io
import json
from pathlib import Path
import traceback

from utils.auth import validate_user, get_user_role  # 🔐 Login-Funktionen
import os

# Templates laden mit Fehlerbehandlung
def load_templates():
    try:
        with open('templates.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
            if 'templates' not in data:
                st.error("Ungültiges Format: Schlüssel 'templates' fehlt")
                return {}
            return data['templates']
    except FileNotFoundError:
        st.error("templates.json wurde nicht gefunden")
        return {}
    except json.JSONDecodeError:
        st.error("Ungültiges JSON-Format in templates.json")
        return {}
    except Exception as e:
        st.error(f"Fehler beim Laden der Templates: {str(e)}")
        return {}

# Login-Formular anzeigen
def login_form():
    st.title("🔐 Login")
    with st.form("login_form"):
        username = st.text_input("Benutzername", placeholder="z. B. admin")
        password = st.text_input("Passwort", type="password", placeholder="z. B. admin")
        submitted = st.form_submit_button("Login")
        if submitted:
            if validate_user(username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.rerun()
            else:
                st.error("Benutzername oder Passwort ist falsch")
    if not Path("users.json").exists():
        st.info("Tipp: Standard-Admin ist 'admin'/'admin' (falls nicht via Secrets überschrieben).")

# Hauptfunktion der Anwendung
def main():
    st.set_page_config(
        page_title="Commfleet Data Migrator Pro",
        layout="wide",
        page_icon="🚗"
    )

    # Login-Zustand verwalten
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "uploaded" not in st.session_state:
        st.session_state.uploaded = False

    if not st.session_state.logged_in:
        login_form()
        return

    # Sidebar Navigation
    st.sidebar.success(f"👋 Willkommen, {st.session_state.username}!")
    is_admin = get_user_role(st.session_state.username) == "admin"
    page = st.sidebar.radio(
        "Navigation",
      ##  ["Migration", "Benutzerverwaltung"] if is_admin else ["Migration"]
        ["Migration"]
    )

    if st.sidebar.button("🔓 Logout"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()

    # Datenmigration starten
    st.title("🔁 Commfleet Data Migrator")

    TEMPLATES = load_templates()
    if not TEMPLATES:
        st.stop()

    with st.sidebar:
        st.image("logo.png", width=200) if Path("logo.png").exists() else st.write("Logo")
        selected_template = st.selectbox(
            "Template auswählen",
            options=list(TEMPLATES.keys()),
            format_func=lambda x: f"{x} - {TEMPLATES[x].get('description', '')}"
        )
        st.markdown("---")
        st.markdown(f"**Pflichtfelder:**\n- " + "\n- ".join(TEMPLATES[selected_template]['required']))

        # Fuzzy-Match Empfindlichkeit
        fuzzy_cutoff = st.slider(
            "Fuzzy-Schwelle",
            min_value=0.0,
            max_value=1.0,
            value=0.6,
            step=0.05,
            help="Grenzwert für unscharfe Zuordnung (höher = strenger)"
        )

        # Template-Datei herunterladen
        template_file_path = TEMPLATES[selected_template].get('file')
        if template_file_path and Path(template_file_path).exists():
            try:
                with open(template_file_path, "rb") as tf:
                    st.download_button(
                        label="📥 Template herunterladen",
                        data=tf.read(),
                        file_name=Path(template_file_path).name,
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
            except Exception as e:
                st.info(f"Template kann nicht geladen werden: {e}")
        else:
            st.info("Template-Datei nicht gefunden")

        st.markdown("---")
        # Schritt-für-Schritt-Anleitung
        step_1 = True  # Login erledigt
        step_2 = True  # Template-Auswahl
        step_3 = st.session_state.get("uploaded", False)
        st.markdown("**Schritte**")
        st.markdown(
            ("✅ 1) Login\n" +
             "✅ 2) Template auswählen\n" +
             ("✅ 3) Datei hochladen\n" if step_3 else "⏳ 3) Datei hochladen\n") +
             "⬜ 4) Zuordnung & Validierung\n" +
             "⬜ 5) Export")

    uploaded_file = st.file_uploader("Kundendatei hochladen", type=["xlsx", "csv"])
    st.session_state.uploaded = uploaded_file is not None

    if not uploaded_file:
        st.info("Laden Sie eine Excel- oder CSV-Datei hoch, passen Sie die Zuordnung an und exportieren Sie anschließend den Bericht.")

    if uploaded_file:
        try:
            process_migration(uploaded_file, TEMPLATES[selected_template], selected_template, fuzzy_cutoff)
        except Exception as e:
            st.error(f"Ein Fehler ist aufgetreten: {str(e)}")
            st.text(traceback.format_exc())

# Migrationsverarbeitung bleibt unverändert

def process_migration(uploaded_file, template_config, template_name, fuzzy_cutoff=0.6):
    try:
        template_path = template_config['file']
        if not Path(template_path).exists():
            raise FileNotFoundError(f"Template-Datei nicht gefunden: {template_path}")

        template = pd.read_excel(template_path)

        if uploaded_file.name.endswith('.xlsx'):
            client_data = pd.read_excel(uploaded_file)
        elif uploaded_file.name.endswith('.csv'):
            client_data = pd.read_csv(uploaded_file)
        else:
            raise ValueError("Dateiformat wird nicht unterstützt")

        if client_data.empty:
            raise ValueError("Die hochgeladene Datei ist leer")

    except Exception as e:
        st.error(f"Fehler beim Laden der Dateien: {str(e)}")
        return

    # Automatisches Mapping
    st.subheader("📊 Spaltenzuordnung")
    mapping = {}
    stats = {
        'exact_matches': 0,
        'fuzzy_matches': 0,
        'no_matches': 0,
        'warnings': []
    }

    for template_col in template.columns:
        try:
            exact_match = [c_col for c_col in client_data.columns
                           if str(c_col).strip().lower() == str(template_col).strip().lower()]

            if exact_match:
                mapping[template_col] = exact_match[0]
                stats['exact_matches'] += 1
            else:
                matches = get_close_matches(
                    str(template_col).strip(),
                    [str(col).strip() for col in client_data.columns],
                    n=1,
                    cutoff=fuzzy_cutoff
                )
                if matches:
                    mapping[template_col] = matches[0]
                    stats['fuzzy_matches'] += 1
                    stats['warnings'].append(f"Fuzzy-Match: {template_col} → {matches[0]}")
                else:
                    mapping[template_col] = None
                    stats['no_matches'] += 1
        except Exception as e:
            stats['warnings'].append(f"Fehler beim Mapping {template_col}: {str(e)}")
            mapping[template_col] = None

    # Statistik anzeigen
    cols = st.columns(3)
    cols[0].metric("Exakte Übereinstimmungen", stats['exact_matches'])
    cols[1].metric("Fuzzy Matches", stats['fuzzy_matches'])
    cols[2].metric("Nicht zugeordnet", stats['no_matches'])

    total_fields = len(list(template.columns))
    mapped_fields = sum(1 for v in mapping.values() if v)
    st.progress(mapped_fields / total_fields if total_fields else 0.0, text=f"Zuordnung: {mapped_fields}/{total_fields}")

    client_columns = list(client_data.columns)

    # Manuelle Anpassung
    with st.expander("🔧 Zuordnung anpassen", expanded=True):
        show_unmapped_only = st.checkbox("Nur nicht zugeordnete anzeigen", value=False)
        reset_clicked = st.button("Zuordnung zurücksetzen", help="Setzt alle manuellen Auswahlen zurück")
        if reset_clicked:
            for t_col in mapping.keys():
                key_name = f"map_{t_col}"
                if key_name in st.session_state:
                    del st.session_state[key_name]
            st.rerun()

        items_iter = list(mapping.items())
        if show_unmapped_only:
            items_iter = [(t, c) for t, c in items_iter if c is None]

        for  template_col, client_col, in items_iter:
            options = ["-- Nicht zugeordnet --"] + list(client_data.columns)
            current_index = options.index(client_col) if client_col in options else 0
            new_mapping = st.selectbox(
                f"**{template_col}** →",
                options,
                index=current_index,
                key=f"map_{template_col}"
            )
            mapping[template_col] = new_mapping if new_mapping != "-- Nicht zugeordnet --" else None

    # Pflichtfelder überprüfen
    st.subheader("🔍 Validierung")
    missing_fields = [f for f in template_config['required'] if f not in mapping.values()]
    if missing_fields:
        st.error(f"❌ Fehlende Pflichtfelder: {', '.join(missing_fields)}")
    else:
        st.success("✅ Alle Pflichtfelder sind zugeordnet")

    if stats['warnings']:
        with st.expander("⚠️ Warnungen"):
            for warning in stats['warnings']:
                st.warning(warning)

    # Daten transformieren
    result = pd.DataFrame(columns=template.columns)
    unmapped_data = pd.DataFrame()

    for  template_col, client_col, in mapping.items():
        if client_col:
            result[template_col] = client_data[client_col]
        else:
            unmapped_data[template_col] = None

    # Vorschau
    st.subheader("👀 Vorschau")
    tab1, tab2, tab3 = st.tabs(["Mapping-Daten", "Originaldaten", "Nicht zugeordnet"])

    with tab1:
        st.dataframe(result.head(), use_container_width=True)
        st.markdown(f"**Zeilen:** {len(result)} | **Spalten:** {len(result.columns)}")

    with tab2:
        st.dataframe(client_data.head(), use_container_width=True)
        st.markdown(f"**Zeilen:** {len(client_data)} | **Spalten:** {len(client_data.columns)}")

    with tab3:
        if not unmapped_data.empty:
            st.dataframe(unmapped_data.head(), use_container_width=True)
            st.markdown(f"**Nicht zugeordnete Spalten:** {len(unmapped_data.columns)}")
        else:
            st.info("Alle Spalten wurden erfolgreich zugeordnet")

    # Export
    st.subheader("📤 Export")
    output = io.BytesIO()

    can_export = len(missing_fields) == 0

    try:
        if can_export:
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                result.to_excel(writer, sheet_name="Mapped_Data", index=False)

                metadata = {
                    "Migration": {
                        "Datum": datetime.now().strftime('%Y-%m-%d %H:%M'),
                        "Template": template_name,
                        "Dateiname": uploaded_file.name,
                        "Trefferquote": f"{mapped_fields}/{total_fields}"
                    },
                    "Statistik": stats
                }

                pd.DataFrame.from_dict(metadata, orient='index').to_excel(writer, sheet_name="Metadata")

                mapping_df = pd.DataFrame({
                    "Quellspalte": list(mapping.keys()),
                    "Zielspalte": [v if v else "-- Nicht zugeordnet --" for v in mapping.values()],
                    "Status": ["Zugeordnet" if v else "Nicht zugeordnet" for v in mapping.values()]
                })
                mapping_df.to_excel(writer, sheet_name="Mapping", index=False)

                if not unmapped_data.empty:
                    unmapped_data.to_excel(writer, sheet_name="Nicht_zugeordnet", index=False)

            output.seek(0)

            st.download_button(
                label="📁 Gesamten Bericht herunterladen",
                data=output,
                file_name=f"migration_{template_name}_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        else:
            st.info("Export erst möglich, wenn alle Pflichtfelder zugeordnet sind.")

    except Exception as e:
        st.error(f"Fehler beim Export: {str(e)}")

# Startpunkt
if __name__ == "__main__":
    main()