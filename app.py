import requests
from flask import Flask, jsonify, render_template
from datetime import datetime, timedelta
import sqlite3
from apscheduler.schedulers.background import BackgroundScheduler
import logging
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# API key for football-data.org (replace with your key)
FOOTBALL_DATA_API_KEY = os.getenv("FOOTBALL_DATA_API_KEY")  # Get from football-data.org

# Initialize SQLite database
def init_db():
    with sqlite3.connect('highlights.db') as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS highlights (
                match_id TEXT PRIMARY KEY,
                match_name TEXT,
                match_date TEXT,
                highlights TEXT
            )
        ''')
        conn.commit()


def ensure_data_seeded():
    """Ensure the highlights table exists and has at least attempted to fetch data."""
    init_db()
    highlights = get_cached_highlights()
    if not highlights:
        update_highlights()

# Fetch recent matches from football-data.org (past 2 days, finished only)
def fetch_recent_matches():
    end_date = datetime.now()
    start_date = end_date - timedelta(days=2)
    url = f"https://api.football-data.org/v4/competitions/2021/matches?dateFrom={start_date.strftime('%Y-%m-%d')}&dateTo={end_date.strftime('%Y-%m-%d')}"
    headers = {"X-Auth-Token": FOOTBALL_DATA_API_KEY}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        matches = response.json()['matches']
        return [m for m in matches if m['status'] == 'FINISHED']
    except requests.exceptions.HTTPError as e:
        logging.error(f"HTTP error fetching matches: {e}")
        return []
    except requests.exceptions.RequestException as e:
        logging.error(f"Network error fetching matches: {e}")
        return []

# Fetch highlights from ScoreBat API
def fetch_highlights(match):
    home_team = match['homeTeam']['name']
    away_team = match['awayTeam']['name']
    match_id = str(match['id'])
    url = "https://www.scorebat.com/video-api/v1/matches"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        videos = response.json()
        # Filter for matching teams (ScoreBat uses team names)
        highlights = [
            {
                'title': v['title'],
                'source': v.get('source', 'Unknown'),
                'embedUrl': v['embed'],
                'is_verified': 'official' in v.get('title', '').lower() or 'highlight' in v.get('title', '').lower()
            }
            for v in videos
            if home_team.lower() in v['title'].lower() and away_team.lower() in v['title'].lower()
        ]
        # Prioritize verified clips
        highlights.sort(key=lambda x: x['is_verified'], reverse=True)
        return highlights[:3]
    except requests.exceptions.RequestException as e:
        logging.error(f"Error fetching highlights for {match_id}: {e}")
        return []

# Cache highlights to SQLite
def cache_highlights(match_id, match_name, match_date, highlights):
    with sqlite3.connect('highlights.db') as conn:
        import json
        conn.execute(
            'INSERT OR REPLACE INTO highlights (match_id, match_name, match_date, highlights) VALUES (?, ?, ?, ?)',
            (match_id, match_name, match_date, json.dumps(highlights))
        )
        conn.commit()

# Retrieve cached highlights
def get_cached_highlights():
    with sqlite3.connect('highlights.db') as conn:
        cursor = conn.execute('SELECT match_id, match_name, match_date, highlights FROM highlights')
        import json
        return [
            {
                'match_id': row[0],
                'match': row[1],
                'date': row[2],
                'highlights': json.loads(row[3])
            }
            for row in cursor.fetchall()
        ]

# Update highlights periodically
def update_highlights():
    matches = fetch_recent_matches()
    if not matches:
        logging.warning("No new matches fetched; using cached data")
    for match in matches:
        match_id = str(match['id'])
        match_name = f"{match['homeTeam']['name']} vs {match['awayTeam']['name']} ({match['score']['fullTime']['home']}-{match['score']['fullTime']['away']})"
        match_date = match['date']
        highlights = fetch_highlights(match)
        if highlights:
            cache_highlights(match_id, match_name, match_date, highlights)
            logging.info(f"Updated highlights for {match_name}")

# Flask routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/highlights')
def get_highlights():
    highlights = get_cached_highlights()
    if not highlights:
        update_highlights()
        highlights = get_cached_highlights()
    if not highlights:
        logging.warning("No highlights available; returning empty list")
    return jsonify(highlights)

# Initialize and schedule updates
ensure_data_seeded()
scheduler = BackgroundScheduler(daemon=True)
scheduler.add_job(update_highlights, 'interval', minutes=15)
scheduler.start()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
