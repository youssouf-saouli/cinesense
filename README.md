<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-dark.png"><img src="docs/brand/logo-light.png" alt="CineSense logo" height="64"></picture></p>

# CineSense — AI movie reviews with sentiment analysis

**English** | [Français](README.fr.md)

> Full-stack movie catalogue where users rate, review and favorite films, with automatic NLP sentiment analysis of every review.

**[Open the site](https://cinesense-reviews.vercel.app)**, no signup: type any username (e.g. `demo`) in the top bar and click *Log in*.

The demo already contains 10 movies, one per genre, with ratings and reviews. Anything visitors add is temporary: the demo returns to its original state automatically, so it always stays clean.

![Screenshot](docs/screenshots/home-desktop-en-dark.png)

## Features
- Polished dark UI, EN/FR language toggle, responsive
- Movie catalogue with search and genre filters, detail page, add-movie form for the owner
- Ratings (1-5) with history, favorites, reviews, review reporting with auto-hide
- Sentiment analysis of reviews (positive / neutral / negative) with a chart per movie
- Personalized recommendations and top-rated movies
- Passwordless JWT login (username only, demo-friendly: it shows who acts, it does not prove who you are)
- Input validation against XSS / injection, 75 pytest tests, including every write route tried as nobody and as another user
- Demo data seeded automatically on first start

## Tech stack
Python 3, Flask, Flask-SQLAlchemy, SQLite, PyJWT, React 18, Vite, React Router, pytest. Optional: HuggingFace Transformers (DistilBERT).

### Sentiment: measured, not guessed

| Model | English (300 sentences) | French (1,000 reviews) | "Neutral" answers (EN / FR) |
|---|---|---|---|
| Always "positive" | 55 % | 48 % | 0 % |
| Word list, first version | 40 % | 32 % | 56 % / 52 % |
| Word list, repaired | 40 % | 35 % | 56 % / 49 % |
| **TF-IDF + logistic regression, with negation (used)** | **70 %** | **83 %** | 10 % / 10 % |

Share of right answers on film reviews never seen before; "neutral" counts as not right, because the data only has positive and negative. Neutral reviews were therefore never checked. On 28 invented sentences with a negation, the model is right 68 % of the time: it still fails on some.

The weights (`backend/sentiment_model.json`, 1 MB) run in plain Python: no scikit-learn on the server. Everything can be redone with `tools/train_sentiment.py`. Data: Sentiment Labelled Sentences (Kotzias et al., 2015, UCI, CC BY 4.0) and Allociné reviews (T. Blard, 2020, published under MIT). No review from these datasets is stored here.

For DistilBERT locally (English only): `pip install -r backend/requirements-ml.txt` and `SENTIMENT_BACKEND=transformers` in `.env`.

## Run locally
- Windows: double-click `scripts\run.bat`
- macOS / Linux: `scripts/run.sh`

Then open http://localhost:5173. Step-by-step guide and troubleshooting: [INSTALL.md](docs/INSTALL.md) ([français](docs/INSTALL.fr.md)).

Tests: `pip install -r backend/requirements-dev.txt && python -m pytest`

## Deployment
`vercel.json` deploys the React build as a static site and the Flask API as a Python serverless function under `/api`.
The key that signs the login tokens is made by each build (see [INSTALL.md](docs/INSTALL.md)): nobody has to copy it.
On Vercel the SQLite database lives in `/tmp` and is recreated with the demo movies whenever the server restarts.

## API Endpoints

### Users
| Method | Route | Description |
|--------|-------|-------------|
| GET | `/users` | List all users (admin) |
| GET | `/users/:id` | Get user by ID (admin) |
| POST | `/users` | Create user (admin) |
| PUT | `/users/:id` | Update user (admin) |
| DELETE | `/users/:id` | Delete user, cascade (admin) |
| GET | `/users/:id/stats` | User activity summary |

### Movies
| Method | Route | Description |
|--------|-------|-------------|
| GET | `/movies` | List movies (filter: `genre`, `release_year`) |
| GET | `/movies/:id` | Get movie by ID |
| POST | `/movies` | Create movie (admin) |
| PUT | `/movies/:id` | Update movie (admin) |
| DELETE | `/movies/:id` | Delete movie, cascade (admin) |
| GET | `/movies/top-rated` | Top-rated movies (min_votes param) |
| GET | `/movies/:id/summary` | Full movie summary |
| GET | `/movies/recommendations/:user_id` | Personalized recommendations |

### Favorites / Ratings / Reviews

Every write needs a token, and acts only for the owner of that token. A `user_id` in the body is ignored.

| Method | Route | Description | Auth |
|--------|-------|-------------|------|
| GET | `/favorites/:user_id` | User's favorites | ❌ |
| POST | `/favorites` | Add favorite | ✅ |
| DELETE | `/favorites` | Remove favorite | ✅ |
| GET | `/ratings/:user_id` | User's ratings | ❌ |
| POST | `/ratings` | Create rating (1-5) | ✅ |
| PUT | `/ratings` | Smart update (with history) | ✅ |
| DELETE | `/ratings` | Delete rating | ✅ |
| GET | `/reviews/:movie_id` | Movie reviews + sentiments | ❌ |
| POST | `/reviews` | Create review | ✅ |
| PUT | `/reviews/:review_id` | Update own review | ✅ |
| DELETE | `/reviews/:review_id` | Delete own review | ✅ |
| POST | `/reviews/:review_id/report` | Report review | ✅ |

### Sentiment Analysis (NLP)
| Method | Route | Description |
|--------|-------|-------------|
| POST | `/sentiment` | Analyze text sentiment |

> `GET /reviews/:movie_id` also returns the sentiment of each review and the totals `{ positive, neutral, negative }` for the chart.


All routes are served under `/api` in the browser (e.g. `/api/movies`).

## Movie posters & credits

The demo catalogue uses 10 real films. Posters are **not stored in this repository**: each movie keeps only its TMDB `poster_path`, and the browser loads the image directly from TMDB's CDN (`https://image.tmdb.org/t/p/<size><poster_path>`) with a responsive `srcset` (w185–w780), lazy loading and a generated placeholder/fallback. No API key is needed to display them.

This product uses the TMDB API but is not endorsed or certified by TMDB. Poster artwork is © its respective studios/distributors and is shown for non-commercial, illustrative purposes only. Synopses are original summaries written for this project.

## Author
**Youssouf SAOULI** - [LinkedIn](https://www.linkedin.com/in/youssouf-saouli) - [GitHub](https://github.com/youssouf-saouli)

License: [MIT](LICENSE)
