# data_loader.py
import csv
import re
import json
from pathlib import Path
from typing import Any, List, Tuple, Dict  # Added Dict import
from datetime import datetime

import pandas as pd

from config import CSV_FILE, SUMMARY_CSV, LAYOUT_JSON, SENIORITY_STYLES

def try_load_csv(path: Path) -> pd.DataFrame:
    """Attempts to load CSV with multiple encodings."""
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            df = pd.read_csv(path, encoding=enc)
            return df
        except Exception:
            continue
    raise RuntimeError(f"Failed to read CSV: {path}")

def parse_date(date_str: Any) -> datetime:
    """Parse date in format like 'May-92' or 'Jan-93' or 'Dec-25'."""
    if pd.isna(date_str):
        return datetime(2100, 12, 31)  # Far future for missing dates
    
    date_str = str(date_str).strip()
    try:
        # Handle formats like "May-92", "Jan-93", "Dec-25"
        if '-' in date_str:
            month_str, year_str = date_str.split('-')
            
            month_dict = {
                'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6,
                'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12
            }
            
            month = month_dict.get(month_str[:3], 1)
            
            # Handle 2-digit years intelligently using sliding window
            year = int(year_str)
            if len(year_str) == 2:
                current_year = datetime.now().year
                cutoff = (current_year + 10) % 100  # 10 years into the future
                if year <= cutoff:
                    year += 2000
                else:
                    year += 1900
            
            return datetime(year, month, 1)
    except Exception as e:
        print(f"Warning: Could not parse date '{date_str}': {e}")
    
    return datetime(2100, 12, 31)  # Default far future date

def extract_years(row: pd.Series) -> str:
    """Extracts formatted year range from Start and End columns."""
    try:
        start_date = parse_date(row.get('Start', ''))
        end_date = parse_date(row.get('End', ''))
        
        if start_date.year == 2100 or end_date.year == 2100:
            # Fallback to extracting from Notes if dates are invalid
            notes = str(row.get('Notes', ''))
            years = re.findall(r"\d{4}", notes)
            if len(years) >= 2:
                return f"{years[0]}-{years[1]}"
            elif len(years) == 1:
                return f"{years[0]}-Present"
            return ""
        
        # Format as "May-92 to Jan-93"
        start_str = start_date.strftime("%b-%y")
        end_str = end_date.strftime("%b-%y")
        return f"{start_str} to {end_str}"
    except Exception:
        return ""

def get_seniority_style(seniority: str) -> Dict[str, str]:
    """Returns style variations based on seniority level."""
    seniority = str(seniority).lower().strip()
    
    # Check for seniority levels
    if 'general manager' in seniority or 'cfo' in seniority or 'chief' in seniority:
        return SENIORITY_STYLES["general_manager"]
    elif 'manager' in seniority:
        return SENIORITY_STYLES["manager"]
    elif 'senior' in seniority or 'superintendent' in seniority:
        return SENIORITY_STYLES["senior"]
    else:  # Professional/Entry level
        return SENIORITY_STYLES["professional"]

def load_summary_data() -> List[Tuple[str, str]]:
    """Loads summary data from the SUMMARY_CSV file."""
    path = Path(SUMMARY_CSV)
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

def load_server_layout() -> Dict[str, Any]:
    """Loads the saved layout from LAYOUT_JSON with robust error handling."""
    layout_path = Path(LAYOUT_JSON)
    if not layout_path.exists():
        return {}
        
    try:
        content = layout_path.read_text(encoding="utf-8")
        return json.loads(content)
    except json.JSONDecodeError:
        print(f"Warning: {LAYOUT_JSON} is corrupted or malformed. Using default layout.")
        return {}
    except Exception as e:
        print(f"Error loading {LAYOUT_JSON}: {e}")
        return {}