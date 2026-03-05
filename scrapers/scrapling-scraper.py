#!/usr/bin/env python3
"""
Local Business Scraper using Scrapling
Finds businesses from UK and US directories
"""

import json
import asyncio
from scrapling.fetchers import Fetcher, StealthyFetcher
from scrapling.spiders import Spider, Request, Response

class LocalBusinessSpider(Spider):
    name = "local_businesses"
    concurrent_requests = 5
    
    def __init__(self, niche, location, country="uk", **kwargs):
        super().__init__(**kwargs)
        self.niche = niche
        self.location = location
        self.country = country.lower()
        self.businesses = []
        
    async def start_requests(self):
        # Search URLs for different directories
        urls = self.get_search_urls()
        for url in urls:
            yield Request(url)
    
    def get_search_urls(self):
        base_urls = {
            'uk': [
                f"https://www.yell.com/search/{self.niche.replace(' ', '+')}+in+{self.location.replace(' ', '+')}/",
                f"https://www.thomsonlocal.com/{self.niche.replace(' ', '-')}-in-{self.location.replace(' ', '-')}/",
            ],
            'us': [
                f"https://www.yellowpages.com/search?search_terms={self.niche.replace(' ', '+')}&geo_location_terms={self.location.replace(' ', '+')}",
            ]
        }
        return base_urls.get(self.country, base_urls['uk'])
    
    async def parse(self, response: Response):
        # Extract business listings
        if 'yell' in response.url:
            businesses = self.parse_yell(response)
        elif 'thomsonlocal' in response.url:
            businesses = self.parse_thomson(response)
        elif 'yellowpages' in response.url:
            businesses = self.parse_yellowpages(response)
        else:
            businesses = self.parse_generic(response)
        
        self.businesses.extend(businesses)
        
        # Follow pagination if available
        next_page = response.css('a.next::attr(href)').get()
        if next_page:
            yield response.follow(next_page)
    
    def parse_yell(self, response):
        businesses = []
        for listing in response.css('.businessCapsule'):
            name = listing.css('.businessCapsule--title::text').get()
            phone = listing.css('.businessCapsule--phonenumber::text').get()
            address = listing.css('.address::text').get()
            website = listing.css('a.website::attr(href)').get()
            
            if name:
                businesses.append({
                    'name': name.strip(),
                    'phone': phone.strip() if phone else '',
                    'address': address.strip() if address else '',
                    'website': website.strip() if website else '',
                    'source': 'yell.com'
                })
        return businesses
    
    def parse_thomson(self, response):
        businesses = []
        for listing in response.css('.listing'):
            name = listing.css('.name::text').get()
            phone = listing.css('.phone::text').get()
            address = listing.css('.address::text').get()
            
            if name:
                businesses.append({
                    'name': name.strip(),
                    'phone': phone.strip() if phone else '',
                    'address': address.strip() if address else '',
                    'website': '',
                    'source': 'thomsonlocal.com'
                })
        return businesses
    
    def parse_yellowpages(self, response):
        businesses = []
        for listing in response.css('.result'):
            name = listing.css('.name::text').get()
            phone = listing.css('.phone::text').get()
            address = listing.css('.address::text').get()
            website = listing.css('a.website::attr(href)').get()
            
            if name:
                businesses.append({
                    'name': name.strip(),
                    'phone': phone.strip() if phone else '',
                    'address': address.strip() if address else '',
                    'website': website.strip() if website else '',
                    'source': 'yellowpages.com'
                })
        return businesses
    
    def parse_generic(self, response):
        # Fallback parsing
        businesses = []
        for listing in response.css('a[href*="business"]'):
            name = listing.css('::text').get()
            if name and len(name.strip()) > 2:
                businesses.append({
                    'name': name.strip(),
                    'phone': '',
                    'address': '',
                    'website': listing.css('::attr(href)').get() or '',
                    'source': 'generic'
                })
        return businesses[:20]  # Limit


def scrape_businesses(niche, location, country='uk', output_file=None):
    """Main function to scrape businesses"""
    print(f"🔍 Scraping {niche} in {location}, {country}...")
    
    spider = LocalBusinessSpider(niche=niche, location=location, country=country)
    result = spider.start()
    
    businesses = spider.businesses
    
    print(f"✅ Found {len(businesses)} businesses")
    
    if output_file:
        with open(output_file, 'w') as f:
            json.dump(businesses, f, indent=2)
        print(f"💾 Saved to {output_file}")
    
    return businesses


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python scraper.py <niche> <location> [country] [output_file]")
        print("Example: python scraper.py plumber London uk leads.json")
        sys.exit(1)
    
    niche = sys.argv[1]
    location = sys.argv[2]
    country = sys.argv[3] if len(sys.argv) > 3 else 'uk'
    output = sys.argv[4] if len(sys.argv) > 4 else None
    
    scrape_businesses(niche, location, country, output)
