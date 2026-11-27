# recommender.py
#
# The recommendation engine: turns the watch history into a ranked
# list of films to watch next.
#
# How it works, as a "vote" between the films in the history:
#   1. Fetch TMDB's recommendations for every film in the history
#   2. Count how many of those lists each recommended film appears in
#   3. Skip films already watched and films with too few ratings
#   4. Sort by number of votes, breaking ties by TMDB rating
#
# A film recommended by several films in the history is likely to match
# the user's taste as a whole, not just one film they watched.
#
# This file has no Flask or HTML code: it receives a list and returns
# a list, so it can be tested on its own in the terminal.
# Used by the /recommendations route in app.py.

from concurrent.futures import ThreadPoolExecutor

from tmdb import get_recommendations

# Films rated by fewer people than this are ignored. Their average is
# unreliable, and an obscure film rated 10 by two people would win every tie.
MIN_VOTE_COUNT = 200

# How many recommendations to return by default
DEFAULT_LIMIT = 10

# How many requests to TMDB can run at the same time.
# Enough to make the engine fast, low enough not to hit TMDB's rate limit.
MAX_PARALLEL_REQUESTS = 10


def recommend(history, limit=DEFAULT_LIMIT):
    """
    Builds a ranked list of recommendations from the watch history.

    Parameters:
        history (list): Movies from history.json, each with at least "id" and "title"
        limit (int): Maximum number of films to return

    Returns:
        list: Up to `limit` movie dictionaries in TMDB's raw format, best first,
              each with two extra keys:
                "score":   how many films in the history recommended it
                "because": the titles of those films
              An empty list if the history is empty.
    """

    # Ids of everything already watched. A set answers "is this id in it?"
    # instantly, instead of going through a list every time.
    watched_ids = {movie["id"] for movie in history}

    # For each recommended film, keyed by its TMDB id:
    candidates = {}  # id -> the film's data from TMDB
    because = {}     # id -> titles of the history films that recommended it

        # Step 1: fetch every film's recommendations in parallel.
    # Almost all the time is spent waiting for TMDB to answer, so instead
    # of waiting for one film at a time, up to MAX_PARALLEL_REQUESTS
    # requests wait together. executor.map works like map(): it returns
    # the results in the same order as the history.
    with ThreadPoolExecutor(max_workers=MAX_PARALLEL_REQUESTS) as executor:
        all_recommendations = list(executor.map(
            lambda movie: get_recommendations(movie["id"]),
            history
        ))

    # Step 2: collect the votes. zip pairs each history film with its own
    # list of recommendations, since both are in the same order.
    for movie, recommendations in zip(history, all_recommendations):
        for rec in recommendations:
            rec_id = rec["id"]

            # Step 3: skip films already watched or with too few ratings
            if rec_id in watched_ids:
                continue
            if rec.get("vote_count", 0) < MIN_VOTE_COUNT:
                continue

            candidates[rec_id] = rec
            # setdefault creates an empty list the first time a film shows up,
            # then we add the title of the history film that "voted" for it
            because.setdefault(rec_id, []).append(movie["title"])

            # Step 3: skip films already watched or with too few ratings
            if rec_id in watched_ids:
                continue
            if rec.get("vote_count", 0) < MIN_VOTE_COUNT:
                continue

            candidates[rec_id] = rec
            # setdefault creates an empty list the first time a film shows up,
            # then we add the title of the history film that "voted" for it
            because.setdefault(rec_id, []).append(movie["title"])

    # Step 4: sort by number of votes, then by rating, highest first.
    # The key returns a pair: Python compares the first item (votes) and
    # only looks at the second (rating) when the first one is a tie.
    ranked_ids = sorted(
        candidates,
        key=lambda rec_id: (len(because[rec_id]), candidates[rec_id].get("vote_average", 0)),
        reverse=True
    )

    results = []
    for rec_id in ranked_ids[:limit]:
        movie = candidates[rec_id]
        movie["score"] = len(because[rec_id])
        movie["because"] = because[rec_id]
        results.append(movie)

    return results