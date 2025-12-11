#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""

The code produces an interactive career journey map that visually displays my career across global locations. 
Role Cards 
- wireframe style card 
- data loaded from map-data.csv 
- Role cards have 3 sections - banner, sub banner, achievements 
- Banner colors based on industry group 
- The banner includes the Role Name in white font and bold 
- sub banner includes Company name with an opaque background that pairs with the banner color and font is black 
- 2nd line of sub banners is Year Range in italics 
- achievements listed below in normal font with a white background 
- cards must be rendered directly as draggable markers (no popups), allowing me to reposition them manually. 
- Role cards are connected to their true geographic locations with solid anchor lines. 
- Role cards are also connected in chronological order with dotted lines. 
- Role cards are sizable so user can adjust their dimensions as needed (x and y scaling). 

A SUMMARY box is also included that lists key career highlights. 
The summary box is also draggable and sizable (x and y scaling). 
The summary box content is loaded from summary.csv 
The summary box uses column 1 as bold titles and column 2 as normal text. and joins them with a dash. 

The entire map layout (positions of cards and summary box) is saved to layout.json which overwrites on each run. 

If layout.json exists on startup, it is loaded to restore previous positions. 

"""

# External dependency: pandas
# Install with: pip install pandas

import argparse
import csv
import json
import re
import sys
import webbrowser
from pathlib import Path
from typing import Any, Dict, List, Tuple

import pandas as pd

# Configuration constants
CSV_FILE = "map-data.csv"
SUMMARY_CSV = "summary.csv"
OUTPUT_HTML = "career_map.html"
LAYOUT_JSON = "layout.json"

# Industry group styling
GROUP_STYLES = {
    "Finance": {"color": "#1f77b4", "opaque": "rgba(31,119,180,0.15)"},
    "Coal": {"color": "#2ca02c", "opaque": "rgba(44,160,44,0.15)"},
    "Gold": {"color": "#ff7f0e", "opaque": "rgba(255,127,14,0.15)"},
    "Shale Oil": {"color": "#d62728", "opaque": "rgba(214,39,40,0.15)"},
    "Power": {"color": "#9467bd", "opaque": "rgba(148,103,189,0.15)"},
    "Alumina": {"color": "#8c564b", "opaque": "rgba(140,86,75,0.15)"},
    "Copper": {"color": "#e377c2", "opaque": "rgba(227,119,194,0.15)"},
    "Consulting": {"color": "#17becf", "opaque": "rgba(23,190,207,0.15)"},
    "Technology": {"color": "#bcbd22", "opaque": "rgba(188,189,34,0.15)"},
}

def try_load_csv(path: Path) -> pd.DataFrame:
    """Attempts to load CSV with multiple encodings."""
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return pd.read_csv(path, encoding=enc)
        except Exception:
            continue
    raise RuntimeError(f"Failed to read CSV: {path}")

def extract_years(notes: Any) -> str:
    """Extracts year range from notes field."""
    if pd.isna(notes):
        return ""
    years = re.findall(r"\d{4}", str(notes))
    if len(years) >= 2:
        return f"{years[0]}-{years[1]}"
    elif len(years) == 1:
        return f"{years[0]}-Present"
    return ""

def load_summary(path: Path) -> List[Tuple[str, str]]:
    """Loads summary data from CSV."""
    rows = []
    if path.exists():
        with path.open("r", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            for row in reader:
                if not row:
                    continue
                k = row[0].strip()
                v = row[1].strip() if len(row) > 1 else ""
                if k:
                    rows.append((k, v))
    return rows

def build_summary_html(rows: List[Tuple[str, str]]) -> str:
    """Builds HTML for summary box."""
    if not rows:
        return "<i>No summary data</i>"
    return "<br><br>".join(f"<b>{k}</b> - {v}" for k, v in rows)

def build_html(roles_data: List[Dict], summary_html: str, summary_pos: Dict[str, float]) -> str:
    """Generates complete HTML with unlimited resize support."""
    roles_json = json.dumps(roles_data, ensure_ascii=False)
    summary_pos_json = json.dumps(summary_pos)
    
    return f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>Career Map</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet/dist/leaflet.js"></script>
<style>
html,body{{margin:0;padding:0;height:100%;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Oxygen,Ubuntu,Cantarell,sans-serif;}}
#map{{width:100%;height:100%;}}

.role-card, .summary-card{{
    position:relative;cursor:move;background:#fff;border:2px solid #e6e9ef;
    border-radius:8px;overflow:hidden;box-shadow:0 3px 12px rgba(0,0,0,0.15);
    display:flex;flex-direction:column;
}}

/* Reduced banner height */
.role-card .banner{{height:50px !important;}}

/* Reduced sub-banner height */
.role-card .sub-banner{{padding:6px !important;}}

.role-card .banner{{
    display:flex;align-items:center;justify-content:center;color:#fff;font-weight:700;
    font-size:14px;text-align:center;line-height:1.3;padding:0 12px;
}}

.role-card .sub-banner{{
    background:var(--opaque-color);border-bottom:1px solid #e6e9ef;
}}

.role-card .company{{font-weight:700;display:block;margin-bottom:2px;}}
.role-card .years{{font-style:italic;font-size:11px;display:block;}}
.role-card .achievements{{padding:12px;font-size:11px;line-height:1.5;flex-grow:1;}}

.summary-card .banner{{
    height:32px;background:#111827;color:#fff;display:flex;align-items:center;
    justify-content:space-between;padding:0 12px;font-weight:700;font-size:18px;
}}

.summary-card .content{{padding:12px;font-size:14px;line-height:1.5;flex-grow:1;}}

.resize-handle{{
    position:absolute;width:14px;height:14px;background:#007aff;border:2px solid #fff;
    border-radius:50%;z-index:1000;bottom:-7px;right:-7px;cursor:se-resize;
    box-shadow:0 2px 4px rgba(0,0,0,0.2);
}}

#toolbar{{
    position:absolute;top:10px;right:10px;z-index:1000;background:rgba(255,255,255,0.98);
    border:2px solid #e6e9ef;border-radius:8px;padding:12px;box-shadow:0 4px 16px rgba(0,0,0,0.1);
}}

.btn{{
    background:#007aff;color:#fff;border:none;padding:8px 14px;border-radius:6px;
    font-weight:600;cursor:pointer;font-size:12px;margin-left:8px;
}}

.btn:hover{{background:#0056cc;}}
.btn-secondary{{background:#6b7280;}}
.btn-secondary:hover{{background:#4b5563;}}
</style>
</head>
<body>
<div id="toolbar">
    <span style="font-weight:700;font-size:13px;">Career Map</span>
    <button id="resetBtn" class="btn btn-secondary">Reset Layout</button>
    <button id="saveBtn" class="btn">Save Layout</button>
</div>
<div id="map"></div>

<script>
const ROLES = {roles_json};
const SUMMARY_HTML = `{summary_html}`;
const SUMMARY_POS = {summary_pos_json};

const map = L.map('map', {{zoomControl:true}}).setView([20,0],2);
L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
    attribution:'© OpenStreetMap contributors',
    maxZoom:18
}}).addTo(map);

const markers = [];
let dottedLine = null;

function updateDottedLine() {{
    const coords = markers.map(m => m.getLatLng());
    if (dottedLine) map.removeLayer(dottedLine);
    if (coords.length > 1) {{
        dottedLine = L.polyline(coords, {{
            color:'#6b7280', weight:2, dashArray:'8,8', opacity:0.6
        }}).addTo(map);
    }}
}}

// Resize handler that reattaches after each resize
function attachResize(marker, cardId) {{
    function findAndBind() {{
        const card = document.getElementById(cardId);
        const handle = card?.querySelector('.resize-handle');
        
        if (!card || !handle) {{
            return setTimeout(findAndBind, 50);
        }}
        
        let isResizing = false;
        let startX = 0, startY = 0, startW = 0, startH = 0;
        
        // Remove any existing listeners to prevent duplicates
        const newHandle = handle.cloneNode(true);
        handle.parentNode.replaceChild(newHandle, handle);
        
        newHandle.addEventListener('mousedown', function(e) {{
            isResizing = true;
            startX = e.clientX;
            startY = e.clientY;
            startW = marker._size.w;
            startH = marker._size.h;
            e.stopPropagation();
            e.preventDefault();
            
            document.addEventListener('mousemove', onMove);
            document.addEventListener('mouseup', onUp);
        }});
        
        function onMove(e) {{
            if (!isResizing) return;
            const deltaX = e.clientX - startX;
            const deltaY = e.clientY - startY;
            
            const newW = Math.max(160, Math.min(600, startW + deltaX));
            const newH = Math.max(140, Math.min(600, startH + deltaY));
            
            marker._size = {{w: newW, h: newH}};
            card.style.width = newW + 'px';
            card.style.height = newH + 'px';
            
            // Recreate icon with new size
            marker.setIcon(L.divIcon({{
                html: card.outerHTML,
                className: "",
                iconSize: [newW, newH],
                iconAnchor: [newW/2, newH/2]
            }}));
            
            // Re-attach resize handler to new DOM element
            setTimeout(() => attachResize(marker, cardId), 0);
        }}
        
        function onUp() {{
            isResizing = false;
            document.removeEventListener('mousemove', onMove);
            document.removeEventListener('mouseup', onUp);
            saveLayout();
        }}
    }}
    
    findAndBind();
}}

function saveLayout() {{
    const layout = {{
        roles: ROLES.map((r, i) => {{
            const m = markers[i];
            const pos = m.getLatLng();
            return {{
                role: r.role,
                company: r.company,
                years: r.years,
                notes: r.notes,
                group: r.group,
                lat: pos.lat,
                lng: pos.lng,
                trueLat: m._trueLat,
                trueLng: m._trueLng,
                size: m._size
            }};
        }}),
        summaryPos: summaryMarker.getLatLng(),
        summarySize: summaryMarker._size
    }};
    localStorage.setItem('careerMapLayout', JSON.stringify(layout));
}}

// Create role markers
ROLES.forEach((role, i) => {{
    const size = role.size || {{w: 220, h: 180}};
    const cardId = 'role-card-' + i;
    
    const iconHTML = `
        <div class="role-card" id="${{cardId}}" style="width:${{size.w}}px;height:${{size.h}}px;">
            <div class="resize-handle"></div>
            <div class="banner" style="background:${{role.style.color}}">${{role.role}}</div>
            <div class="sub-banner" style="--opaque-color:${{role.style.opaque}}">
                <span class="company">${{role.company}}</span>
                <span class="years">${{role.years}}</span>
            </div>
            <div class="achievements">${{role.notes}}</div>
        </div>
    `;
    
    const marker = L.marker([role.lat, role.lng], {{
        icon: L.divIcon({{html: iconHTML, className: "", iconSize: [size.w, size.h], iconAnchor: [size.w/2, size.h/2]}}),
        draggable: true
    }}).addTo(map);
    
    marker._cardId = cardId;
    marker._trueLat = role.trueLat;
    marker._trueLng = role.trueLng;
    marker._size = {{w: size.w, h: size.h}};
    
    // Anchor line to true location
    marker._anchorLine = L.polyline([
        [marker._trueLat, marker._trueLng],
        [role.lat, role.lng]
    ], {{color: '#111827', weight: 2, opacity: 0.8}}).addTo(map);
    
    // True location marker
    L.circleMarker([marker._trueLat, marker._trueLng], {{
        radius: 4,
        color: '#111827',
        fillColor: '#111827',
        fillOpacity: 1,
        weight: 2,
        opacity: 0.8
    }}).addTo(map);
    
    // Drag behavior
    marker.on('drag', () => {{
        const pos = marker.getLatLng();
        marker._anchorLine.setLatLngs([[marker._trueLat, marker._trueLng], [pos.lat, pos.lng]]);
        updateDottedLine();
    }});
    
    marker.on('dragend', () => saveLayout());
    
    attachResize(marker, cardId);
    markers.push(marker);
}});

updateDottedLine();

// Highlight start and end points
if (markers.length > 0) {{
    const startMarker = markers[0];
    const endMarker = markers[markers.length - 1];
    
    L.marker([startMarker._trueLat, startMarker._trueLng], {{
        icon: L.divIcon({{
            html: '<div style="background-color: #28a745; border-radius: 50%; width: 16px; height: 16px; text-align: center; line-height: 16px; color: white; font-weight: bold;">Start</div>',
            className: '',
            iconSize: [16, 16],
            iconAnchor: [8, 8]
        }}),
        draggable: false
    }}).addTo(map);
    
    L.marker([endMarker._trueLat, endMarker._trueLng], {{
        icon: L.divIcon({{
            html: '<div style="background-color: #dc3545; border-radius: 50%; width: 16px; height: 16px; text-align: center; line-height: 16px; color: white; font-weight: bold;">End</div>',
            className: '',
            iconSize: [16, 16],
            iconAnchor: [8, 8]
        }}),
        draggable: false
    }}).addTo(map);
}}

// Summary Box
const summarySize = {{w: 300, h: 240}};
const summaryCardId = 'summary-card';

const summaryIconHTML = `
    <div class="summary-card" id="${{summaryCardId}}" style="width:${{summarySize.w}}px;height:${{summarySize.h}}px;">
        <div class="resize-handle"></div>
        <div class="banner">Professional Summary</div>
        <div class="content">${{SUMMARY_HTML}}</div>
    </div>
`;

const summaryIcon = L.divIcon({{html: summaryIconHTML, className: "", iconSize: [summarySize.w, summarySize.h], iconAnchor: [summarySize.w/2, summarySize.h/2]}});
const summaryMarker = L.marker([SUMMARY_POS.lat, SUMMARY_POS.lng], {{
    icon: summaryIcon,
    draggable: true
}}).addTo(map);

summaryMarker._cardId = summaryCardId;
summaryMarker._size = {{w: summarySize.w, h: summarySize.h}};

attachResize(summaryMarker, summaryCardId);
summaryMarker.on('dragend', () => saveLayout());

// Load saved layout from browser storage
window.addEventListener('DOMContentLoaded', () => {{
    const saved = localStorage.getItem('careerMapLayout');
    if (!saved) return;
    
    try {{
        const layout = JSON.parse(saved);
        layout.roles.forEach((savedRole, i) => {{
            if (markers[i]) {{
                markers[i].setLatLng([savedRole.lat, savedRole.lng]);
                if (savedRole.size) {{
                    markers[i]._size = savedRole.size;
                }}
            }}
        }});
        
        if (layout.summaryPos) {{
            summaryMarker.setLatLng([layout.summaryPos.lat, layout.summaryPos.lng]);
        }}
        if (layout.summarySize) {{
            summaryMarker._size = layout.summarySize;
        }}
        
        updateDottedLine();
    }} catch (e) {{
        console.error('Failed to restore layout:', e);
        localStorage.removeItem('careerMapLayout');
    }}
}});

// Reset button
document.getElementById('resetBtn').addEventListener('click', () => {{
    if (confirm('Reset all positions to geographic defaults?')) {{
        localStorage.removeItem('careerMapLayout');
        location.reload();
    }}
}});

// Save button
document.getElementById('saveBtn').addEventListener('click', () => {{
    const layout = localStorage.getItem('careerMapLayout');
    if (!layout) {{
        alert('No layout changes to save yet. Move or resize items first.');
        return;
    }}
    
    const blob = new Blob([layout], {{type: 'application/json'}});
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = '{LAYOUT_JSON}';
    a.click();
    URL.revokeObjectURL(url);
    alert('Layout saved to {LAYOUT_JSON}');
}});
</script>
</body>
</html>"""

