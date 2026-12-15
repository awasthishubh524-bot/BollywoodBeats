import os
import sqlite3
import requests
from datetime import datetime
from flask import Flask, render_template, request, jsonify, g

from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "change-this-secret-key")
DB_PATH = os.path.join(os.path.dirname(__file__), "music_finder.db")

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")
TMDB_API_KEY = os.getenv("TMDB_API_KEY", "")

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)

    db.executescript("""
        CREATE TABLE IF NOT EXISTS searches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_name TEXT NOT NULL,
            searched_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_id TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            channel TEXT,
            thumbnail TEXT,
            movie_name TEXT,
            added_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS quiz_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            category TEXT NOT NULL,
            hint TEXT,
            option_a TEXT,
            option_b TEXT,
            option_c TEXT,
            option_d TEXT,
            correct_answer TEXT NOT NULL,
            answer_type TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS quiz_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT NOT NULL,
            score INTEGER NOT NULL,
            total_questions INTEGER NOT NULL,
            played_at TEXT NOT NULL
        );
    """)

    db.commit()
    db.close()


def seed_quiz_questions():
    db = sqlite3.connect(DB_PATH)

    questions = [
        (
            "Which movie features the song Tum Hi Ho?",
            "Movie",
            "This is a romantic film starring Aditya Roy Kapur.",
            "Aashiqui 2", "Kabir Singh", "Rockstar", "Aashiqui",
            "Aashiqui 2", "mcq"
        ),
        (
            "Who sang the song Kesariya?",
            "Singer",
            "The singer is also known for Channa Mereya.",
            "Arijit Singh", "Atif Aslam", "Sonu Nigam", "Jubin Nautiyal",
            "Arijit Singh", "mcq"
        ),
        (
            "Which movie features the song Channa Mereya?",
            "Movie",
            "This movie stars Ranbir Kapoor and Anushka Sharma.",
            "Ae Dil Hai Mushkil", "Yeh Jawaani Hai Deewani",
            "Tamasha", "Rockstar",
            "Ae Dil Hai Mushkil", "mcq"
        ),
        (
            "Who sang the song Tujhe Kitna Chahne Lage?",
            "Singer",
            "This song is from Kabir Singh.",
            "Armaan Malik", "Arijit Singh", "Atif Aslam", "Darshan Raval",
            "Arijit Singh", "mcq"
        ),
        (
            "Which movie features the song Kun Faya Kun?",
            "Movie",
            "The movie stars Ranbir Kapoor as a musician.",
            "Rockstar", "Tamasha", "Barfi", "Sanju",
            "Rockstar", "mcq"
        ),
        (
            "Type the name of the movie featuring the song Kal Ho Naa Ho.",
            "Movie",
            "The movie stars Shah Rukh Khan, Preity Zinta and Saif Ali Khan.",
            "", "", "", "",
            "Kal Ho Naa Ho", "type"
        ),
        (
            "Type the singer's name who sang Tum Hi Ho.",
            "Singer",
            "He is one of Bollywood's most popular playback singers.",
            "", "", "", "",
            "Arijit Singh", "type"
        ),
        (
            "Which movie features the song Badtameez Dil?",
            "Movie",
            "The movie stars Ranbir Kapoor and Deepika Padukone.",
            "Yeh Jawaani Hai Deewani", "Tamasha",
            "Bachna Ae Haseeno", "Wake Up Sid",
            "Yeh Jawaani Hai Deewani", "mcq"
        ),
        (
            "Who sang the song Apna Bana Le?",
            "Singer",
            "This song is from the movie Bhediya.",
            "Arijit Singh", "Mohit Chauhan", "Atif Aslam", "Vishal Mishra",
            "Arijit Singh", "mcq"
        ),
        (
            "Type the name of the movie featuring the song Galliyan.",
            "Movie",
            "The movie stars Shraddha Kapoor and Sidharth Malhotra.",
            "", "", "", "",
            "Ek Villain", "type"
        )
    ]

    count = db.execute(
        "SELECT COUNT(*) FROM quiz_questions"
    ).fetchone()[0]

    if count == 0:
        db.executemany("""
            INSERT INTO quiz_questions (
                question, category, hint,
                option_a, option_b, option_c, option_d,
                correct_answer, answer_type
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, questions)

    db.commit()
    db.close()



def get_movie_details(movie_name):
    if not TMDB_API_KEY:
        return {"title": movie_name, "year": "", "poster": "", "overview": ""}
    try:
        response = requests.get(
            "https://api.themoviedb.org/3/search/movie",
            params={"api_key": TMDB_API_KEY, "query": movie_name, "include_adult": "false"},
            timeout=12
        )
        response.raise_for_status()
        results = response.json().get("results", [])
        if results:
            movie = results[0]
            year = (movie.get("release_date") or "")[:4]
            poster_path = movie.get("poster_path")
            return {
                "title": movie.get("title") or movie_name,
                "year": year,
                "poster": f"https://image.tmdb.org/t/p/w500{poster_path}" if poster_path else "",
                "overview": movie.get("overview") or ""
            }
    except requests.RequestException:
        pass
    return {"title": movie_name, "year": "", "poster": "", "overview": ""}

def search_youtube(movie_name):
    if not YOUTUBE_API_KEY:
        return [], "YouTube API key set nahi hai. README mein diye steps follow karke key add karein."
    query = f"{movie_name} Bollywood movie all songs official video"
    try:
        response = requests.get(
            "https://www.googleapis.com/youtube/v3/search",
            params={
                "part": "snippet",
                "q": query,
                "type": "video",
                "videoCategoryId": "10",
"videoEmbeddable": "true",
"maxResults": 20,
"key": YOUTUBE_API_KEY
                
            
            },
            timeout=15
        )
        data = response.json()
        if response.status_code != 200:
            message = data.get("error", {}).get("message", "YouTube API request failed")
            return [], message
        songs = []
        for item in data.get("items", []):
            video_id = item.get("id", {}).get("videoId")
            snippet = item.get("snippet", {})
            if not video_id:
                continue
            songs.append({
                "video_id": video_id,
                "title": snippet.get("title", "Untitled"),
                "channel": snippet.get("channelTitle", ""),
                "thumbnail": snippet.get("thumbnails", {}).get("high", {}).get("url")
                              or snippet.get("thumbnails", {}).get("medium", {}).get("url", "")
            })
        return songs, None
    except requests.RequestException as exc:
        return [], f"Network error: {exc}"

@app.route("/")
def index():
    history = get_db().execute(
        "SELECT movie_name, searched_at FROM searches ORDER BY id DESC LIMIT 8"
    ).fetchall()
    favorites = get_db().execute(
        "SELECT * FROM favorites ORDER BY id DESC LIMIT 8"
    ).fetchall()
    return render_template("index.html", history=history, favorites=favorites)

@app.route("/search")
def search():
    movie_name = request.args.get("movie", "").strip()
    if not movie_name:
        return jsonify({"error": "Please enter a movie name."}), 400
    if len(movie_name) > 120:
        return jsonify({"error": "Movie name is too long."}), 400

    db = get_db()
    db.execute(
        "INSERT INTO searches(movie_name, searched_at) VALUES (?, ?)",
        (movie_name, datetime.now().strftime("%d %b %Y, %I:%M %p"))
    )
    db.commit()

    movie = get_movie_details(movie_name)
    songs, error = search_youtube(movie_name)
    return jsonify({"movie": movie, "songs": songs, "error": error})

@app.route("/favorite", methods=["POST"])
def add_favorite():
    data = request.get_json(silent=True) or {}
    required = ["video_id", "title"]
    if not all(data.get(key) for key in required):
        return jsonify({"error": "Song details are incomplete."}), 400
    try:
        get_db().execute("""
            INSERT INTO favorites(video_id, title, channel, thumbnail, movie_name, added_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            data["video_id"], data["title"], data.get("channel", ""),
            data.get("thumbnail", ""), data.get("movie_name", ""),
            datetime.now().strftime("%d %b %Y, %I:%M %p")
        ))
        get_db().commit()
        return jsonify({"message": "Added to favorites!"})
    except sqlite3.IntegrityError:
        return jsonify({"message": "This song is already in favorites."})

