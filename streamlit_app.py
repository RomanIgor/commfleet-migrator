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

# Page configuration
st.set_page_config(
    page_title="Commfleet Data Migrator Pro",
    layout="wide",
    page_icon="🚗",
    initial_sidebar_state="expanded"
)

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

# Sidebar guide component
def render_sidebar_guide():
    st.sidebar.markdown("## 📚 Migrations-Guide")
    
    with st.sidebar.expander("🚀 Schnellstart", expanded=False):
        st.markdown("""
        1. **Template auswählen** - Wähle das passende Template
        2. **Datei hochladen** - Lade deine Kundendatei hoch
        3. **Mapping prüfen** - Überprüfe die automatische Zuordnung
        4. **Anpassen** - Passe Zuordnungen bei Bedarf an
        5. **Export** - Lade das Ergebnis herunter
        """)
    
    with st.sidebar.expander("⚙️ Einstellungen", expanded=False):
        st.markdown("""
        - **Fuzzy-Match Sensitivität**: Kontrolliert die Ähnlichkeitsschwelle
        - **Nur Unzugeordnete**: Zeigt nur nicht zugeordnete Spalten
        - **Fortschritt**: Verfolge den Mapping-Status
        """)
    
    with st.sidebar.expander("❓ Hilfe", expanded=False):
        st.markdown("""
        - **Exakte Matches**: Spalten mit identischen Namen
        - **Fuzzy Matches**: Ähnliche Spaltennamen
        - **Pflichtfelder**: Müssen zwingend zugeordnet werden
        - **Metadaten**: Enthalten Mapping-Informationen
        """)

