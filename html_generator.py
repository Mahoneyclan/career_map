# html_generator.py - Generates interactive HTML career map
import json
from typing import List, Tuple, Dict

from config import (
    LAYOUT_JSON,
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


def build_css() -> str:
    """Builds the complete CSS stylesheet from config."""
    return f"""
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


def build_js_config(roles_data: List[Dict], summary_html: str, summary_pos: Dict[str, float]) -> str:
    """Builds the JavaScript configuration object."""
    config = {
        "ROLES": roles_data,
        "SUMMARY_HTML": summary_html,
        "SUMMARY_POS": summary_pos,
        "LAYOUT_JSON": LAYOUT_JSON,
        "PATH_STYLE": PATH_STYLE,
        "ARROW_STYLE": ARROW_STYLE,
        "ANCHOR_LINE_STYLE": ANCHOR_LINE_STYLE,
        "TRUE_MARKER_STYLE": TRUE_MARKER_STYLE
    }

    return f"window.CAREER_MAP_CONFIG = {json.dumps(config, ensure_ascii=False)};"


def build_html(roles_data: List[Dict], summary_html: str, summary_pos: Dict[str, float]) -> str:
    """
    Generates the complete interactive HTML career map.

    Args:
        roles_data: List of role dictionaries with position and styling info
        summary_html: HTML content for the summary box
        summary_pos: Dictionary with 'lat' and 'lng' for summary position

    Returns:
        Complete HTML document as string
    """
    css = build_css()
    legend_html = build_legend_html()
    js_config = build_js_config(roles_data, summary_html, summary_pos)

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

<script>{js_config}</script>
<script src="career_map.js"></script>
</body>
</html>'''
