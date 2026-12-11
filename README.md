# NextWatch

![Tests](https://github.com/julicarvalhos/NextWatch/actions/workflows/tests.yml/badge.svg)

Personalized movie recommendations based on your watch history.

Add the films you've watched, and NextWatch suggests what to watch next by combining TMDB's recommendations for every film in your history.

![NextWatch screenshot](docs/screenshot.png)

## Features

- Search any film on TMDB and add it to your watch history
- History shown as poster thumbnails, newest first; click one to remove it
- Recommendations based on the whole history, refreshed whenever it changes
- Hover a recommendation to see which of your films led to it

## How recommendations work

Each film in your history "votes" for the films TMDB recommends for it:

1. Fetch TMDB's recommendations for every film in the history
2. Count how many of those lists each recommended film appears in
3. Skip films you've already watched and films with fewer than 200 ratings
4. Sort by number of votes, breaking ties by rating

A film recommended by several films in your history is more likely to match your taste as a whole, not just one film you watched. Requests to TMDB run in parallel, so a history of 30+ films is processed in about 2 seconds.

The logic lives in [`recommender.py`](recommender.py).

## Technologies

- **Backend:** Python, Flask, flask-cors, requests
- **Frontend:** HTML, CSS, JavaScript (no frameworks)
- **Data:** [TMDB API](https://developer.themoviedb.org/docs); history stored in a local JSON file

## Getting started

### Requirements

- Python 3.10 or newer
- Git
- A free TMDB account, for the API key

### 1. Get a TMDB API key

1. Create an account at [themoviedb.org](https://www.themoviedb.org/signup)
2. Go to **Settings → API** and request a key
3. Copy the **API Key** (the short one, not the long "API Read Access Token")

### 2. Install

```bash
git clone https://github.com/julicarvalhos/NextWatch.git
cd NextWatch

python3 -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

On Ubuntu/Debian, if creating the virtual environment fails, install the venv package first: `sudo apt install python3-venv`.

### 3. Add your API key

```bash
cp config.example.py config.py
```

Open `config.py` and paste your key:

```python
API_KEY = "your_tmdb_api_key_here"
```

`config.py` is listed in `.gitignore`, so your key is never committed.

### 4. Run

```bash
python app.py
```

Keep it running, then open `index.html` in your browser.

## How to use

1. Click **+** and search for a film you've watched
2. Click a result to add it to your history
3. Recommendations appear at the top and update every time your history changes
4. Click a film in your history to remove it

Your history is saved in `history.json`, created on first use and kept out of Git.

## Running the tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests cover the recommendation engine and never call TMDB: its responses are replaced by made-up lists. They also run automatically on GitHub for every push and pull request.

## Project structure

```
NextWatch/
├── app.py                 Flask server and API routes
├── recommender.py         Recommendation engine
├── tmdb.py                All communication with the TMDB API
├── history.py             Reads and writes history.json
├── index.html             Page structure
├── style.css              Page styles
├── app.js                 Page behavior: search, history, recommendations
├── config.example.py      Template for config.py
├── requirements.txt       Python dependencies
├── tests/                 Automated tests (pytest)
├── requirements-dev.txt   Dependencies for development (pytest)
├── LICENSE                MIT license
└── main.py                Early terminal prototype
```

## API routes

| Method | Route | Description |
|---|---|---|
| GET | `/search?q=<title>` | Search TMDB, up to 5 films |
| GET | `/history` | The full watch history |
| POST | `/history` | Add a film to the history |
| DELETE | `/history/<id>` | Remove a film from the history |
| GET | `/recommendations` | Recommendations based on the history |

## License

MIT. See [LICENSE](LICENSE).

## Credits

This product uses the TMDB API but is not endorsed or certified by TMDB.