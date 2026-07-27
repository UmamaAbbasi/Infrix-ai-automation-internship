# 📊 Competitor Intelligence War Room

> An AI-powered automated monitoring system that tracks competitor pricing, detects market changes, and generates strategic insights using local LLMs.

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.36+-red.svg)](https://streamlit.io/)
[![Ollama](https://img.shields.io/badge/Ollama-0.1+-green.svg)](https://ollama.ai/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🎯 Overview

The **Competitor Intelligence War Room** is a comprehensive, production-ready application that automatically:
- **Scrapes** competitor pricing data from websites
- **Analyzes** price changes and market trends
- **Generates** AI-powered strategic insights using a local LLM
- **Visualizes** data through an interactive dashboard
- **Alerts** stakeholders via email about significant changes

**Built with:** Python 3.13, Streamlit, Ollama, Pandas, Plotly, and Resend API.

---

## ✨ Features

### 🤖 Automated Web Scraping
- Anti-detection techniques (User-Agent rotation, random delays)
- Configurable competitor URLs
- Robust error handling with retry logic
- Extensible architecture for adding new competitors

### 📊 Interactive Dashboard
- Real-time KPI metrics (competitors tracked, average price, changes)
- Price distribution visualization (Box Plot)
- Trend analysis over time (Line Chart)
- Competitor snapshot table with trend indicators
- AI-generated strategic insights

### 🧠 AI-Powered Insights
- Local LLM (Ollama + Phi3) - no cloud costs or privacy concerns
- Executive summaries of market landscape
- Identification of biggest competitive threats
- Actionable strategic recommendations

### 📧 Email Alert System
- Automated notifications for significant changes (>5%)
- Severity levels (HIGH/MEDIUM/LOW)
- HTML-formatted emails
- Integration with Resend API

### 🔒 Privacy-First
- All data stays local
- No external API calls for AI
- Open source and self-hostable

---

## 🏗️ System Architecture

```mermaid
flowchart TB
    subgraph EXTERNAL["🌐 External Sources"]
        W1["Competitor Websites"]
    end

    subgraph SCRAPER["🤖 Web Scraper"]
        S1["Request Scheduler"]
        S2["HTML Parser"]
        S3["Data Extractor"]
    end

    subgraph PROCESSOR["⚙️ Data Processor"]
        P1["Data Cleaner"]
        P2["Delta Calculator"]
        P3["Trend Detector"]
    end

    subgraph AI["🧠 AI Module"]
        A1["Prompt Engineer"]
        A2["Phi3 Model"]
        A3["Insight Generator"]
    end

    subgraph DASHBOARD["📊 Streamlit Dashboard"]
        UI1["KPI Cards"]
        UI2["Charts"]
        UI3["Data Table"]
        UI4["AI Insights"]
        UI5["Email Alerts"]
    end

    EXTERNAL --> SCRAPER --> PROCESSOR --> AI
    PROCESSOR --> DASHBOARD
    AI --> DASHBOARD

    🛠️ Technology Stack
Component	Technology	Purpose
Language	Python 3.13	Core programming
Web Framework	Streamlit 1.36+	Interactive dashboard
Web Scraping	Requests + BeautifulSoup	Data extraction
Data Processing	Pandas	Data manipulation
Visualization	Plotly	Interactive charts
AI/LLM	Ollama + Phi3	Local AI insights
Email Service	Resend API	Email alerts
Data Storage	CSV	Lightweight persistence
📁 Project Structure

```mermaid
flowchart LR
    ROOT["📁 competitor-warroom/"]
    ROOT --> AI["📁 ai/"]
    ROOT --> DATA["📁 data/"]
    ROOT --> PROC["📁 processors/"]
    ROOT --> SCRAP["📁 scrapers/"]
    ROOT --> UTIL["📁 utils/"]
    ROOT --> APP["📄 app.py"]
    
    AI --> A1["📄 __init__.py"]
    AI --> A2["📄 ollama_insights.py"]
    DATA --> D1["📄 scraped_data.csv"]
    PROC --> P1["📄 __init__.py"]
    PROC --> P2["📄 data_processor.py"]
    SCRAP --> S1["📄 __init__.py"]
    SCRAP --> S2["📄 competitor_scraper.py"]
    SCRAP --> S3["📄 config.py"]
    UTIL --> U1["📄 __init__.py"]
    UTIL --> U2["📄 alert_system.py"]
```

🚀 Getting Started
Prerequisites
Python 3.13 or higher

Ollama installed

Resend account (optional for email alerts)

Installation
Clone the repository:

bash
git clone https://github.com/UmamaAbbasi/Infrix-ai-automation-internship/Final-Project
cd competitor-warroom
Create and activate a virtual environment:

bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
Install dependencies:

bash
pip install -r requirements.txt
Install and run Ollama:

bash
# Install Ollama (visit https://ollama.ai for installation)
ollama pull phi3  # Pull the Phi3 model
ollama serve      # Start Ollama server
Configure environment variables:

bash
cp .env.example .env
# Edit .env with your API keys (Resend)
Run the application:

bash
streamlit run app.py
Open your browser:
Navigate to http://localhost:8501

📊 Dashboard Preview
KPI Cards
Metric	Description
🏢 Competitors Tracked	Number of competitors being monitored
💰 Average Price	Market average price
📈 Price Increases	Recent price increases
📉 Price Decreases	Recent price decreases
🏆 Best Value	Cheapest competitor
Charts
Box Plot: Price distribution by competitor

Line Chart: Price trends over time

AI Insights
Executive summary of market landscape

Competitive threats identification

Actionable recommendations

📝 Configuration
Competitors (scrapers/config.py)
Add or modify competitors in the configuration file:

python
COMPETITORS = {
    'notion': {
        'name': 'Notion',
        'pricing_url': 'https://www.notion.so/pricing',
        'enabled': True
    },
    'slack': {
        'name': 'Slack',
        'pricing_url': 'https://slack.com/pricing',
        'enabled': True
    }
}
Environment Variables (.env)
env
RESEND_API_KEY=re_your_api_key
SENDER_EMAIL=onboarding@resend.dev
🎯 Use Cases
SaaS Companies - Monitor competitor pricing strategies

Marketing Agencies - Competitive intelligence for clients

Product Teams - Data-driven pricing decisions

Startups - Market positioning analysis

📈 Commercialization
Monetization Strategy
Tier	Price	Features
Free	$0	3 competitors, manual refresh
Pro	$99/month	Unlimited competitors, daily automation, email alerts
Enterprise	$499/month	White-label, custom integrations, dedicated support
🧪 Testing
Test Email System
bash
python test_email.py
Test Scraper
bash
python -c "from scrapers.competitor_scraper import scrape_all_competitors; print(scrape_all_competitors())"
Test Imports
bash
python test_import.py

Acknowledgments
Streamlit - Amazing web framework

Ollama - Local LLM inference

Resend - Email delivery

Plotly - Interactive charts

Pandas - Data manipulation

















