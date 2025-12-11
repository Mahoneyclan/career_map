# config.py
from typing import Dict, Any, List, Tuple

# --- File Names/Paths ---
CSV_FILE = "map-data.csv"
SUMMARY_CSV = "summary.csv"
OUTPUT_HTML = "career_map.html"
LAYOUT_JSON = "layout.json"

# --- First/Last Role Icons ---
FIRST_ROLE_ICON = "🚀"
LAST_ROLE_ICON = "🎯"

# --- Industry Group Styling ---
GROUP_STYLES: Dict[str, Dict[str, str]] = {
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

# --- Seniority Level Styling ---
SENIORITY_STYLES: Dict[str, Dict[str, str]] = {
    "general_manager": {
        "border_color": "#1e40af",
        "border_width": "3px",
        "shadow": "0 6px 16px rgba(0,0,0,0.2)"
    },
    "manager": {
        "border_color": "#3b82f6",
        "border_width": "2px",
        "shadow": "0 4px 12px rgba(0,0,0,0.15)"
    },
    "senior": {
        "border_color": "#60a5fa",
        "border_width": "2px",
        "shadow": "0 3px 10px rgba(0,0,0,0.12)"
    },
    "professional": {
        "border_color": "#93c5fd",
        "border_width": "1px",
        "shadow": "0 2px 8px rgba(0,0,0,0.1)"
    }
}

# --- Legend Items ---
LEGEND_ITEMS: List[Tuple[str, str, str]] = [
    ("first_role", FIRST_ROLE_ICON, "First Role"),
    ("last_role", LAST_ROLE_ICON, "Current Role"),
    ("general_manager", "border: 3px solid #1e40af;", "General Manager / Executive"),
    ("manager", "border: 2px solid #3b82f6;", "Manager"),
    ("senior", "border: 2px solid #60a5fa;", "Senior / Superintendent"),
    ("professional", "border: 1px solid #93c5fd;", "Professional / Entry")
]

# --- Path/Arrow Styling ---
PATH_STYLE = {
    "color": "#3b82f6",
    "weight": 3,
    "opacity": 0.8,
    "line_cap": "round",
    "line_join": "round"
}

# ARROW CONFIGURATION - MULTIPLE VISIBLE ARROWS
ARROW_STYLE = {
    "pixel_size": 15,           # Good visible size
    "polygon": True,            # Filled arrows
    "stroke": True,
    "stroke_color": "#1e40af",  # Dark blue outline for contrast
    "stroke_weight": 2,
    "stroke_opacity": 1.0,
    "fill_color": "#3b82f6",    # Blue fill
    "fill_opacity": 1.0,        # Fully opaque
    "offset": "5%",            # Start arrows 10% into the segment
    "repeat": "1%",            # Repeat every 20% of segment length (creates multiple arrows)
    "path_options": {
        "stroke": True,
        "color": "#1e40af",
        "weight": 2,
        "opacity": 1.0,
        "fillOpacity": 1.0,
        "fillColor": "#3b82f6"
    }
}

# --- Anchor Line Styling ---
ANCHOR_LINE_STYLE = {
    "color": "#111827",
    "weight": 2,
    "opacity": 0.8
}

# --- True Location Marker Styling ---
TRUE_MARKER_STYLE = {
    "radius": 4,
    "color": "#111827",
    "fill_color": "#111827",
    "fill_opacity": 1,
    "weight": 2,
    "opacity": 0.8
}

# --- Card Styling ---
CARD_STYLE = {
    "background": "#fff",
    "border_radius": "10px",
    "default_border_color": "#e6e9ef",
    "default_border_width": "2px",
    "default_shadow": "0 3px 12px rgba(0,0,0,0.15)",
    "banner_height": "50px",
    "sub_banner_padding": "4px 8px",
    "sub_banner_min_height": "36px",
    "company_font_size": "11px",
    "date_font_size": "10px",
    "seniority_font_size": "10px",
    "achievements_padding": "12px",
    "achievements_font_size": "11px"
}

# --- Summary Box Styling ---
SUMMARY_STYLE = {
    "banner_color": "#111827",
    "banner_height": "32px",
    "banner_font_size": "18px",
    "content_padding": "12px",
    "content_font_size": "14px"
}

# --- Toolbar & Button Styling ---
TOOLBAR_STYLE = {
    "background": "rgba(255,255,255,0.98)",
    "border_color": "#e6e9ef",
    "border_width": "2px",
    "border_radius": "8px",
    "padding": "12px",
    "shadow": "0 4px 16px rgba(0,0,0,0.1)"
}

BUTTON_STYLE = {
    "primary_color": "#007aff",
    "primary_hover": "#0056cc",
    "secondary_color": "#6b7280",
    "secondary_hover": "#4b5563",
    "padding": "8px 14px",
    "border_radius": "6px",
    "font_size": "12px"
}

# --- Resize Handle Styling ---
RESIZE_HANDLE_STYLE = {
    "background": "#007aff",
    "border_color": "#fff",
    "border_width": "2px",
    "size": "14px",
    "border_radius": "50%",
    "shadow": "0 2px 4px rgba(0,0,0,0.2)"
}

# --- Legend Styling ---
LEGEND_STYLE = {
    "background": "rgba(255,255,255,0.95)",
    "border_color": "#e6e9ef",
    "border_width": "2px",
    "border_radius": "8px",
    "padding": "12px",
    "shadow": "0 4px 16px rgba(0,0,0,0.1)",
    "font_size": "12px"
}

# --- Banner Styling ---
BANNER_STYLE = {
    "font_size": "14px",
    "font_weight": "700",
    "text_align": "center",
    "line_height": "1.3",
    "padding": "0 12px",
    "icon_size": "14px",
    "icon_margin": "4px"
}

# --- Sub-banner Styling ---
SUB_BANNER_STYLE = {
    "background_opacity": "0.15",
    "border_bottom": "1px solid #e6e9ef"
}

# --- Company Name Styling ---
COMPANY_STYLE = {
    "font_weight": "700",
    "font_size": "11px",
    "line_height": "1.2",
    "margin_bottom": "2px"
}

# --- Years/Seniority Row Styling ---
DATE_SENIORITY_STYLE = {
    "font_size": "10px",
    "years_color": "#4b5563",
    "years_font_style": "italic",
    "seniority_background": "#f3f4f6",
    "seniority_padding": "1px 5px",
    "seniority_border_radius": "3px",
    "seniority_font_weight": "600",
    "seniority_color": "#4b5563"
}

# --- Achievements Styling ---
ACHIEVEMENTS_STYLE = {
    "padding": "12px",
    "font_size": "11px",
    "line_height": "1.5"
}

# --- Icon Styling ---
ICON_STYLE = {
    "first_role_icon": "🚀",
    "last_role_icon": "🎯",
    "icon_size": "14px",
    "icon_margin": "4px"
}

# --- Default Layout Sizes/Positions ---
DEFAULT_SUMMARY_POS = {"lat": 35.0, "lng": 10.0}
DEFAULT_CARD_SIZE = {"w": 240, "h": 200}
DEFAULT_SUMMARY_SIZE = {"w": 300, "h": 240}