def generate_layout_if_missing(roles: List[Dict]) -> None:
    """Creates layout.json if it doesn't exist."""
    if Path(LAYOUT_JSON).exists():
        return
    
    layout = {
        "roles": [{"role": r["role"], "company": r["company"], "lat": r["lat"], "lng": r["lng"], "size": r["size"]} for r in roles],
        "summaryPos": {"lat": 35.0, "lng": 10.0},
        "summarySize": {"w": 300, "h": 240}
    }
    
    with open(LAYOUT_JSON, "w", encoding="utf-8") as f:
        json.dump(layout, f, indent=2)
    print(f"💾 Created initial {LAYOUT_JSON}")

def generate(open_after: bool = False) -> None:
    """Main generation function."""
    csv_path = Path(CSV_FILE)
    if not csv_path.exists():
        raise FileNotFoundError(f"Required CSV not found: {CSV_FILE}")
    
    df = try_load_csv(csv_path)
    
    # Ensure required columns exist
    for col in ["Name", "Tags", "Latitude", "Longitude", "Group", "Notes"]:
        if col not in df.columns:
            df[col] = ""
    
    # Convert coordinates to numeric
    df["Latitude"] = pd.to_numeric(df["Latitude"], errors="coerce")
    df["Longitude"] = pd.to_numeric(df["Longitude"], errors="coerce")
    df = df.dropna(subset=["Latitude", "Longitude"])
    
    if df.empty:
        raise ValueError("CSV has no valid coordinate rows")
    
    # Load server-side layout
    server_layout = {}
    if Path(LAYOUT_JSON).exists():
        try:
            server_layout = json.loads(Path(LAYOUT_JSON).read_text(encoding="utf-8"))
        except Exception:
            server_layout = {}
    
    # Prepare roles data
    roles = []
    for _, row in df.iterrows():
        grp = str(row.get("Group", "Technology")).strip()
        style = GROUP_STYLES.get(grp, GROUP_STYLES["Technology"])
        true_lat, true_lng = float(row["Latitude"]), float(row["Longitude"])
        
        # Defaults
        lat, lng = true_lat + 0.5, true_lng
        size = {"w": 220, "h": 180}
        
        # Override with saved layout if exists
        if "roles" in server_layout:
            for saved in server_layout["roles"]:
                if saved.get("role") == row["Name"] and saved.get("company") == row["Tags"]:
                    lat = saved.get("lat", lat)
                    lng = saved.get("lng", lng)
                    size = saved.get("size", size)
                    break
        
        roles.append({
            "role": str(row["Name"]),
            "company": str(row["Tags"]),
            "trueLat": true_lat,
            "trueLng": true_lng,
            "lat": lat,
            "lng": lng,
            "years": extract_years(row["Notes"]),
            "notes": str(row["Notes"]) if not pd.isna(row["Notes"]) else "",
            "group": grp,
            "style": style,
            "size": size
        })
    
    # Generate initial layout.json if missing
    generate_layout_if_missing(roles)
    
    # Load summary
    summary_rows = load_summary(Path(SUMMARY_CSV))
    summary_html = build_summary_html(summary_rows)
    
    # Summary position
    summary_pos = {"lat": 35.0, "lng": 10.0}
    if "summaryPos" in server_layout:
        summary_pos.update(server_layout["summaryPos"])
    
    # Generate HTML
    html = build_html(roles, summary_html, summary_pos)
    Path(OUTPUT_HTML).write_text(html, encoding="utf-8")
    
    print(f"✅ Generated {OUTPUT_HTML} with {len(roles)} roles")
    print(f"💡 Drag cards to move, drag blue handle to resize (unlimited times)")
    print(f"💾 Layout auto-saves to browser storage and {LAYOUT_JSON}")
    
    if open_after:
        webbrowser.open(f"file://{Path(OUTPUT_HTML).absolute()}")

def main() -> None:
    parser = argparse.ArgumentParser(description="Generate interactive Career Map")
    parser.add_argument("--open", action="store_true", help="Open in browser after generation")
    args = parser.parse_args()
    
    try:
        generate(open_after=args.open)
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()