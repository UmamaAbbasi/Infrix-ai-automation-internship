# scrapers/competitor_scraper.py
import requests
import random
import time
import json
from bs4 import BeautifulSoup
from datetime import datetime
from typing import Dict, List, Optional
from .config import COMPETITORS, USER_AGENTS, MIN_DELAY, MAX_DELAY, REQUEST_TIMEOUT, MAX_RETRIES, BATCH_SIZE, BATCH_DELAY

def get_random_headers() -> Dict[str, str]:
    """Generate realistic browser headers for anti-detection"""
    return {
        'User-Agent': random.choice(USER_AGENTS),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }

def scrape_pricing_page(url: str, competitor_name: str) -> Optional[List[Dict]]:
    """
    Scrape a competitor's pricing page with anti-detection.
    """
    for attempt in range(MAX_RETRIES):
        try:
            headers = get_random_headers()
            time.sleep(random.uniform(MIN_DELAY, MAX_DELAY))
            
            response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Enhanced price extraction with more patterns
            pricing_tiers = []
            
            # Look for pricing cards/tiers with multiple selectors
            price_elements = soup.find_all(['div', 'section', 'article'], 
                class_=lambda x: x and any(keyword in x.lower() for keyword in 
                ['price', 'plan', 'tier', 'pricing', 'card']))
            
            import re
            
            for element in price_elements[:5]:  # Limit to first 5 tiers
                text = element.get_text().strip()
                
                # Extract price with multiple currency patterns
                price_patterns = [
                    r'[\$€£]\s*(\d+\.?\d*)',  # $12.00
                    r'(\d+\.?\d*)\s*[\$€£]',  # 12.00$
                    r'from\s*[\$€£]\s*(\d+\.?\d*)'  # from $12.00
                ]
                
                price_match = None
                for pattern in price_patterns:
                    match = re.search(pattern, text)
                    if match:
                        price_match = match
                        break
                
                if price_match:
                    tier_name = element.find(['h3', 'h4', 'strong', 'h2'])
                    tier_name = tier_name.get_text().strip() if tier_name else 'Standard'
                    
                    pricing_tiers.append({
                        'competitor': competitor_name,
                        'tier': tier_name[:50],
                        'price': float(price_match.group(1)),
                        'currency': price_match.group(0)[0] if price_match.group(0)[0] in ['$', '€', '£'] else '$',
                        'billing_cycle': 'monthly',
                        'timestamp': datetime.now().isoformat()
                    })
            
            # If no pricing found, try alternative extraction
            if not pricing_tiers:
                dollar_amounts = re.findall(r'[\$€£]\s*(\d+\.?\d*)', soup.get_text())
                if dollar_amounts:
                    # Remove duplicates and take first 3 unique values
                    unique_amounts = list(set([float(amount) for amount in dollar_amounts]))[:3]
                    for i, amount in enumerate(unique_amounts):
                        pricing_tiers.append({
                            'competitor': competitor_name,
                            'tier': f'Plan {i + 1}',
                            'price': amount,
                            'currency': '$',
                            'billing_cycle': 'monthly',
                            'timestamp': datetime.now().isoformat()
                        })
            
            return pricing_tiers if pricing_tiers else None
            
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Attempt {attempt + 1} failed for {competitor_name}: {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(random.uniform(10, 30))  # Exponential backoff
            else:
                print(f"❌ Failed to scrape {competitor_name} after {MAX_RETRIES} attempts")
    
    return None

def scrape_all_competitors() -> List[Dict]:
    """Scrape all enabled competitors with batch processing"""
    all_results = []
    
    # Get only enabled competitors
    enabled_competitors = {key: config for key, config in COMPETITORS.items() 
                          if config.get('enabled', True)}
    
    total_competitors = len(enabled_competitors)
    print(f"🔍 Starting scrape for {total_competitors} competitors...")
    
    # Process in batches to avoid rate limiting
    competitor_items = list(enabled_competitors.items())
    
    for i in range(0, len(competitor_items), BATCH_SIZE):
        batch = competitor_items[i:i + BATCH_SIZE]
        batch_num = i // BATCH_SIZE + 1
        total_batches = (len(competitor_items) + BATCH_SIZE - 1) // BATCH_SIZE
        
        print(f"📦 Processing batch {batch_num}/{total_batches} ({len(batch)} competitors)")
        
        for key, config in batch:
            print(f"   🔄 Scraping {config['name']}...")
            results = scrape_pricing_page(config['pricing_url'], config['name'])
            if results:
                all_results.extend(results)
                print(f"   ✅ Found {len(results)} pricing tiers for {config['name']}")
            else:
                print(f"   ⚠️ No data found for {config['name']}")
        
        # Wait between batches
        if i + BATCH_SIZE < len(competitor_items):
            print(f"⏳ Waiting {BATCH_DELAY} seconds before next batch...")
            time.sleep(BATCH_DELAY)
    
    print(f"✅ Scraping complete! Found {len(all_results)} total records")
    return all_results