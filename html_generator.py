# html_generator.py - WITH PROPER RESIZE FUNCTIONALITY
import json
from typing import List, Tuple, Dict

from config import (
    LAYOUT_JSON, 
    FIRST_ROLE_ICON, 
    LAST_ROLE_ICON,
    CARD_STYLE,
    SUMMARY_STYLE,
    TOOLBAR_STYLE,
    BUTTON_STYLE,
    RESIZE_HANDLE_STYLE,
    LEGEND_STYLE,
    PATH_STYLE,
    ARROW_STYLE,
    ANCHOR_LINE_STYLE,
    TRUE_MARKER_STYLE,
    LEGEND_ITEMS,
    BANNER_STYLE,
    SUB_BANNER_STYLE,
    COMPANY_STYLE,
    DATE_SENIORITY_STYLE,
    ACHIEVEMENTS_STYLE,
    ICON_STYLE
)

def build_summary_html(rows: List[Tuple[str, str]]) -> str:
    """Builds HTML content for the summary box."""
    if not rows:
        return "<i>No summary data</i>"
    return "<br><br>".join(f"<b>{k}</b> - {v}" for k, v in rows)

def build_legend_html() -> str:
    """Builds legend HTML from config."""
    legend_items_html = []
    for item_id, item_style, item_label in LEGEND_ITEMS:
        if "border:" in item_style:
            legend_items_html.append(f'''
            <div class="legend-item">
                <div class="legend-border" style="{item_style}"></div>
                <span>{item_label}</span>
            </div>''')
        else:
            legend_items_html.append(f'''
            <div class="legend-item">
                <div class="legend-icon">{item_style}</div>
                <span>{item_label}</span>
            </div>''')
    
    return "\n".join(legend_items_html)

