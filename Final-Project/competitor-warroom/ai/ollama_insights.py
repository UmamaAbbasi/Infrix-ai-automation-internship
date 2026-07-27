import ollama
from typing import Dict, List
import pandas as pd

def generate_competitive_insights(df: pd.DataFrame) -> Dict[str, str]:
    """
    Use Ollama with a local LLM to generate strategic insights from competitor data.
    Based on research, simpler prompts work better for smaller models like Phi3, Llama3.2 [citation:14].
    """
    # Get the latest data for context
    latest_date = df['timestamp'].max()
    latest_df = df[df['timestamp'] == latest_date]
    
    # Prepare market summary
    summary_text = f"""
    Current Market Intelligence Report (as of {latest_date.strftime('%Y-%m-%d')}):
    
    Competitors tracked: {', '.join(latest_df['competitor'].unique())}
    
    Pricing Summary:
    {latest_df.to_string(index=False)}
    
    Key Changes Detected:
    """
    
    # Add change highlights
    changes = df[df['significant_change'] == True]
    if not changes.empty:
        for _, row in changes.iterrows():
            summary_text += f"\n- {row['competitor']} {row['tier']}: {row['trend']} by {row['price_delta_pct']:.1f}% (${row['price_delta']:.2f})"
    else:
        summary_text += "\nNo significant price changes detected."
    
    # Simplified prompt for better SLM performance [citation:14]
    prompt = f"""Based on this competitor intelligence data, provide:
1. A 2-sentence executive summary of the current competitive landscape
2. Identify the biggest competitive threat right now
3. Suggest 2 actionable strategic recommendations

Data:
{summary_text}

Keep response brief and actionable."""
    
    try:
        # Use Ollama with a small, efficient model like phi3 or llama3.2
        # Research shows phi3-mini and llama3.2-3b perform best for summarization tasks [citation:14]
        response = ollama.chat(
            model='phi3',  # or 'llama3.2:3b' - both are good options
            messages=[
                {'role': 'system', 'content': 'You are a competitive intelligence analyst. Provide concise, data-driven insights.'},
                {'role': 'user', 'content': prompt}
            ],
            options={
                'temperature': 0.3,  # Lower temp for more factual responses
                'max_tokens': 500
            }
        )
        return {
            'insights': response['message']['content'],
            'status': 'success'
        }
    except Exception as e:
        return {
            'insights': f"Unable to generate AI insights. Ensure Ollama is running with 'ollama pull phi3'. Error: {e}",
            'status': 'error'
        }

def detect_market_alerts(df: pd.DataFrame) -> List[Dict]:
    """
    Detect significant market events that require alerts.
    Aligns with the concept of a "war room" that monitors competitor threats [citation:1][citation:6][citation:11].
    """
    alerts = []
    latest_date = df['timestamp'].max()
    latest_df = df[df['timestamp'] == latest_date]
    
    # Alert 1: Significant price changes
    changes = df[df['significant_change'] == True]
    for _, row in changes.iterrows():
        alerts.append({
            'type': 'price_change',
            'severity': 'HIGH' if abs(row['price_delta_pct']) > 15 else 'MEDIUM',
            'message': f"{row['competitor']} {row['trend']} by {row['price_delta_pct']:.1f}% on {row['tier']} plan",
            'timestamp': row['timestamp'],
            'data': row.to_dict()
        })
    
    # Alert 2: New cheapest competitor
    if len(latest_df) > 1:
        cheapest = latest_df.loc[latest_df['price'].idxmin()]
        alerts.append({
            'type': 'market_position',
            'severity': 'LOW',
            'message': f"{cheapest['competitor']} is currently the most affordable option at ${cheapest['price']:.2f}",
            'timestamp': latest_date,
            'data': cheapest.to_dict()
        })
    
    return sorted(alerts, key=lambda x: x['severity'] == 'HIGH', reverse=True)