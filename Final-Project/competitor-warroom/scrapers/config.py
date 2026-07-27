# scrapers/config.py

# Competitor URLs to monitor - Extended to 10+ competitors
COMPETITORS = {
    # Productivity & Collaboration
    'notion': {
        'name': 'Notion',
        'pricing_url': 'https://www.notion.so/pricing',
        'enabled': True
    },
    'slack': {
        'name': 'Slack',
        'pricing_url': 'https://slack.com/pricing',
        'enabled': True
    },
    'asana': {
        'name': 'Asana',
        'pricing_url': 'https://asana.com/pricing',
        'enabled': True
    },
    'monday': {
        'name': 'Monday.com',
        'pricing_url': 'https://monday.com/pricing',
        'enabled': True
    },
    'clickup': {
        'name': 'ClickUp',
        'pricing_url': 'https://clickup.com/pricing',
        'enabled': True
    },
    'trello': {
        'name': 'Trello',
        'pricing_url': 'https://trello.com/pricing',
        'enabled': True
    },
    
    # Communication & Team Chat
    'teams': {
        'name': 'Microsoft Teams',
        'pricing_url': 'https://www.microsoft.com/en-us/microsoft-teams/pricing',
        'enabled': True
    },
    'zoom': {
        'name': 'Zoom',
        'pricing_url': 'https://zoom.us/pricing',
        'enabled': True
    },
    'google_meet': {
        'name': 'Google Meet',
        'pricing_url': 'https://workspace.google.com/pricing.html',
        'enabled': True
    },
    
    # Project Management
    'jira': {
        'name': 'Jira',
        'pricing_url': 'https://www.atlassian.com/software/jira/pricing',
        'enabled': True
    },
    'basecamp': {
        'name': 'Basecamp',
        'pricing_url': 'https://basecamp.com/pricing',
        'enabled': True
    },
    
    # Design & Creative
    'figma': {
        'name': 'Figma',
        'pricing_url': 'https://www.figma.com/pricing',
        'enabled': True
    },
    'adobe_creative_cloud': {
        'name': 'Adobe Creative Cloud',
        'pricing_url': 'https://www.adobe.com/creativecloud/plans.html',
        'enabled': True
    },
    'canva': {
        'name': 'Canva',
        'pricing_url': 'https://www.canva.com/pricing',
        'enabled': True
    },
    
    # AI & Automation
    'chatgpt': {
        'name': 'ChatGPT',
        'pricing_url': 'https://openai.com/pricing',
        'enabled': True
    },
    'claude': {
        'name': 'Claude',
        'pricing_url': 'https://www.anthropic.com/pricing',
        'enabled': True
    },
    
    # CRM & Sales
    'salesforce': {
        'name': 'Salesforce',
        'pricing_url': 'https://www.salesforce.com/pricing',
        'enabled': True
    },
    'hubspot': {
        'name': 'HubSpot',
        'pricing_url': 'https://www.hubspot.com/pricing',
        'enabled': True
    },
    
    # Marketing
    'mailchimp': {
        'name': 'Mailchimp',
        'pricing_url': 'https://mailchimp.com/pricing',
        'enabled': True
    },
    'convertkit': {
        'name': 'ConvertKit',
        'pricing_url': 'https://convertkit.com/pricing',
        'enabled': True
    }
}

# You can disable specific competitors if needed
# Example: 'trello': {'name': 'Trello', 'pricing_url': 'https://trello.com/pricing', 'enabled': False}

# Anti-detection settings
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/115.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15'
]

# Scraping settings - ADJUST THESE for 10+ competitors
MIN_DELAY = 5          # Increased from 3 to 5 seconds
MAX_DELAY = 10         # Increased from 7 to 10 seconds
REQUEST_TIMEOUT = 30
MAX_RETRIES = 3

# Batch processing settings
BATCH_SIZE = 5         # Process 5 competitors at a time
BATCH_DELAY = 30       # Wait 30 seconds between batches

# Output settings
OUTPUT_DIR = 'data'
HISTORICAL_DATA_FILE = 'scraped_data.csv'