# Login-Formular mit verbesserter UX
def login_form():
    st.markdown("""
    <div style="text-align: center; padding: 2rem;">
        <h1>🚗 Commfleet Data Migrator Pro</h1>
        <p style="font-size: 1.2rem; color: #666;">Professionelle Datenmigration für Commfleet</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Center the login form
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### 🔐 Anmeldung")
        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("👤 Benutzername", placeholder="Benutzername eingeben")
            password = st.text_input("🔒 Passwort", type="password", placeholder="Passwort eingeben")
            
            col_a, col_b, col_c = st.columns([1, 2, 1])
            with col_b:
                submitted = st.form_submit_button("🚀 Anmelden", use_container_width=True)
            
            if submitted:
                if username and password:
                    if validate_user(username, password):
                        st.session_state.logged_in = True
                        st.session_state.username = username
                        st.success("✅ Anmeldung erfolgreich!")
                        st.rerun()
                    else:
                        st.error("❌ Benutzername oder Passwort ist falsch")
                else:
                    st.warning("⚠️ Bitte fülle alle Felder aus")

# Empty state component
def render_empty_state():
    st.markdown("""
    <div style="text-align: center; padding: 3rem;">
        <h2>📁 Keine Datei hochgeladen</h2>
        <p style="font-size: 1.1rem; color: #666;">
            Lade eine Kundendatei hoch, um mit der Migration zu beginnen
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Show template info
    if 'selected_template' in st.session_state:
        template_config = st.session_state.get('template_config', {})
        if template_config:
            st.info(f"📋 Ausgewähltes Template: **{st.session_state.selected_template}**")
            st.markdown(f"**Beschreibung:** {template_config.get('description', 'Keine Beschreibung verfügbar')}")
            st.markdown(f"**Pflichtfelder:** {', '.join(template_config.get('required', []))}")

# Progress tracking component
def render_mapping_progress(mapping, template_config):
    st.subheader("📊 Mapping-Fortschritt")
    
    total_fields = len(mapping)
    mapped_fields = sum(1 for v in mapping.values() if v is not None)
    required_fields = len(template_config.get('required', []))
    # Check if required template columns are mapped (have a value)
    mapped_required = sum(1 for field in template_config.get('required', []) 
                          if field in mapping and mapping[field] is not None)
    
    # Progress bar
    progress = mapped_fields / total_fields if total_fields > 0 else 0
    st.progress(progress, text=f"Fortschritt: {mapped_fields}/{total_fields} Spalten zugeordnet")
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Gesamt", total_fields)
    col2.metric("Zugeordnet", mapped_fields, f"+{mapped_fields - (total_fields - mapped_fields)}")
    col3.metric("Pflichtfelder", f"{mapped_required}/{required_fields}")
    col4.metric("Vollständigkeit", f"{progress:.1%}")
    
    # Status indicators
    if mapped_required == required_fields:
        st.success("✅ Alle Pflichtfelder sind zugeordnet")
    else:
        st.warning(f"⚠️ {required_fields - mapped_required} Pflichtfelder fehlen noch")

# Hauptfunktion der Anwendung
def main():
    # Login-Zustand verwalten
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False

    if not st.session_state.logged_in:
        login_form()
        return

    # Main app header
    st.title("🔁 Commfleet Data Migrator")
    
    # Sidebar Navigation
    st.sidebar.success(f"👋 Willkommen, {st.session_state.username}!")
    
    # Render sidebar guide
    render_sidebar_guide()
    
    is_admin = get_user_role(st.session_state.username) == "admin"
    page = st.sidebar.radio(
        "Navigation",
        ["Migration", "Benutzerverwaltung"] if is_admin else ["Migration"]
    )

    if st.sidebar.button("🔓 Abmelden", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()

    # Template selection
    TEMPLATES = load_templates()
    if not TEMPLATES:
        st.error("❌ Templates konnten nicht geladen werden")
        st.stop()

    with st.sidebar:
        st.markdown("---")
        st.markdown("### 📋 Template-Auswahl")
        
        # Logo display with fallback
        if Path("logo.svg").exists():
            st.image("logo.svg", width=200)
        elif Path("logo.png").exists():
            st.image("logo.png", width=200)
        else:
            st.markdown("🚗 **Commfleet**")
        
        selected_template = st.selectbox(
            "Template auswählen",
            options=list(TEMPLATES.keys()),
            format_func=lambda x: f"{x} - {TEMPLATES[x].get('description', '')}",
            key="template_selector"
        )
        
        # Store selected template in session state
        st.session_state.selected_template = selected_template
        st.session_state.template_config = TEMPLATES[selected_template]
        
        st.markdown("---")
        st.markdown(f"**📋 Pflichtfelder:**")
        for field in TEMPLATES[selected_template]['required']:
            st.markdown(f"- {field}")
        
        # Fuzzy match sensitivity control
        st.markdown("---")
        st.markdown("### ⚙️ Fuzzy-Match Einstellungen")
        fuzzy_sensitivity = st.slider(
            "Ähnlichkeitsschwelle",
            min_value=0.1,
            max_value=1.0,
            value=0.6,
            step=0.1,
            help="Höhere Werte = strengere Übereinstimmung"
        )
        st.session_state.fuzzy_sensitivity = fuzzy_sensitivity

    # File upload with better UX
    st.markdown("### 📁 Kundendatei hochladen")
    uploaded_file = st.file_uploader(
        "Wähle eine Excel- oder CSV-Datei aus",
        type=["xlsx", "csv"],
        help="Unterstützte Formate: .xlsx, .csv"
    )

    if not uploaded_file:
        render_empty_state()
        return

    # Process migration
    try:
        process_migration(uploaded_file, TEMPLATES[selected_template], selected_template)
    except Exception as e:
        st.error(f"❌ Ein Fehler ist aufgetreten: {str(e)}")
        with st.expander("🔍 Fehlerdetails"):
            st.code(traceback.format_exc())

# Migrationsverarbeitung mit verbesserter UX
def process_migration(uploaded_file, template_config, template_name):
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
        st.error(f"❌ Fehler beim Laden der Dateien: {str(e)}")
        return

    # Automatisches Mapping mit konfigurierbarer Sensitivität
    st.subheader("🔍 Automatische Spaltenzuordnung")
    
    mapping = {}
    stats = {
        'exact_matches': 0,
        'fuzzy_matches': 0,
        'no_matches': 0,
        'warnings': []
    }

    fuzzy_sensitivity = st.session_state.get('fuzzy_sensitivity', 0.6)
    
    # Progress indicator for mapping
    mapping_progress = st.progress(0, text="Mapping läuft...")
    
    for i, template_col in enumerate(template.columns):
        try:
            # Normalize column names for comparison
            template_col_normalized = str(template_col).strip().lower()
            
            # Check for exact matches (case-insensitive)
            exact_match = [c_col for c_col in client_data.columns
                           if str(c_col).strip().lower() == template_col_normalized]

            if exact_match:
                mapping[template_col] = exact_match[0]
                stats['exact_matches'] += 1
            else:
                # Use fuzzy sensitivity from session state
                client_cols_normalized = [str(col).strip() for col in client_data.columns]
                matches = get_close_matches(
                    template_col_normalized,
                    client_cols_normalized,
                    n=1,
                    cutoff=fuzzy_sensitivity
                )
                if matches:
                    # Find the original client column name that matches the normalized version
                    matched_client_col = None
                    for client_col in client_data.columns:
                        if str(client_col).strip().lower() == matches[0]:
                            matched_client_col = client_col
                            break
                    
                    if matched_client_col:
                        mapping[template_col] = matched_client_col
                        stats['fuzzy_matches'] += 1
                        stats['warnings'].append(f"Fuzzy-Match: {template_col} → {matched_client_col}")
                    else:
                        mapping[template_col] = None
                        stats['no_matches'] += 1
                else:
                    mapping[template_col] = None
                    stats['no_matches'] += 1
            
            # Update progress
            mapping_progress.progress((i + 1) / len(template.columns), 
                                    text=f"Mapping läuft... {i + 1}/{len(template.columns)}")
            
        except Exception as e:
            stats['warnings'].append(f"Fehler beim Mapping {template_col}: {str(e)}")
            mapping[template_col] = None
    
    mapping_progress.empty()

    # Debug: Show final mapping
    with st.expander("🔍 Mapping-Debug", expanded=False):
        st.markdown("**Finales Mapping nach automatischer Zuordnung:**")
        for template_col, client_col in mapping.items():
            status = "✅" if client_col else "❌"
            st.markdown(f"- {status} **{template_col}** → {client_col if client_col else 'Nicht zugeordnet'}")
        
        st.markdown(f"**Fuzzy-Sensitivität:** {fuzzy_sensitivity}")
        st.markdown(f"**Template-Spalten:** {list(template.columns)}")
        st.markdown(f"**Client-Spalten:** {list(client_data.columns)}")
        st.markdown(f"**Pflichtfelder aus Config:** {template_config.get('required', [])}")
        
        # Check for exact matches between required fields and template columns
        st.markdown("**Übereinstimmung Pflichtfelder ↔ Template-Spalten:**")
        for req_field in template_config.get('required', []):
            exact_match = req_field in template.columns
            similar_matches = [col for col in template.columns if req_field.lower() in col.lower() or col.lower() in req_field.lower()]
            st.markdown(f"- **{req_field}**: {'✅ Exakt' if exact_match else '❌ Nicht exakt'}")
            if similar_matches:
                st.markdown(f"  - Ähnliche: {', '.join(similar_matches)}")

    # Show mapping progress
    render_mapping_progress(mapping, template_config)

    # Statistik anzeigen
    st.subheader("📊 Mapping-Statistik")
    cols = st.columns(4)
    cols[0].metric("Exakte Übereinstimmungen", stats['exact_matches'], 
                   delta=f"+{stats['exact_matches']}", delta_color="normal")
    cols[1].metric("Fuzzy Matches", stats['fuzzy_matches'], 
                   delta=f"+{stats['fuzzy_matches']}", delta_color="normal")
    cols[2].metric("Nicht zugeordnet", stats['no_matches'], 
                   delta=f"-{stats['no_matches']}", delta_color="inverse")
    cols[3].metric("Trefferquote", f"{stats['exact_matches'] + stats['fuzzy_matches']}/{len(template.columns)}")

    # Manuelle Anpassung mit verbesserter UX
    st.subheader("🔧 Zuordnung anpassen")
    
    # Toggle for showing only unmapped fields
    show_unmapped_only = st.checkbox(
        "Nur unzugeordnete Spalten anzeigen", 
        value=False,
        help="Zeigt nur Spalten an, die noch nicht zugeordnet wurden"
    )
    
    with st.expander("🔧 Zuordnung anpassen", expanded=True):
        fields_to_show = [col for col in template.columns 
                         if not show_unmapped_only or mapping.get(col) is None]
        
        if not fields_to_show:
            st.success("🎉 Alle Spalten sind erfolgreich zugeordnet!")
        else:
            for template_col in fields_to_show:
                client_col = mapping.get(template_col)
                options = ["-- Nicht zugeordnet --"] + list(client_data.columns)
                current_index = options.index(client_col) if client_col in options else 0
                
                # Color coding for mapping status
                if client_col:
                    status_icon = "✅"
                    status_color = "success"
                else:
                    status_icon = "❌"
                    status_color = "error"
                
                col1, col2 = st.columns([1, 3])
                with col1:
                    st.markdown(f"{status_icon} **{template_col}**")
                with col2:
                    new_mapping = st.selectbox(
                        f"→",
                        options,
                        index=current_index,
                        key=f"map_{template_col}",
                        label_visibility="collapsed"
                    )
                    mapping[template_col] = new_mapping if new_mapping != "-- Nicht zugeordnet --" else None

    # Debug: Show mapping after manual adjustments
    with st.expander("🔍 Mapping nach manuellen Anpassungen", expanded=False):
        st.markdown("**Mapping nach manuellen Anpassungen:**")
        for template_col, client_col in mapping.items():
            status = "✅" if client_col else "❌"
            st.markdown(f"- {status} **{template_col}** → {client_col if client_col else 'Nicht zugeordnet'}")
        
        st.markdown("**Pflichtfelder Status:**")
        for req_field in template_config['required']:
            if req_field in mapping:
                status = "✅" if mapping[req_field] is not None else "❌"
                mapped_to = f" → {mapping[req_field]}" if mapping[req_field] is not None else ""
                st.markdown(f"- {status} **{req_field}**{mapped_to}")
            else:
                st.markdown(f"- ❌ **{req_field}** (nicht im Mapping gefunden)")

    # Pflichtfelder überprüfen
    st.subheader("🔍 Validierung")
    
    # Debug information for validation
    with st.expander("🔍 Validierungsdetails", expanded=False):
        st.markdown("**Template-Pflichtfelder:**")
        for req_field in template_config['required']:
            mapping_status = "✅ Zugeordnet" if req_field in mapping and mapping[req_field] is not None else "❌ Nicht zugeordnet"
            mapped_to = f" → {mapping.get(req_field, 'N/A')}" if req_field in mapping and mapping[req_field] is not None else ""
            st.markdown(f"- **{req_field}**: {mapping_status}{mapped_to}")
        
        st.markdown("**Vollständiges Mapping:**")
        for template_col, client_col in mapping.items():
            status = "✅" if client_col else "❌"
            st.markdown(f"- {status} **{template_col}** → {client_col if client_col else 'Nicht zugeordnet'}")
    
    # Check if required template columns are mapped (have a value)
    missing_fields = [f for f in template_config['required'] if f not in mapping or mapping[f] is None]
    
    # Check for mismatches between required fields and template columns
    missing_in_template = [f for f in template_config['required'] if f not in template.columns]
    if missing_in_template:
        st.error(f"❌ Konfigurationsfehler: Pflichtfelder nicht in Template gefunden: {', '.join(missing_in_template)}")
        st.warning("⚠️ Bitte überprüfen Sie die templates.json Konfiguration")
    
    if missing_fields:
        st.error(f"❌ Fehlende Pflichtfelder: {', '.join(missing_fields)}")
        st.warning("⚠️ Export ist erst verfügbar, wenn alle Pflichtfelder zugeordnet sind")
    else:
        st.success("✅ Alle Pflichtfelder sind zugeordnet")

    if stats['warnings']:
        with st.expander("⚠️ Warnungen", expanded=False):
            for warning in stats['warnings']:
                st.warning(warning)

    # Daten transformieren
    st.subheader("🔄 Datenverarbeitung")
    result = pd.DataFrame(columns=template.columns)
    unmapped_data = pd.DataFrame()

    for template_col, client_col in mapping.items():
        if client_col:
            result[template_col] = client_data[client_col]
        else:
            unmapped_data[template_col] = None

    # Vorschau mit verbesserter Darstellung
    st.subheader("👀 Vorschau")
    tab1, tab2, tab3 = st.tabs(["📊 Mapping-Daten", "📁 Originaldaten", "❌ Nicht zugeordnet"])

    with tab1:
        if not result.empty:
            st.dataframe(result.head(), use_container_width=True)
            st.markdown(f"**📈 Zeilen:** {len(result)} | **📋 Spalten:** {len(result.columns)}")
        else:
            st.info("Keine Daten zum Anzeigen verfügbar")

    with tab2:
        st.dataframe(client_data.head(), use_container_width=True)
        st.markdown(f"**📈 Zeilen:** {len(client_data)} | **📋 Spalten:** {len(client_data.columns)}")

    with tab3:
        if not unmapped_data.empty:
            st.dataframe(unmapped_data.head(), use_container_width=True)
            st.markdown(f"**❌ Nicht zugeordnete Spalten:** {len(unmapped_data.columns)}")
        else:
            st.success("🎉 Alle Spalten wurden erfolgreich zugeordnet!")

    # Export nur wenn alle Pflichtfelder zugeordnet sind
    if not missing_fields:
        st.subheader("📤 Export")
        
        # Export options
        col1, col2 = st.columns(2)
        with col1:
            include_metadata = st.checkbox("Metadaten einschließen", value=True)
        with col2:
            include_mapping = st.checkbox("Mapping-Übersicht einschließen", value=True)
        
        output = io.BytesIO()

        try:
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                result.to_excel(writer, sheet_name="Mapped_Data", index=False)

                if include_metadata:
                    metadata = {
                        "Migration": {
                            "Datum": datetime.now().strftime('%Y-%m-%d %H:%M'),
                            "Template": template_name,
                            "Dateiname": uploaded_file.name,
                            "Trefferquote": f"{len(result.columns)}/{len(client_data.columns)}",
                            "Benutzer": st.session_state.username
                        },
                        "Statistik": stats,
                        "Einstellungen": {
                            "Fuzzy_Sensitivität": fuzzy_sensitivity
                        }
                    }
                    pd.DataFrame.from_dict(metadata, orient='index').to_excel(writer, sheet_name="Metadata")

                if include_mapping:
                    mapping_df = pd.DataFrame({
                        "Quellspalte": mapping.keys(),
                        "Zielspalte": [v if v else "-- Nicht zugeordnet --" for v in mapping.values()],
                        "Status": ["Zugeordnet" if v else "Nicht zugeordnet" for v in mapping.values()],
                        "Typ": ["Exakt" if col in [mapping.get(k) for k in mapping.keys() if mapping.get(k) == col] 
                               else "Fuzzy" if col in [mapping.get(k) for k in mapping.keys() if mapping.get(k) == col] 
                               else "Manuell" for col in mapping.values()]
                    })
                    mapping_df.to_excel(writer, sheet_name="Mapping", index=False)

                if not unmapped_data.empty:
                    unmapped_data.to_excel(writer, sheet_name="Nicht_zugeordnet", index=False)

            output.seek(0)

            st.success("✅ Export erfolgreich vorbereitet!")
            
            col1, col2 = st.columns([2, 1])
            with col1:
                st.download_button(
                    label="📁 Gesamten Bericht herunterladen",
                    data=output,
                    file_name=f"migration_{template_name}_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
            with col2:
                st.info(f"📊 {len(result)} Zeilen, {len(result.columns)} Spalten")
                
        except Exception as e:
            st.error(f"❌ Fehler beim Export: {str(e)}")
            with st.expander("🔍 Fehlerdetails"):
                st.code(traceback.format_exc())
    else:
        st.warning("⚠️ Export ist erst verfügbar, wenn alle Pflichtfelder zugeordnet sind")

# Startpunkt
if __name__ == "__main__":
    main()