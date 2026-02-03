# generator.py

import sys
import shutil
import webbrowser
import json
from pathlib import Path
from typing import Dict, List, Any

import pandas as pd

from config import (
    GROUP_STYLES, 
    DEFAULT_CARD_SIZE, 
    DEFAULT_SUMMARY_POS, 
    OUTPUT_HTML,
    LAYOUT_JSON,
    CSV_FILE,
    DEFAULT_SUMMARY_SIZE
)

from data_loader import try_load_csv, extract_years, get_seniority_style, parse_date, load_summary_data, load_server_layout
from html_generator import build_summary_html, build_html

def generate_layout_if_missing(roles: List[Dict]) -> None:
    """Creates layout.json if it doesn't exist."""
    layout_path = Path(LAYOUT_JSON)
    if layout_path.exists():
        return
    
    layout = {
        "roles": [{"role": r["role"], "company": r["company"], "lat": r["lat"], "lng": r["lng"], "size": r["size"]} for r in roles],
        "summaryPos": DEFAULT_SUMMARY_POS,
        "summarySize": DEFAULT_SUMMARY_SIZE
    }
    
    with layout_path.open("w", encoding="utf-8") as f:
        json.dump(layout, f, indent=2)
    print(f"💾 Created initial {LAYOUT_JSON}")

def generate(open_after: bool = False) -> None:
    """Main generation function: loads data, processes roles, generates HTML."""
    csv_path = Path(CSV_FILE)
    if not csv_path.exists():
        print(f"❌ Error: Data file not found at {csv_path}", file=sys.stderr)
        return

    # 1. Load and Prepare Data
    df = try_load_csv(csv_path)
    
    print(f"📊 Loaded {len(df)} rows from CSV")
    print(f"📅 Columns: {df.columns.tolist()}")
    
    # Debug: Show first few rows with dates
    print("\n📅 First 5 rows with dates:")
    for i, row in df.head().iterrows():
        print(f"  {row['Name']}: {row.get('Start', 'N/A')} to {row.get('End', 'N/A')}")
    
    # Add parsed dates for sorting
    df['ParsedStart'] = df['Start'].apply(parse_date)
    df['ParsedEnd'] = df['End'].apply(parse_date)
    
    # Debug: Show parsed dates
    print("\n📅 Parsed dates (first 5):")
    for i, row in df.head().iterrows():
        print(f"  {row['Name']}: {row['ParsedStart'].strftime('%Y-%m')} to {row['ParsedEnd'].strftime('%Y-%m')}")
    
    # Sort by Start date
    df = df.sort_values(by='ParsedStart')
    
    print("\n📅 Sorted order:")
    for i, row in df.head(10).iterrows():
        print(f"  {i+1}. {row['Name']} ({row['Start']})")
    
    server_layout = load_server_layout()
    roles = []

    # 2. Process Roles in chronological order
    for index, row_series in df.iterrows():
        row = row_series.to_dict()
        
        try:
            true_lat = float(row["Latitude"])
            true_lng = float(row["Longitude"])
        except (ValueError, KeyError) as e:
            print(f"❌ Error parsing Lat/Lng for role '{row.get('Name', 'Unknown')}'. Error: {e}", file=sys.stderr)
            continue
            
        lat, lng = true_lat, true_lng
        size = DEFAULT_CARD_SIZE

        # Determine Group and Style
        grp = str(row["Group"]).strip()
        style = GROUP_STYLES.get(grp, {"color": "#6c757d", "opaque": "rgba(108,117,125,0.15)"})
        
        # Get seniority style
        seniority = str(row.get("Seniority", "")).strip()
        seniority_style = get_seniority_style(seniority)

        # Check if we have saved layout for this role
        saved = next((r for r in server_layout.get("roles", []) if r["role"] == row["Name"] and r["company"] == row["Company"]), None)
        
        # Override lat/lng/size if saved layout exists
        if saved:
            lat = saved.get("lat", lat)
            lng = saved.get("lng", lng)
            size = saved.get("size", size)
            
        roles.append({
            "role": str(row["Name"]),
            "company": str(row["Company"]),
            "trueLat": true_lat,
            "trueLng": true_lng,
            "lat": lat,
            "lng": lng,
            "years": extract_years(row_series),  # Pass the row series
            "notes": str(row["Notes"]) if not pd.isna(row["Notes"]) else "",
            "group": grp,
            "style": style,
            "seniority": seniority,
            "seniorityStyle": seniority_style,
            "size": size
        })
    
    # Generate initial layout.json if missing
    generate_layout_if_missing(roles)
    
    # 3. Load Summary Data
    summary_rows = load_summary_data()
    summary_html = build_summary_html(summary_rows)
    
    # Summary position
    summary_pos = DEFAULT_SUMMARY_POS
    if "summaryPos" in server_layout:
        summary_pos.update(server_layout["summaryPos"])
    
    # 4. Generate Output
    html = build_html(roles, summary_html, summary_pos)
    output_path = Path(OUTPUT_HTML)
    output_path.write_text(html, encoding="utf-8")

    # Copy JavaScript file to output directory
    js_source = Path(__file__).parent / "static" / "career_map.js"
    js_dest = output_path.parent / "career_map.js"
    if js_source.exists():
        shutil.copy(js_source, js_dest)
    else:
        print(f"⚠️ Warning: {js_source} not found", file=sys.stderr)

    print(f"\n✅ Generated {OUTPUT_HTML} with {len(roles)} roles")
    print(f"🎯 First role: {roles[0]['role']} (Green border)")
    print(f"🎯 Last role: {roles[-1]['role']} (Red border)")
    print(f"📊 Seniority levels visualized with border thickness/color")
    print(f"💡 Drag cards to move, drag blue handle to resize")
    print(f"💾 Layout auto-saves to browser storage and {LAYOUT_JSON}")
    
    if open_after:
        webbrowser.open(f"file://{Path(OUTPUT_HTML).absolute()}")