#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Interactive PDF Resume Parser for Career Map

Extracts career data from a PDF resume and outputs to map-data.csv
with the correct schema for the career map generator.

Features:
- Improved text extraction with context display
- Auto-detection of date patterns
- Interactive classification of lines
- Group and Seniority selection from predefined lists
- Geocoding of locations to coordinates
"""

import re
import sys
import html
from typing import List, Dict, Optional, Tuple
from pathlib import Path

import pdfplumber
import pandas as pd

# Geocoding support
try:
    from geopy.geocoders import Nominatim
    from geopy.exc import GeocoderTimedOut, GeocoderUnavailable
    GEOPY_AVAILABLE = True
except ImportError:
    GEOPY_AVAILABLE = False
    print("Warning: geopy not installed. Location geocoding disabled.")
    print("Install with: pip install geopy")

# Available groups (from config.py)
GROUPS = [
    "Finance",
    "Coal",
    "Gold",
    "Shale Oil",
    "Power",
    "Alumina",
    "Copper",
    "Consulting",
    "Technology",
]

# Available seniority levels
SENIORITY_LEVELS = [
    "Professional",
    "Senior / Superintendent",
    "Manager",
    "General Manager",
]

# Date pattern: "May 2017 - Jan 2024" or "May 2017 - Present"
# Must be near start of line (not inline in bullet points)
DATE_PATTERN = re.compile(
    r"^([A-Za-z]{3,9})\s+(\d{4})\s*[-–]\s*(Present|[A-Za-z]{3,9}\s+\d{4})",
    re.IGNORECASE
)

# Patterns to auto-skip
PAGE_PATTERN = re.compile(r"^Page\s+\d+\s+of\s+\d+$", re.IGNORECASE)
TENURE_PATTERN = re.compile(r"^\d+\s+years?\s*(\d+\s+months?)?$", re.IGNORECASE)

# Known section headers (only these trigger section prompts)
SECTION_HEADERS = {
    "experience", "education", "skills", "summary", "certifications",
    "licenses", "publications", "awards", "languages", "interests",
    "projects", "volunteering", "honors", "courses", "references"
}


def clean_text(text: str) -> str:
    """
    Clean extracted text by fixing common PDF extraction issues.
    """
    # Decode HTML entities (&amp; -> &, etc.)
    text = html.unescape(text)

    # Fix missing space after period before capital letter (e.g., "acumen.I" -> "acumen. I")
    text = re.sub(r'\.([A-Z])', r'. \1', text)

    # Fix missing space after bullet points
    text = re.sub(r'^•\s*', '• ', text)

    # Normalize dashes (en-dash, em-dash to hyphen for dates)
    text = text.replace('–', '-').replace('—', '-')

    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text).strip()

    # Remove soft hyphens and other invisible chars
    text = text.replace('\u00ad', '').replace('\u200b', '')

    return text

# Month abbreviation mapping
MONTH_MAP = {
    'jan': 'Jan', 'january': 'Jan',
    'feb': 'Feb', 'february': 'Feb',
    'mar': 'Mar', 'march': 'Mar',
    'apr': 'Apr', 'april': 'Apr',
    'may': 'May',
    'jun': 'Jun', 'june': 'Jun',
    'jul': 'Jul', 'july': 'Jul',
    'aug': 'Aug', 'august': 'Aug',
    'sep': 'Sep', 'september': 'Sep', 'sept': 'Sep',
    'oct': 'Oct', 'october': 'Oct',
    'nov': 'Nov', 'november': 'Nov',
    'dec': 'Dec', 'december': 'Dec',
}


def extract_text_blocks(pdf_path: str, min_x: float = 180) -> List[Dict]:
    """
    Extract text blocks from PDF with position information.
    Groups words into lines and preserves structure.

    Args:
        pdf_path: Path to PDF file
        min_x: Minimum x-position to include (filters left sidebar). Default 180.
    """
    blocks = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            words = page.extract_words(
                x_tolerance=3,
                y_tolerance=3,
                keep_blank_chars=False
            )

            # Group words by vertical position (same line)
            lines_dict = {}
            for w in words:
                if w["x0"] < min_x:
                    continue
                # Round to group words on same line
                top_key = round(w["top"])
                if top_key not in lines_dict:
                    lines_dict[top_key] = []
                lines_dict[top_key].append(w)

            # Sort words in each line by x position and join
            for top_key in sorted(lines_dict.keys()):
                line_words = sorted(lines_dict[top_key], key=lambda w: w["x0"])
                text = " ".join(w["text"] for w in line_words).strip()

                if text:
                    # Clean the text (HTML entities, spacing issues, etc.)
                    text = clean_text(text)

                    # Skip page markers and tenure summaries
                    if PAGE_PATTERN.match(text) or TENURE_PATTERN.match(text):
                        continue

                    # Calculate average x position for indentation detection
                    avg_x = sum(w["x0"] for w in line_words) / len(line_words)
                    blocks.append({
                        "text": text,
                        "page": page_num + 1,
                        "top": top_key,
                        "x": avg_x,
                        "is_date": bool(DATE_PATTERN.search(text))
                    })

    return blocks


def parse_date_string(date_str: str) -> Tuple[str, str]:
    """
    Parse date string like "May 2017 - Jan 2024" into (start, end) tuple.
    Returns dates in "MMM-YY" format for map-data.csv.
    """
    match = DATE_PATTERN.search(date_str)
    if not match:
        return ("", "")

    start_month = match.group(1).lower()
    start_year = match.group(2)
    end_part = match.group(3)

    # Normalize month
    start_month_abbr = MONTH_MAP.get(start_month, start_month[:3].capitalize())
    start = f"{start_month_abbr}-{start_year[2:]}"

    if end_part.lower() == "present":
        end = "Present"
    else:
        # Parse end date
        end_match = re.match(r"([A-Za-z]{3,9})\s+(\d{4})", end_part)
        if end_match:
            end_month = end_match.group(1).lower()
            end_year = end_match.group(2)
            end_month_abbr = MONTH_MAP.get(end_month, end_month[:3].capitalize())
            end = f"{end_month_abbr}-{end_year[2:]}"
        else:
            end = ""

    return (start, end)


def geocode_location(location: str) -> Tuple[float, float]:
    """
    Convert location string to latitude/longitude coordinates.
    Returns (0.0, 0.0) if geocoding fails.
    """
    if not GEOPY_AVAILABLE or not location:
        return (0.0, 0.0)

    try:
        geolocator = Nominatim(user_agent="career_map_parser")
        result = geolocator.geocode(location, timeout=10)
        if result:
            return (result.latitude, result.longitude)
    except (GeocoderTimedOut, GeocoderUnavailable) as e:
        print(f"  Geocoding failed: {e}")
    except Exception as e:
        print(f"  Geocoding error: {e}")

    return (0.0, 0.0)


def select_from_list(prompt: str, options: List[str], allow_custom: bool = True) -> str:
    """Interactive selection from a numbered list."""
    print(f"\n{prompt}")
    for i, opt in enumerate(options, 1):
        print(f"  {i}. {opt}")
    if allow_custom:
        print(f"  {len(options) + 1}. [Custom]")

    while True:
        try:
            choice = input("Select number: ").strip()
            if not choice:
                return options[0]  # Default to first option

            idx = int(choice) - 1
            if 0 <= idx < len(options):
                return options[idx]
            elif allow_custom and idx == len(options):
                return input("Enter custom value: ").strip()
            else:
                print("Invalid selection, try again.")
        except ValueError:
            print("Enter a number.")


def display_context(blocks: List[Dict], current_idx: int, context: int = 2) -> None:
    """Display current line with surrounding context."""
    print("\n" + "=" * 60)

    start = max(0, current_idx - context)
    end = min(len(blocks), current_idx + context + 1)

    for i in range(start, end):
        block = blocks[i]
        prefix = ">>>" if i == current_idx else "   "
        date_marker = " [DATE]" if block["is_date"] else ""
        print(f"{prefix} {block['text']}{date_marker}")

    print("=" * 60)


def interactive_parse(blocks: List[Dict]) -> List[Dict]:
    """
    Interactively parse text blocks into role entries.
    Uses smart detection to minimize prompts.
    """
    roles = []
    current_role = None
    current_company = None

    print("\n" + "=" * 60)
    print("INTERACTIVE PDF PARSER")
    print("=" * 60)
    print("\nWorkflow: The parser auto-detects dates and prompts you to confirm roles.")
    print("When a date is found, you'll be asked to identify the Role and Company")
    print("from the preceding lines.")
    print("\nManual commands (if needed):")
    print("  S = Skip this line")
    print("  X = Exit and save all roles")
    print("  ? = Show help")

    # Find Experience section start
    exp_start = None
    exp_end = len(blocks)

    for i, block in enumerate(blocks):
        text_lower = block["text"].lower().strip()
        if text_lower in SECTION_HEADERS:
            if text_lower == "experience":
                exp_start = i + 1
            elif exp_start is not None:
                exp_end = i
                break

    if exp_start is None:
        print("\nNo 'Experience' section found. Processing all blocks...")
        exp_start = 0

    print(f"\nProcessing blocks {exp_start + 1} to {exp_end} (Experience section)")
    print("=" * 60)

    i = exp_start
    while i < exp_end:
        block = blocks[i]
        text = block["text"]

        # When we find a date line, look back to identify role/company
        if block["is_date"]:
            # Role is typically the line immediately before the date
            role_text = ""
            if i > exp_start:
                prev = blocks[i - 1]
                if not prev["is_date"] and not prev["text"].startswith("•"):
                    role_text = prev["text"]

            # Check if line 2 before looks like a company (short, no punctuation at end)
            new_company = None
            if i > exp_start + 1:
                candidate = blocks[i - 2]["text"]
                prev_line = blocks[i - 3]["text"] if i > exp_start + 2 else ""

                # Accept as company if it looks like a company name:
                # - Not a bullet point
                # - Not a date line
                # - Short (< 45 chars)
                # - Doesn't end with sentence punctuation
                # - Doesn't contain sentence fragment indicators
                # - Previous line ends with punctuation (not a continuation)
                is_sentence_fragment = any(word in candidate.lower().split()[1:] for word in ['and', 'or', 'the', 'a', 'an', 'of', 'for', 'to', 'in', 'with']) if len(candidate.split()) > 1 else False
                prev_ends_properly = prev_line.endswith(('.', '!', '?', ')', '"')) if prev_line else True

                if (not candidate.startswith("•") and
                    not blocks[i - 2]["is_date"] and
                    len(candidate) < 45 and
                    not candidate.endswith(('.', ',', ':', ';', '!', '?', ')')) and
                    not is_sentence_fragment and
                    prev_ends_properly):
                    new_company = candidate

            # Check next line for location
            location = ""
            if i + 1 < exp_end:
                next_block = blocks[i + 1]
                if not next_block["is_date"] and not next_block["text"].startswith("•"):
                    location = next_block["text"]

            # Use new company if detected, otherwise keep current
            detected_company = new_company if new_company else (current_company or "")
            detected_role = role_text

            # Show context and ask for confirmation
            print("\n" + "=" * 60)
            print("DETECTED ROLE:")

            print(f"  1. Company:  {detected_company}")
            print(f"  2. Role:     {detected_role}")
            print(f"  3. Dates:    {text}")
            print(f"  4. Location: {location}")
            print("=" * 60)

            choice = input("[Y]=accept, [S]=skip, [X]=exit, [1-4]=edit fields: ").strip().lower()

            if choice == 'x':
                break
            elif choice == 's':
                i += 1
                continue
            elif choice in ('y', ''):
                pass  # Accept as-is
            else:
                # Parse field numbers (support "1 2", "1,2", "1;2", etc.)
                fields_to_edit = re.findall(r'[1-4]', choice)
                if fields_to_edit:
                    for field in fields_to_edit:
                        if field == '1':
                            detected_company = input("  Enter company: ").strip() or detected_company
                        elif field == '2':
                            detected_role = input("  Enter role: ").strip() or detected_role
                        elif field == '3':
                            new_dates = input("  Enter dates (e.g., 'May 2020 - Jan 2024'): ").strip()
                            if new_dates:
                                text = new_dates
                        elif field == '4':
                            location = input("  Enter location: ").strip()
                else:
                    print(f"  Unknown option '{choice}', accepting as-is")

            # Save previous role if exists
            if current_role and current_role.get("Name"):
                roles.append(current_role)

            # Update company
            current_company = detected_company

            # Create new role
            start, end = parse_date_string(text)
            current_role = {
                "Name": detected_role,
                "Company": current_company,
                "Start": start,
                "End": end,
                "Location": location,
                "Latitude": 0.0,
                "Longitude": 0.0,
                "Notes": "",
                "Group": "",
                "Seniority": "",
            }

            print(f"  Created: {current_role['Name']} @ {current_role['Company']}")

            # Skip past location line if we captured it
            if location:
                i += 2
            else:
                i += 1

            # Collect notes (bullet points following this role)
            while i < exp_end:
                next_block = blocks[i]
                next_text = next_block["text"]

                # Stop at next date (next role)
                if next_block["is_date"]:
                    break

                # Collect bullet points as notes
                if next_text.startswith("•") or (current_role["Notes"] and not any(
                    next_text.lower() == h for h in SECTION_HEADERS
                )):
                    if current_role["Notes"]:
                        current_role["Notes"] += " " + next_text
                    else:
                        current_role["Notes"] = next_text
                    i += 1
                else:
                    # Non-bullet, non-date line - might be next company
                    break

            continue

        # For non-date lines, just skip
        i += 1

    # Save final role
    if current_role and current_role.get("Name"):
        roles.append(current_role)
        print(f"\nSaved final role: {current_role['Name']}")

    print(f"\n>>> Captured {len(roles)} roles")

    # Finalize: assign Group and Seniority to each role
    print("\n" + "=" * 60)
    print("ASSIGN GROUP AND SENIORITY")
    print("=" * 60)

    for role in roles:
        print(f"\nRole: {role['Name']}")
        print(f"Company: {role['Company']}")
        print(f"Dates: {role['Start']} to {role['End']}")

        role["Group"] = select_from_list("Select Industry Group:", GROUPS)
        role["Seniority"] = select_from_list("Select Seniority Level:", SENIORITY_LEVELS)

        # Geocode location
        if role["Location"]:
            print(f"  Geocoding: {role['Location']}...")
            lat, lng = geocode_location(role["Location"])
            if lat != 0.0:
                role["Latitude"] = lat
                role["Longitude"] = lng
                print(f"  Coordinates: {lat:.4f}, {lng:.4f}")
            else:
                print("  Geocoding failed. Enter coordinates manually:")
                try:
                    role["Latitude"] = float(input("  Latitude: ").strip() or "0")
                    role["Longitude"] = float(input("  Longitude: ").strip() or "0")
                except ValueError:
                    role["Latitude"] = 0.0
                    role["Longitude"] = 0.0
        else:
            print("  No location set. Enter coordinates:")
            try:
                role["Latitude"] = float(input("  Latitude: ").strip() or "0")
                role["Longitude"] = float(input("  Longitude: ").strip() or "0")
            except ValueError:
                role["Latitude"] = 0.0
                role["Longitude"] = 0.0

    return roles


def save_to_csv(roles: List[Dict], output_path: str = "experience.csv") -> None:
    """Save roles to CSV with correct schema."""
    # Define column order matching map-data.csv schema
    columns = [
        "Name",
        "Latitude",
        "Longitude",
        "Start",
        "End",
        "Notes",
        "Group",
        "Company",
        "Seniority"
    ]

    df = pd.DataFrame(roles)

    # Ensure all columns exist
    for col in columns:
        if col not in df.columns:
            df[col] = ""

    # Remove Location column (not needed in output)
    if "Location" in df.columns:
        df = df.drop(columns=["Location"])

    # Reorder columns
    df = df[columns]

    df.to_csv(output_path, index=False)
    print(f"\nSaved {len(roles)} roles to {output_path}")
    print("To use with career map, copy to map-data.csv or run:")
    print(f"  cp {output_path} map-data.csv")


def main():
    pdf_path = "Profile.pdf"

    # Check for command line argument
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]

    if not Path(pdf_path).exists():
        print(f"Error: PDF file not found: {pdf_path}")
        print("Usage: python pdf_parser.py [path/to/resume.pdf]")
        sys.exit(1)

    print(f"Extracting text from: {pdf_path}")

    # Extract text blocks (min_x=180 filters left sidebar)
    blocks = extract_text_blocks(pdf_path)
    print(f"Extracted {len(blocks)} text blocks")

    if not blocks:
        print("No text found in PDF. Check the file.")
        sys.exit(1)

    # Interactive parsing
    roles = interactive_parse(blocks)

    if roles:
        save_to_csv(roles)
    else:
        print("No roles captured.")


if __name__ == "__main__":
    main()
