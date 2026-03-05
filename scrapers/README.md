# Local Business Scraper

## Installation

```bash
pip3 install beautifulsoup4 requests --break-system-packages
```

## Usage

```bash
python3 scraper.py <niche> <location> [country] [output_file]

# UK Examples
python3 scraper.py plumber London uk
python3 scraper.py "dental clinic" London uk
python3 scraper.py electrician Manchester uk

# US Examples  
python3 scraper.py plumber "New York" us
python3 scraper.py hvac "Los Angeles" us

# Save to file
python3 scraper.py plumber London uk leads.json
```

## Supported Countries
- `uk` - Yell.com, ThomsonLocal
- `us` - YellowPages

## Output
Returns JSON with:
- name
- phone
- address
- website
- source
