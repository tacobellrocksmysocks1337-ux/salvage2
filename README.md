# Shreveport Salvage Searcher
Quickly search Pipes U Pull It (Pipes) and U Auto Pull It (UAPI) for desired makes/models and output them to a csv. Can then be opened with Google Sheets or Microsoft Excel.

---

## Features

- Scrape multiple sites in one run
- Search for multiple makes and models
- Filter by year ranges (Leave blank for all years)
- Supports multiple UAPI locations
- Export results to CSV
- Configurable via YAML

---

## Requirements

- Python 3.10+
- Packages:
  - `requests`
  - `beautifulsoup4`
  - `pyyaml`

Create a Python virtual environment (optional but recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # Linux / macOS
venv\Scripts\activate     # Windows
```

Install dependencies with:
```bash
pip install requests beautifulsoup4 pyyaml
```

Clone the repository:
```bash
git clone https://github.com/DannyTheVito/shreveport-salvage-searcher.git
cd shreveport-salvage-searcher
```

Edit the config.yaml file to define your search parameters:
```yaml
sites:
  pipesupullit:
    delay_seconds: 4 #Seconds to wait between searches to not hammer the servers
    searches:
      - make: TOYOTA
        model: [CAMRY, AVALON, HIGHLANDER, RAV4, CAMRY SOLARA, SIENNA, COROLLA]
        year_min: #Leave blank for all years
        year_max: #Leave blank for all years
      - make: FORD
        model: [MUSTANG, F150]
        year_min: 2002
        year_max: 2019

  uapi:
    delay_seconds: 4 #Seconds to wait between searches to not hammer the servers
    locations: [North Shreveport, Bossier City, South Shreveport] #Texarkana, Monroe, Alexandria
    searches:
      - make: TOYOTA
        model: [CAMRY, AVALON, HIGHLANDER, RAV4, CAMRY SOLARA, SIENNA, COROLLA]
        year_min: 2002
        year_max: 2019
```

## Usage

Run the script with:
```bash
python main.py
```
