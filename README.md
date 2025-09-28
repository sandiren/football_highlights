Football Highlights App
A simple web app that aggregates and displays free football match highlights from the past 2 days, sourced from the ScoreBat Video API (covering YouTube, X, and official channels). The app auto-updates every 15 minutes, caches results in SQLite, prioritizes verified clips, and ensures legal embed usage for a seamless user experience.
Features

Recent Matches: Fetches finished football matches from the past 2 days using the football-data.org API (focused on Premier League).
Highlights: Pulls embeddable highlight videos from ScoreBat, prioritizing verified clips (e.g., official or high-quality highlights).
Auto-Updates: Refreshes every 15 minutes to include new matches and highlights.
Caching: Stores data in SQLite to minimize API calls and improve performance.
User-Friendly Display: Renders a clean grid of matches with embedded videos using Tailwind CSS.
Legal Compliance: Uses public embed URLs from ScoreBat, ensuring proper attribution and no rehosting.

Tech Stack

Backend: Python, Flask
Frontend: HTML, JavaScript, Tailwind CSS
Database: SQLite
APIs: 
football-data.org (match data, free)
ScoreBat Video API (highlights, free)


Scheduler: APScheduler (for auto-updates)

Prerequisites

Python 3.8+
pip (Python package manager)
Internet connection for API calls

Configuration

1. Sign up for a free account at [football-data.org](https://www.football-data.org/) to obtain an API token.
2. Create a `.env` file in the project root (same folder as `app.py`) containing:

   ```bash
   FOOTBALL_DATA_API_KEY=your_token_here
   ```

   Alternatively, export the variable directly in your shell session:

   ```bash
   export FOOTBALL_DATA_API_KEY=your_token_here
   ```

Installation

Clone the Repository:
git clone <your-repo-url>
cd football-highlights-app


Install Dependencies:
pip install flask requests apscheduler


Project Structure:
football-highlights-app/
├── football_highlights_app.py
├── templates/
│   └── index.html
├── highlights.db (auto-created)
├── README.md


Run the App:
Load the environment variables, then start Flask:

```bash
# if you stored the key in .env
source .env

# run the development server
flask --app app run
```

You can also run `python app.py` after exporting `FOOTBALL_DATA_API_KEY` in the shell.


Access at http://localhost:5000.
The app initializes the SQLite database and fetches initial data.

Troubleshooting: If highlights do not appear, double-check that `FOOTBALL_DATA_API_KEY` is set and valid—the app returns empty results when the token is missing or rejected by the API.



Usage

Open http://localhost:5000 in a browser to view recent matches and their highlights.
Matches from the past 2 days (Premier League) are displayed with up to 3 embedded videos per match.
The app auto-refreshes every 15 minutes to show new highlights as matches finish.

Example Output
Football Highlights (Past 2 Days)
----------------------------------------
Arsenal vs Chelsea (2-1)
Sep 26, 2025, 3:00 PM
- Arsenal vs Chelsea 2-1 | Official Highlights (YouTube): [embedded video]
- Arsenal's Winning Goal (X): [embedded video]

Man United vs Liverpool (0-0)
Sep 25, 2025, 8:00 PM
- Man United vs Liverpool 0-0 | Highlights (YouTube): [embedded video]

Deployment
To deploy on a free platform like Heroku or Vercel:

Heroku:
Install Heroku CLI and run:heroku create
git push heroku main
heroku config:set FLASK_ENV=production


Ensure SQLite is writable (or switch to PostgreSQL for Heroku).


Vercel:
Use Vercel’s Python support with a vercel.json config.
Deploy static templates/index.html and Flask backend separately.



Tips Implemented

Caching: SQLite (highlights.db) stores match and highlight data to reduce API calls.
Verified Clips: Prioritizes highlights with "official" or "highlight" in titles.
User Experience: Clean grid layout with match details and responsive video embeds.
Legal Compliance: Uses ScoreBat’s public embed URLs, avoiding rehosting.

Limitations

ScoreBat: May miss highlights for less popular matches or if titles don’t match team names.
football-data.org: Free tier covers major leagues (e.g., Premier League); other leagues may require additional configuration.
Network: Requires stable internet for API calls.

Future Improvements

Add team/league filters for user customization.
Integrate fallback APIs (e.g., YouTube Data API, Highlightly) for more sources.
Handle API errors with retry logic.
Enhance frontend with React for dynamic filtering.

Contributing
Feel free to submit issues or pull requests to improve the app. For major changes, open an issue first.
License
MIT License. See LICENSE for details.
Acknowledgments

football-data.org for match data.
ScoreBat for highlight videos.
Tailwind CSS for styling.
