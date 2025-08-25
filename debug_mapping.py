#!/usr/bin/env python3
"""
Debug script to troubleshoot mapping issues between required fields and template columns
"""

import pandas as pd
import json
from pathlib import Path

def debug_template_mapping():
    """Debug the template mapping logic"""
    
    # Load templates configuration
    try:
        with open('templates.json', 'r', encoding='utf-8') as f:
            templates_config = json.load(f)
        print("✅ Templates loaded successfully")
    except Exception as e:
        print(f"❌ Error loading templates: {e}")
        return
    
    # Check each template
    for template_name, template_config in templates_config['templates'].items():
        print(f"\n🔍 Checking template: {template_name}")
        print(f"   Description: {template_config.get('description', 'N/A')}")
        print(f"   Required fields: {template_config.get('required', [])}")
        print(f"   Template file: {template_config.get('file', 'N/A')}")
        
        # Check if template file exists
        template_path = Path(template_config.get('file', ''))
        if template_path.exists():
            try:
                # Load template Excel file
                template_df = pd.read_excel(template_path)
                print(f"   ✅ Template file loaded successfully")
                print(f"   Template columns: {list(template_df.columns)}")
                print(f"   Template shape: {template_df.shape}")
                
                # Check for mismatches between required fields and template columns
                required_fields = template_config.get('required', [])
                print(f"\n   📋 Required fields vs Template columns:")
                
                for req_field in required_fields:
                    exact_match = req_field in template_df.columns
                    similar_matches = [col for col in template_df.columns 
                                     if req_field.lower() in col.lower() or col.lower() in req_field.lower()]
                    
                    if exact_match:
                        print(f"      ✅ {req_field} → Exakt gefunden")
                    else:
                        print(f"      ❌ {req_field} → Nicht exakt gefunden")
                        if similar_matches:
                            print(f"         Ähnliche Spalten: {', '.join(similar_matches)}")
                        else:
                            print(f"         Keine ähnlichen Spalten gefunden")
                
                # Check for potential fuzzy matches
                print(f"\n   🔍 Potentielle Fuzzy-Matches:")
                for req_field in required_fields:
                    if req_field not in template_df.columns:
                        # Try to find similar columns
                        from difflib import get_close_matches
                        matches = get_close_matches(
                            req_field.lower(),
                            [col.lower() for col in template_df.columns],
                            n=3,
                            cutoff=0.6
                        )
                        if matches:
                            print(f"      {req_field} → {', '.join(matches)}")
                        else:
                            print(f"      {req_field} → Keine Fuzzy-Matches gefunden")
                
            except Exception as e:
                print(f"   ❌ Error loading template file: {e}")
        else:
            print(f"   ❌ Template file not found: {template_path}")

def debug_example_mapping():
    """Debug a specific example mapping scenario"""
    print("\n🔍 Debugging example mapping scenario")
    
    # Simulate the scenario from the user
    template_col = "Fahrgestell-Nr."
    client_cols = ["fahrgestellnummer", "fahrgestellnr", "vin", "chassis"]
    
    print(f"Template column: '{template_col}'")
    print(f"Client columns: {client_cols}")
    
    # Check exact matches
    exact_matches = [col for col in client_cols if col.lower() == template_col.lower()]
    print(f"Exact matches: {exact_matches}")
    
    # Check fuzzy matches
    from difflib import get_close_matches
    for cutoff in [0.6, 0.7, 0.8, 0.9]:
        matches = get_close_matches(template_col.lower(), [col.lower() for col in client_cols], n=3, cutoff=cutoff)
        print(f"Fuzzy matches (cutoff={cutoff}): {matches}")
    
    # Check partial matches
    partial_matches = [col for col in client_cols if template_col.lower() in col.lower() or col.lower() in template_col.lower()]
    print(f"Partial matches: {partial_matches}")

if __name__ == "__main__":
    print("🚗 Commfleet Data Migrator - Debug Script")
    print("=" * 50)
    
    debug_template_mapping()
    debug_example_mapping()
    
    print("\n" + "=" * 50)
    print("Debug completed!")
