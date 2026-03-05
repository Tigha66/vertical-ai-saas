#!/usr/bin/env python3
"""
Simple Local Business Scraper using basic requests
Finds businesses from UK and US directories
"""

import json
import requests
from bs4 import BeautifulSoup
import urllib.parse

class LocalBusinessScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        })
    
    def search_yell(self, niche, location):
        """Search Yell.com (UK business directory)"""
        businesses = []
        url = f"https://www.yell.com/search/{niche.replace(' ', '+')}+in+{location.replace(' ', '+')}/"
        
        try:
            response = self.session.get(url, timeout=30)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            for listing in soup.select('.businessCapsule'):
                try:
                    name = listing.select_one('.businessCapsule--title')
                    phone = listing.select_one('.businessCapsule--phonenumber')
                    address = listing.select_one('.address')
                    website = listing.select_one('a.website')
                    
                    if name:
                        businesses.append({
                            'name': name.get_text(strip=True),
                            'phone': phone.get_text(strip=True) if phone else '',
                            'address': address.get_text(strip=True) if address else '',
                            'website': website.get('href', '') if website else '',
                            'source': 'yell.com'
                        })
                except Exception:
                    continue
                    
        except Exception as e:
            print(f"Error searching Yell: {e}")
        
        return businesses
    
    def search_yellowpages(self, niche, location):
        """Search YellowPages.com (US business directory)"""
        businesses = []
        url = f"https://www.yellowpages.com/search?search_terms={niche.replace(' ', '+')}&geo_location_terms={location.replace(' ', '+')}"
        
        try:
            response = self.session.get(url, timeout=30)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            for listing in soup.select('.result'):
                try:
                    name = listing.select_one('.name')
                    phone = listing.select_one('.phone')
                    address = listing.select_one('.address')
                    website = listing.select_one('a.website')
                    
                    if name:
                        businesses.append({
                            'name': name.get_text(strip=True),
                            'phone': phone.get_text(strip=True) if phone else '',
                            'address': address.get_text(strip=True) if address else '',
                            'website': website.get('href', '') if website else '',
                            'source': 'yellowpages.com'
                        })
                except Exception:
                    continue
                    
        except Exception as e:
            print(f"Error searching YellowPages: {e}")
        
        return businesses
    
    def search_thomson(self, niche, location):
        """Search ThomsonLocal.com (UK)"""
        businesses = []
        url = f"https://www.thomsonlocal.com/{niche.replace(' ', '-')}-in-{location.replace(' ', '-')}/"
        
        try:
            response = self.session.get(url, timeout=30)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            for listing in soup.select('.listing'):
                try:
                    name = listing.select_one('.name')
                    phone = listing.select_one('.phone')
                    address = listing.select_one('.address')
                    
                    if name:
                        businesses.append({
                            'name': name.get_text(strip=True),
                            'phone': phone.get_text(strip=True) if phone else '',
                            'address': address.get_text(strip=True) if address else '',
                            'website': '',
                            'source': 'thomsonlocal.com'
                        })
                except Exception:
                    continue
                    
        except Exception as e:
            print(f"Error searching Thomson: {e}")
        
        return businesses
    
    def scrape(self, niche, location, country='uk'):
        """Main scraping function"""
        print(f"🔍 Scraping {niche} in {location} ({country})...")
        
        all_businesses = []
        
        if country == 'uk':
            print("  📍 Searching Yell.com...")
            all_businesses.extend(self.search_yell(niche, location))
            
            print("  📍 Searching ThomsonLocal...")
            all_businesses.extend(self.search_thomson(niche, location))
        
        elif country == 'us':
            print("  📍 Searching YellowPages...")
            all_businesses.extend(self.search_yellowpages(niche, location))
        
        # Remove duplicates
        seen = set()
        unique = []
        for b in all_businesses:
            key = b['name'].lower()
            if key not in seen:
                seen.add(key)
                unique.append(b)
        
        print(f"✅ Found {len(unique)} unique businesses")
        return unique


def main():
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python scraper.py <niche> <location> [country] [output_file]")
        print("Example: python scraper.py plumber London uk leads.json")
        print("Example: python scraper.py dentist New York us")
        sys.exit(1)
    
    niche = sys.argv[1]
    location = sys.argv[2]
    country = sys.argv[3] if len(sys.argv) > 3 else 'uk'
    output = sys.argv[4] if len(sys.argv) > 4 else None
    
    scraper = LocalBusinessScraper()
    businesses = scraper.scrape(niche, location, country)
    
    if output:
        with open(output, 'w') as f:
            json.dump(businesses, f, indent=2)
        print(f"💾 Saved to {output}")
    
    # Print first 5
    print("\n📋 First 5 results:")
    for b in businesses[:5]:
        print(f"  - {b['name']}: {b['phone']}")


if __name__ == "__main__":
    main()
