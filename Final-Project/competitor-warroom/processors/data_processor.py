import pandas as pd
from datetime import datetime
from typing import Optional, Dict, List
import os

def load_and_clean_data(filepath: str = 'data/scraped_data.csv') -> pd.DataFrame:
    """Load and clean scraped competitor data with proper error handling"""
    
    # Check if file exists and is not empty
    if not os.path.exists(filepath):
        # Return empty DataFrame with correct structure
        return pd.DataFrame(columns=[
            'competitor', 'tier', 'price', 'currency', 
            'billing_cycle', 'timestamp'
        ])
    
    # Check if file is empty
    if os.path.getsize(filepath) == 0:
        print(f"Warning: {filepath} is empty. Creating new file with headers.")
        # Create file with headers
        empty_df = pd.DataFrame(columns=[
            'competitor', 'tier', 'price', 'currency', 
            'billing_cycle', 'timestamp'
        ])
        empty_df.to_csv(filepath, index=False)
        return empty_df
    
    try:
        df = pd.read_csv(filepath)
        
        # Check if DataFrame is empty
        if df.empty:
            print(f"Warning: {filepath} has no data. Creating new file with headers.")
            empty_df = pd.DataFrame(columns=[
                'competitor', 'tier', 'price', 'currency', 
                'billing_cycle', 'timestamp'
            ])
            empty_df.to_csv(filepath, index=False)
            return empty_df
        
        # Convert timestamp to datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Ensure price is float
        if df['price'].dtype == 'object':
            df['price'] = df['price'].str.replace('$', '').str.replace(',', '').astype(float)
        
        # Sort for time-series analysis
        df = df.sort_values(['competitor', 'tier', 'timestamp'])
        
        return df
        
    except pd.errors.EmptyDataError:
        print(f"Error: {filepath} is corrupted. Creating new file with headers.")
        empty_df = pd.DataFrame(columns=[
            'competitor', 'tier', 'price', 'currency', 
            'billing_cycle', 'timestamp'
        ])
        empty_df.to_csv(filepath, index=False)
        return empty_df
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        # Return empty DataFrame
        return pd.DataFrame(columns=[
            'competitor', 'tier', 'price', 'currency', 
            'billing_cycle', 'timestamp'
        ])

def calculate_price_deltas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate price changes over time for each competitor + tier combination.
    This creates the "Δ" (delta) indicators for the dashboard.
    """
    if df.empty:
        return df
    
    # Create a copy to avoid modifying original
    result_df = df.copy()
    
    # Sort by competitor, tier, and timestamp
    result_df = result_df.sort_values(['competitor', 'tier', 'timestamp'])
    
    # Calculate price change since last scrape
    result_df['price_previous'] = result_df.groupby(['competitor', 'tier'])['price'].shift(1)
    result_df['price_delta'] = result_df['price'] - result_df['price_previous']
    result_df['price_delta_pct'] = (result_df['price_delta'] / result_df['price_previous'] * 100).round(2)
    
    # Flag for significant changes (e.g., > 5%)
    result_df['significant_change'] = abs(result_df['price_delta_pct']) > 5
    
    # Determine trend direction
    def get_trend(row):
        if pd.isna(row['price_delta']):
            return 'no_change'
        elif row['price_delta'] > 0:
            return 'up'
        elif row['price_delta'] < 0:
            return 'down'
        else:
            return 'no_change'
    
    result_df['trend'] = result_df.apply(get_trend, axis=1)
    
    return result_df

def get_latest_snapshot(df: pd.DataFrame) -> pd.DataFrame:
    """Get the most recent data for each competitor"""
    if df.empty:
        return df
    
    latest_date = df['timestamp'].max()
    return df[df['timestamp'] == latest_date]

def summarize_market_status(df: pd.DataFrame) -> Dict:
    """Generate summary statistics for the market"""
    if df.empty:
        return {
            'total_competitors': 0,
            'total_tiers': 0,
            'avg_price': 0,
            'min_price': 0,
            'max_price': 0,
            'cheapest_competitor': 'N/A',
            'most_expensive_competitor': 'N/A',
            'recent_changes': 0,
            'recent_price_up': 0,
            'recent_price_down': 0
        }
    
    latest = get_latest_snapshot(df)
    
    summary = {
        'total_competitors': latest['competitor'].nunique(),
        'total_tiers': len(latest),
        'avg_price': latest['price'].mean(),
        'min_price': latest['price'].min(),
        'max_price': latest['price'].max(),
        'cheapest_competitor': latest.loc[latest['price'].idxmin(), 'competitor'],
        'most_expensive_competitor': latest.loc[latest['price'].idxmax(), 'competitor']
    }
    
    # Calculate recent changes
    if len(df) > 1:
        recent_changes = df[df['significant_change'] == True]
        summary['recent_changes'] = len(recent_changes)
        summary['recent_price_up'] = len(recent_changes[recent_changes['trend'] == 'up'])
        summary['recent_price_down'] = len(recent_changes[recent_changes['trend'] == 'down'])
    else:
        summary['recent_changes'] = 0
        summary['recent_price_up'] = 0
        summary['recent_price_down'] = 0
    
    return summary