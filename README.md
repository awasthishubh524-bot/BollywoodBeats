# BollywoodBeats — Bollywood Music Finder & Player

A B.Tech final-year Python project built with Flask, SQLite, YouTube Data API v3 and optional TMDB API.

## Features
- Search for a Bollywood movie
- Find related YouTube music videos
- Play videos using the YouTube embedded player
- Optional movie poster, release year and overview from TMDB
- Save/remove favorite videos
- Search history stored in SQLite
- Responsive dark-themed interface

## Important note about song availability
The YouTube Data API returns relevant video search results; it does not provide a guaranteed official, complete soundtrack tracklist for every movie. Results depend on YouTube's index and API availability. The app embeds videos hosted by YouTube and does not download or re-host copyrighted music.

## Requirements
- Python 3.10 or newer
- VS Code
- Internet connection
- YouTube Data API v3 key
- Optional: TMDB API key for movie posters/details

## 1. Open project in VS Code
Extract the ZIP and open the `bollywood_music_finder` folder in VS Code.

## 2. Create virtual environment (Mac)
Open VS Code Terminal and run:

```bash
python3 -m venv venv
source venv/bin/activate
```

Windows:
```powershell
python -m venv venv
venv\Scripts\activate
```

## 3. Install packages
```bash
pip install -r requirements.txt
```

## 4. Get API keys

### YouTube Data API key (required)
1. Open https://console.cloud.google.com/
2. Create/select a Google Cloud project.
3. Open APIs & Services → Library.
4. Search for **YouTube Data API v3** and enable it.
5. Go to APIs & Services → Credentials → Create Credentials → API key.
6. Copy the key. Restrict it to YouTube Data API v3 where possible.

### TMDB API key (optional)
1. Create an account at https://www.themoviedb.org/
2. Open account settings → API.
3. Request an API key for developer use.
4. Copy the API key.

## 5. Add API keys

Create a file named `.env` in the project folder by copying `.env.example`.
Paste your real keys in `.env`.

Install python-dotenv:
```bash
pip install python-dotenv
```

Then add these two lines near the top of `app.py`, immediately after the imports:
```python
from dotenv import load_dotenv
load_dotenv()
```

Never upload `.env` or share your API keys publicly.

## 6. Run the project

Mac:
```bash
python3 app.py
```

Windows:
```bash
python app.py
```

Open this address in your browser:
http://127.0.0.1:5000

The SQLite database `music_finder.db` is created automatically the first time the app starts.

## Database design

### searches
| Field | Type | Purpose |
|---|---|---|
| id | INTEGER PK | Unique search ID |
| movie_name | TEXT | Movie entered by user |
| searched_at | TEXT | Search date/time |

### favorites
| Field | Type | Purpose |
|---|---|---|
| id | INTEGER PK | Unique favorite ID |
| video_id | TEXT UNIQUE | YouTube video ID |
| title | TEXT | Video/song title |
| channel | TEXT | YouTube channel |
| thumbnail | TEXT | Thumbnail URL |
| movie_name | TEXT | Movie search term |
| added_at | TEXT | Save date/time |

## Project architecture

Browser UI (HTML/CSS/JS)
        ↓
Flask application (Python routes)
        ├── TMDB API → movie details/poster
        ├── YouTube Data API → music video search
        └── SQLite → search history and favorites

## Suggested future enhancements
- User registration and login
- Admin dashboard
- Pagination and improved filters
- Separate song/album metadata source
- Unit tests and deployment