def build_html(roles_data: List[Dict], summary_html: str, summary_pos: Dict[str, float]) -> str:
    """
    Generates the complete interactive HTML/JavaScript map.
    """
    roles_json = json.dumps(roles_data, ensure_ascii=False)
    summary_pos_json = json.dumps(summary_pos)
    
    # Build legend HTML from config
    legend_html = build_legend_html()
    
    # Build CSS from config
    css = f"""
    html,body{{margin:0;padding:0;height:100%;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Oxygen,Ubuntu,Cantarell,sans-serif;}}
    #map{{width:100%;height:100%;}}

    .role-card, .summary-card{{
        position:relative;cursor:move;background:{CARD_STYLE['background']};
        border-radius:{CARD_STYLE['border_radius']};overflow:hidden;
        display:flex;flex-direction:column;
    }}

    .role-card {{
        border: var(--border-width, {CARD_STYLE['default_border_width']}) solid var(--border-color, {CARD_STYLE['default_border_color']});
        box-shadow: var(--shadow, {CARD_STYLE['default_shadow']});
    }}

    .role-card.first-role .banner::before {{
        content: "{ICON_STYLE['first_role_icon']} ";
        font-size: {ICON_STYLE['icon_size']};
        margin-right: {ICON_STYLE['icon_margin']};
    }}

    .role-card.last-role .banner::after {{
        content: " {ICON_STYLE['last_role_icon']}";
        font-size: {ICON_STYLE['icon_size']};
        margin-left: {ICON_STYLE['icon_margin']};
    }}

    .role-card .banner{{height:{CARD_STYLE['banner_height']} !important;}}

    .role-card .sub-banner{{
        padding: {CARD_STYLE['sub_banner_padding']} !important;
        min-height: {CARD_STYLE['sub_banner_min_height']};
        display: flex;
        flex-direction: column;
        justify-content: center;
    }}

    .role-card .banner{{
        display:flex;align-items:center;justify-content:center;color:#fff;
        font-weight:{BANNER_STYLE['font_weight']};
        font-size:{BANNER_STYLE['font_size']};
        text-align:{BANNER_STYLE['text_align']};
        line-height:{BANNER_STYLE['line_height']};
        padding:{BANNER_STYLE['padding']};
    }}

    .role-card .sub-banner{{
        background:var(--opaque-color);border-bottom:{SUB_BANNER_STYLE['border_bottom']};
    }}

    .role-card .company{{
        font-weight:{COMPANY_STYLE['font_weight']};
        display:block;
        font-size:{COMPANY_STYLE['font_size']};
        line-height:{COMPANY_STYLE['line_height']};
        margin-bottom: {COMPANY_STYLE['margin_bottom']};
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}

    .role-card .date-seniority-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        width: 100%;
        font-size: {DATE_SENIORITY_STYLE['font_size']};
    }}

    .role-card .years{{
        font-style:{DATE_SENIORITY_STYLE['years_font_style']};
        color: {DATE_SENIORITY_STYLE['years_color']};
    }}

    .role-card .seniority{{
        display:inline-block;
        background: {DATE_SENIORITY_STYLE['seniority_background']};
        padding: {DATE_SENIORITY_STYLE['seniority_padding']};
        border-radius: {DATE_SENIORITY_STYLE['seniority_border_radius']};
        font-weight: {DATE_SENIORITY_STYLE['seniority_font_weight']};
        color: {DATE_SENIORITY_STYLE['seniority_color']};
        white-space: nowrap;
        font-size: {CARD_STYLE['seniority_font_size']};
    }}

    .role-card .achievements{{
        padding:{ACHIEVEMENTS_STYLE['padding']};
        font-size:{ACHIEVEMENTS_STYLE['font_size']};
        line-height:{ACHIEVEMENTS_STYLE['line_height']};
        flex-grow:1;
    }}

    .summary-card .banner{{
        height:{SUMMARY_STYLE['banner_height']};
        background:{SUMMARY_STYLE['banner_color']};
        color:#fff;
        display:flex;
        align-items:center;
        justify-content:space-between;
        padding:0 12px;
        font-weight:700;
        font-size:{SUMMARY_STYLE['banner_font_size']};
    }}

    .summary-card .content{{
        padding:{SUMMARY_STYLE['content_padding']};
        font-size:{SUMMARY_STYLE['content_font_size']};
        line-height:1.5;
        flex-grow:1;
    }}

    .resize-handle{{
        position:absolute;
        width:{RESIZE_HANDLE_STYLE['size']};
        height:{RESIZE_HANDLE_STYLE['size']};
        background:{RESIZE_HANDLE_STYLE['background']};
        border:{RESIZE_HANDLE_STYLE['border_width']} solid {RESIZE_HANDLE_STYLE['border_color']};
        border-radius:{RESIZE_HANDLE_STYLE['border_radius']};
        z-index:1000;
        bottom:-7px;
        right:-7px;
        cursor:se-resize;
        box-shadow:{RESIZE_HANDLE_STYLE['shadow']};
    }}

    #toolbar{{
        position:absolute;
        top:10px;
        right:10px;
        z-index:1000;
        background:{TOOLBAR_STYLE['background']};
        border:{TOOLBAR_STYLE['border_width']} solid {TOOLBAR_STYLE['border_color']};
        border-radius:{TOOLBAR_STYLE['border_radius']};
        padding:{TOOLBAR_STYLE['padding']};
        box-shadow:{TOOLBAR_STYLE['shadow']};
    }}

    .btn{{
        background:{BUTTON_STYLE['primary_color']};
        color:#fff;
        border:none;
        padding:{BUTTON_STYLE['padding']};
        border-radius:{BUTTON_STYLE['border_radius']};
        font-weight:600;
        cursor:pointer;
        font-size:{BUTTON_STYLE['font_size']};
        margin-left:8px;
    }}

    .btn:hover{{background:{BUTTON_STYLE['primary_hover']};}}
    .btn-secondary{{background:{BUTTON_STYLE['secondary_color']};}}
    .btn-secondary:hover{{background:{BUTTON_STYLE['secondary_hover']};}}

    .legend {{
        position: absolute;
        bottom: 20px;
        left: 20px;
        background: {LEGEND_STYLE['background']};
        border: {LEGEND_STYLE['border_width']} solid {LEGEND_STYLE['border_color']};
        border-radius: {LEGEND_STYLE['border_radius']};
        padding: {LEGEND_STYLE['padding']};
        box-shadow: {LEGEND_STYLE['shadow']};
        z-index: 1000;
        font-size: {LEGEND_STYLE['font_size']};
    }}

    .legend h4 {{ margin: 0 0 8px 0; }}
    .legend-item {{ display: flex; align-items: center; margin-bottom: 6px; }}
    .legend-icon {{ margin-right: 8px; font-size: 14px; }}
    .legend-border {{ width: 20px; height: 4px; margin-right: 8px; border-radius: 2px; }}
    """
    
    # JavaScript configuration - USING ARROW_STYLE
    js_config = f"""
    // Path styling
    const PATH_COLOR = '{PATH_STYLE["color"]}';
    const PATH_WEIGHT = {PATH_STYLE["weight"]};
    const PATH_OPACITY = {PATH_STYLE["opacity"]};
    
    // Arrow styling - MULTIPLE ARROWS ALONG LINES
    const ARROW_SIZE = {ARROW_STYLE["pixel_size"]};
    const ARROW_OFFSET = '{ARROW_STYLE["offset"]}';
    const ARROW_REPEAT = '{ARROW_STYLE["repeat"]}';  // Changed from 0 to '20%'
    const ARROW_STROKE_COLOR = '{ARROW_STYLE["stroke_color"]}';
    const ARROW_FILL_COLOR = '{ARROW_STYLE["fill_color"]}';
    const ARROW_STROKE_WEIGHT = {ARROW_STYLE["stroke_weight"]};
    const ARROW_STROKE_OPACITY = {ARROW_STYLE["stroke_opacity"]};
    const ARROW_FILL_OPACITY = {ARROW_STYLE["fill_opacity"]};
    
    // Anchor line styling
    const ANCHOR_COLOR = '{ANCHOR_LINE_STYLE["color"]}';
    const ANCHOR_WEIGHT = {ANCHOR_LINE_STYLE["weight"]};
    const ANCHOR_OPACITY = {ANCHOR_LINE_STYLE["opacity"]};
    
    // True marker styling
    const TRUE_MARKER_RADIUS = {TRUE_MARKER_STYLE["radius"]};
    const TRUE_MARKER_COLOR = '{TRUE_MARKER_STYLE["color"]}';
    """
    
    return f'''<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>Career Map</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet/dist/leaflet.js"></script>
<script src="https://cdn.jsdelivr.net/npm/leaflet-polylinedecorator@1.6.0/dist/leaflet.polylineDecorator.min.js"></script>
<style>{css}</style>
</head>
<body>
<div id="toolbar">
    <span style="font-weight:700;font-size:13px;">Career Map</span>
    <button id="resetBtn" class="btn btn-secondary">Reset Layout</button>
    <button id="saveBtn" class="btn">Save Layout</button>
</div>

<div class="legend">
    <h4>Career Path Legend</h4>
    {legend_html}
</div>

<div id="map"></div>

<script>
{js_config}

const ROLES = {roles_json};
const SUMMARY_HTML = `{summary_html}`;
const SUMMARY_POS = {summary_pos_json};

const map = L.map('map', {{zoomControl:true}}).setView([20,0],2);
L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
    attribution:'© OpenStreetMap contributors',
    maxZoom:18
}}).addTo(map);

const markers = [];
let pathLine = null;
let arrowDecorator = null;

function updatePathWithArrows() {{
    const coords = markers.map(m => m.getLatLng());
    
    if (pathLine) map.removeLayer(pathLine);
    if (arrowDecorator) map.removeLayer(arrowDecorator);
    
    if (coords.length > 1) {{
        pathLine = L.polyline(coords, {{
            color: PATH_COLOR,
            weight: PATH_WEIGHT,
            opacity: PATH_OPACITY,
            lineCap: 'round',
            lineJoin: 'round'
        }}).addTo(map);
        
        if (typeof L.polylineDecorator === 'undefined') {{
            console.error('Leaflet PolylineDecorator plugin not loaded!');
            return;
        }}
        
        arrowDecorator = L.polylineDecorator(pathLine, {{
            patterns: [
                {{
                    offset: ARROW_OFFSET,
                    repeat: ARROW_REPEAT,
                    symbol: L.Symbol.arrowHead({{
                        pixelSize: ARROW_SIZE,
                        polygon: true,
                        pathOptions: {{
                            stroke: true,
                            color: ARROW_STROKE_COLOR,
                            weight: ARROW_STROKE_WEIGHT,
                            opacity: ARROW_STROKE_OPACITY,
                            fillOpacity: ARROW_FILL_OPACITY,
                            fillColor: ARROW_FILL_COLOR
                        }}
                    }})
                }}
            ]
        }}).addTo(map);
    }}
}}

// PROPER RESIZE HANDLER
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
                trueLat: r.trueLat,      // Use original from data
                trueLng: r.trueLng,      // Use original from data
                size: m._size            // Save the current size
            }};
        }}),
        summaryPos: summaryMarker.getLatLng(),
        summarySize: summaryMarker._size  // Save summary size too
    }};
    localStorage.setItem('careerMapLayout', JSON.stringify(layout));
}}

// Create role markers
ROLES.forEach((role, i) => {{
    const size = role.size || {{w: 240, h: 200}};
    const cardId = 'role-card-' + i;
    
    const isFirst = i === 0;
    const isLast = i === ROLES.length - 1;
    const cardClass = isFirst ? 'role-card first-role' : isLast ? 'role-card last-role' : 'role-card';
    
    const seniorityStyle = role.seniorityStyle || {{}};
    
    const iconHTML = `
        <div class="${{cardClass}}" id="${{cardId}}" style="width:${{size.w}}px;height:${{size.h}}px;
            --border-color: ${{seniorityStyle.border_color || '#e6e9ef'}};
            --border-width: ${{seniorityStyle.border_width || '2px'}};
            --shadow: ${{seniorityStyle.shadow || '0 3px 12px rgba(0,0,0,0.15)'}};">
            <div class="resize-handle"></div>
            <div class="banner" style="background:${{role.style.color}}">${{role.role}}</div>
            <div class="sub-banner" style="--opaque-color:${{role.style.opaque}}">
                <span class="company">${{role.company}}</span>
                <div class="date-seniority-row">
                    <span class="years">${{role.years}}</span>
                    <span class="seniority">${{role.seniority}}</span>
                </div>
            </div>
            <div class="achievements">${{role.notes}}</div>
        </div>
    `;
    
    const marker = L.marker([role.lat, role.lng], {{
        icon: L.divIcon({{html: iconHTML, className: "", iconSize: [size.w, size.h], iconAnchor: [size.w/2, size.h/2]}}),
        draggable: true
    }}).addTo(map);
    
    marker._cardId = cardId;
    marker._trueLat = role.trueLat;    // Store original true location
    marker._trueLng = role.trueLng;    // Store original true location
    marker._size = {{w: size.w, h: size.h}};
    
    // Anchor line to true location
    marker._anchorLine = L.polyline([
        [marker._trueLat, marker._trueLng],
        [role.lat, role.lng]
    ], {{color: ANCHOR_COLOR, weight: ANCHOR_WEIGHT, opacity: ANCHOR_OPACITY}}).addTo(map);
    
    L.circleMarker([marker._trueLat, marker._trueLng], {{
        radius: TRUE_MARKER_RADIUS,
        color: TRUE_MARKER_COLOR,
        fillColor: TRUE_MARKER_COLOR,
        fillOpacity: 1,
        weight: 2,
        opacity: 0.8
    }}).addTo(map);
    
    marker.on('drag', () => {{
        const pos = marker.getLatLng();
        marker._anchorLine.setLatLngs([[marker._trueLat, marker._trueLng], [pos.lat, pos.lng]]);
        updatePathWithArrows();
    }});
    
    marker.on('dragend', () => saveLayout());
    
    attachResize(marker, cardId);
    markers.push(marker);
}});

updatePathWithArrows();

// Load saved layout from browser storage
window.addEventListener('DOMContentLoaded', () => {{
    const saved = localStorage.getItem('careerMapLayout');
    if (!saved) return;
    
    try {{
        const layout = JSON.parse(saved);
        layout.roles.forEach((savedRole, i) => {{
            if (markers[i]) {{
                // Restore position
                markers[i].setLatLng([savedRole.lat, savedRole.lng]);
                
                // Restore size if available
                if (savedRole.size) {{
                    markers[i]._size = savedRole.size;
                    
                    // Update the card with saved size
                    const card = document.getElementById(markers[i]._cardId);
                    if (card) {{
                        card.style.width = savedRole.size.w + 'px';
                        card.style.height = savedRole.size.h + 'px';
                        
                        // Recreate marker icon with saved size
                        markers[i].setIcon(L.divIcon({{
                            html: card.outerHTML,
                            className: "",
                            iconSize: [savedRole.size.w, savedRole.size.h],
                            iconAnchor: [savedRole.size.w/2, savedRole.size.h/2]
                        }}));
                        
                        // Re-attach resize handler
                        setTimeout(() => attachResize(markers[i], markers[i]._cardId), 0);
                    }}
                }}
                
                // Update anchor line
                if (markers[i]._anchorLine) {{
                    markers[i]._anchorLine.setLatLngs([
                        [savedRole.trueLat || markers[i]._trueLat, savedRole.trueLng || markers[i]._trueLng],
                        [savedRole.lat, savedRole.lng]
                    ]);
                }}
            }}
        }});
        
        // Restore summary position
        if (layout.summaryPos) {{
            summaryMarker.setLatLng([layout.summaryPos.lat, layout.summaryPos.lng]);
        }}
        
        // Restore summary size
        if (layout.summarySize) {{
            summaryMarker._size = layout.summarySize;
            const summaryCard = document.getElementById(summaryCardId);
            if (summaryCard) {{
                summaryCard.style.width = layout.summarySize.w + 'px';
                summaryCard.style.height = layout.summarySize.h + 'px';
                
                // Recreate summary icon with saved size
                const newSummaryIconHTML = `
                    <div class="summary-card" id="${{summaryCardId}}" style="width:${{layout.summarySize.w}}px;height:${{layout.summarySize.h}}px;">
                        <div class="resize-handle"></div>
                        <div class="banner">Professional Summary</div>
                        <div class="content">${{SUMMARY_HTML}}</div>
                    </div>
                `;
                summaryMarker.setIcon(L.divIcon({{
                    html: newSummaryIconHTML,
                    className: "",
                    iconSize: [layout.summarySize.w, layout.summarySize.h],
                    iconAnchor: [layout.summarySize.w/2, layout.summarySize.h/2]
                }}));
                
                // Re-attach resize handler for summary
                setTimeout(() => attachResize(summaryMarker, summaryCardId), 0);
            }}
        }}
        
        updatePathWithArrows();
    }} catch (e) {{
        console.error('Failed to restore layout:', e);
        localStorage.removeItem('careerMapLayout');
    }}
}});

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
</html>'''