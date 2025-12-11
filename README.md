# Career Map Visualizer

An interactive visualization tool that maps your career journey across locations, roles, and seniority levels on a global map.

![Career Map Visualization](./screenshot.png)

## Features

- **Interactive World Map**: Visualize career progression across geographical locations
- **Role Cards**: Draggable, resizable cards for each position with:
  - Industry-specific color coding
  - Seniority-based border styling (thicker borders for higher roles)
  - Compact layout with company, dates, and seniority
  - Achievement details
- **Career Path Visualization**: 
  - Blue connecting lines with directional arrows
  - Clear progression from first to current role
- **Customizable Layout**: 
  - Drag cards to rearrange
  - Resize cards with blue handles
  - Auto-saves layout to browser storage
- **Professional Summary**: Resizable summary box with key career highlights
- **Legend**: Interactive legend explaining visual elements

## Installation

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Setup
1. Clone the repository:
```bash
git clone <repository-url>
cd career_map
```

2. Create a virtual environment (recommended):
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### 1. Prepare Your Data

#### Career Data (`map-data.csv`)
Create a CSV file with your career history:

| Column | Description | Example |
|--------|-------------|---------|
| Name | Role title | "Senior Management Accountant" |
| Latitude | Geographic latitude | -3.0333 |
| Longitude | Geographic longitude | 152.6 |
| Start | Start date (MMM-YY) | "Apr-97" |
| End | End date (MMM-YY) | "Jan-00" |
| Notes | Role achievements | "Transition from construction to operations..." |
| Group | Industry group | "Gold" |
| Company | Employer name | "Rio Tinto \| Lihir Gold" |
| Seniority | Seniority level | "Senior / Superintendent" |

Example row:
```csv
Senior Management Accountant,-3.0333,152.6,Apr-97,Jan-00,"Transition from construction to operations, fixed asset accounting, management accounting systems implementation",Gold,Rio Tinto | Lihir Gold,Senior / Superintendent
```

#### Summary Data (`summary.csv`)
Create a CSV file with your career highlights:

```csv
Digital Transformation & IT Strategy,Leading enterprise-wide digital modernisation and technology enablement to drive business value.
Financial Strategy & Stewardship,Delivering disciplined financial governance, capital efficiency, and sustainable long-term value creation.
Stakeholder Engagement & Governance,Building trust and alignment across boards, governments, investors, and joint venture partners.
```

### 2. Configure Styling

All visual styling is centralized in `config.py`:

```python
# Industry colors
GROUP_STYLES = {
    "Finance": {"color": "#1f77b4", "opaque": "rgba(31,119,180,0.15)"},
    "Technology": {"color": "#bcbd22", "opaque": "rgba(188,189,34,0.15)"},
    # ... add your industry groups
}

# Seniority levels
SENIORITY_STYLES = {
    "general_manager": {
        "border_color": "#1e40af",
        "border_width": "3px",
        "shadow": "0 6px 16px rgba(0,0,0,0.2)"
    },
    "professional": {
        "border_color": "#93c5fd",
        "border_width": "1px",
        "shadow": "0 2px 8px rgba(0,0,0,0.1)"
    }
    # ... customize as needed
}

# Arrow styling
ARROW_STYLE = {
    "pixel_size": 15,
    "offset": "10%",
    "repeat": "20%",  # Creates multiple arrows along lines
    "fill_color": "#3b82f6",
    "fill_opacity": 1.0
}
```

### 3. Generate the Map

Run the generator:
```bash
python main.py --open
```

Options:
- `--open`: Open in browser after generation
- (no flag): Generate HTML file only

Output files:
- `career_map.html`: Interactive visualization
- `layout.json`: Saved layout positions and sizes

## How to Use the Interface

### Basic Navigation
- **Zoom**: Mouse wheel or +/- buttons
- **Pan**: Click and drag the map
- **Move Cards**: Click and drag any role card
- **Resize Cards**: Drag the blue handle in bottom-right corner
- **Move Summary**: Click and drag the summary box

### Toolbar Functions
- **Reset Layout**: Return all cards to geographic locations
- **Save Layout**: Download current layout as JSON file

### Visual Elements
- **First Role**: 🚀 icon (green rocket)
- **Current Role**: 🎯 icon (red target)
- **Seniority Levels**: 
  - Thick dark blue border: General Manager/Executive
  - Medium blue border: Manager
  - Light blue border: Senior/Superintendent
  - Thin light blue border: Professional/Entry
- **Industry Colors**: Each industry group has unique banner color
- **Career Path**: Blue line with arrows showing progression direction

## File Structure

```
career_map/
├── main.py              # Entry point
├── generator.py         # Main generation logic
├── data_loader.py       # CSV data processing
├── html_generator.py    # HTML/JS template generation
├── config.py           # ALL styling configuration
├── map-data.csv        # Your career history
├── summary.csv         # Career highlights
├── career_map.html     # Generated visualization
├── layout.json         # Saved layouts
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Customization

### Change Industry Colors
Edit `GROUP_STYLES` in `config.py`:
```python
GROUP_STYLES = {
    "YourIndustry": {"color": "#HEXCODE", "opaque": "rgba(R,G,B,0.15)"},
}
```

### Adjust Card Styling
All card styling is in `config.py` sections:
- `CARD_STYLE`: Overall card appearance
- `BANNER_STYLE`: Role title banner
- `COMPANY_STYLE`: Company name styling
- `DATE_SENIORITY_STYLE`: Date and seniority badge
- `ACHIEVEMENTS_STYLE`: Role achievements text

### Modify Arrows
Edit `ARROW_STYLE` in `config.py`:
- `pixel_size`: Arrow size
- `offset`: Where arrows start (percentage)
- `repeat`: Arrow spacing (percentage)
- `fill_color`: Arrow color

## Troubleshooting

### Common Issues

1. **"CSV not found" error**
   - Ensure `map-data.csv` exists in project root
   - Check file permissions

2. **Cards not appearing in chronological order**
   - Verify date format in CSV is "MMM-YY" (e.g., "Jan-93")
   - Check for missing start dates

3. **Arrows not visible**
   - Ensure internet connection for Leaflet plugin
   - Check browser console for errors (F12)
   - Try adjusting `ARROW_STYLE` opacity values to 1.0

4. **Resize not working**
   - Click the blue handle in card corner
   - Ensure JavaScript console has no errors

5. **Layout not saving**
   - Check browser localStorage permissions
   - Try different browser if issues persist

### Browser Compatibility
- Chrome 60+ (recommended)
- Firefox 55+
- Safari 11+
- Edge 79+

## Advanced Usage

### Export Layout
1. Arrange cards as desired
2. Click "Save Layout"
3. File downloads as `layout.json`
4. Share or backup the layout

### Import Layout
1. Place `layout.json` in project root
2. Generate map: `python main.py`
3. Layout automatically loads from file

### Batch Processing
Generate multiple maps with different data:
```bash
# Copy your data files
cp map-data.csv map-data-backup.csv
cp summary.csv summary-backup.csv

# Edit files, then generate
python main.py
```

## Dependencies

- **pandas**: CSV data processing
- **Leaflet.js**: Interactive mapping
- **Leaflet PolylineDecorator**: Arrow visualization

See `requirements.txt` for Python dependencies.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes with comprehensive config updates
4. Test thoroughly
5. Submit pull request


---

**Tip**: Start with a few roles to test, then expand to full career history. The visualization handles any number of positions, but performance is best with 20-30 roles.

Happy mapping! 🗺️