@app.route("/favorites")
def favorites():
    rows = get_db().execute("SELECT * FROM favorites ORDER BY id DESC").fetchall()
    return render_template("favorites.html", favorites=rows)

@app.route("/favorite/<int:favorite_id>/delete", methods=["POST"])
def delete_favorite(favorite_id):
    get_db().execute("DELETE FROM favorites WHERE id = ?", (favorite_id,))
    get_db().commit()
    return jsonify({"message": "Removed from favorites."})

@app.route("/history")
def history():
    rows = get_db().execute(
        "SELECT movie_name, searched_at FROM searches ORDER BY id DESC LIMIT 50"
    ).fetchall()
    return render_template("history.html", history=rows)


@app.route("/quiz")
def quiz():
    return render_template("quiz.html")


@app.route("/api/quiz/questions")
def get_quiz_questions():
    questions = get_db().execute("""
        SELECT id, question, category, hint,
               option_a, option_b, option_c, option_d,
               answer_type
        FROM quiz_questions
        ORDER BY RANDOM()
        LIMIT 10
    """).fetchall()

    return jsonify([dict(q) for q in questions])


@app.route("/api/quiz/answer", methods=["POST"])
def check_quiz_answer():
    data = request.get_json(silent=True) or {}

    question_id = data.get("question_id")
    user_answer = str(data.get("answer", "")).strip()

    if not question_id or not user_answer:
        return jsonify({"error": "Answer is required."}), 400

    question = get_db().execute("""
        SELECT correct_answer FROM quiz_questions WHERE id = ?
    """, (question_id,)).fetchone()

    if question is None:
        return jsonify({"error": "Question not found."}), 404

    correct = (
        user_answer.casefold() == question["correct_answer"].casefold()
    )

    return jsonify({
        "correct": correct,
        "correct_answer": question["correct_answer"],
        "points": 10 if correct else 0
    })


@app.route("/api/quiz/score", methods=["POST"])
def save_quiz_score():
    data = request.get_json(silent=True) or {}

    player_name = str(data.get("player_name", "")).strip()
    score = data.get("score")
    total = data.get("total_questions", 10)

    if not player_name or len(player_name) > 40:
        return jsonify({"error": "Enter a valid name."}), 400

    if not isinstance(score, int) or not isinstance(total, int):
        return jsonify({"error": "Invalid score."}), 400

    if score < 0 or score > total * 10 or total < 1 or total > 10:
        return jsonify({"error": "Score is out of range."}), 400

    get_db().execute("""
        INSERT INTO quiz_scores
        (player_name, score, total_questions, played_at)
        VALUES (?, ?, ?, ?)
    """, (
        player_name, score, total,
        datetime.now().strftime("%d %b %Y, %I:%M %p")
    ))
    get_db().commit()

    return jsonify({"message": "Score saved successfully!"})


@app.route("/api/quiz/leaderboard")
def quiz_leaderboard():
    rows = get_db().execute("""
        SELECT player_name, MAX(score) AS score
        FROM quiz_scores
        GROUP BY player_name
        ORDER BY score DESC
        LIMIT 10
    """).fetchall()

    return jsonify([dict(row) for row in rows])


if __name__ == "__main__":
    init_db()
    seed_quiz_questions()
    app.run(debug=True, port=5005)