# tests/test_recommender.py
#
# Tests for the recommendation engine (recommender.py).
#
# They never call TMDB: get_recommendations is replaced by a fake that
# returns made-up lists. That keeps the tests fast and independent of
# internet access and of TMDB's data changing over time.
#
# Run with: pytest

import pytest

import recommender
from recommender import recommend, MIN_VOTE_COUNT


def film(movie_id, rating=7.0, votes=1000):
    """Builds a fake TMDB movie with only the fields the engine reads."""
    return {
        "id": movie_id,
        "title": f"Film {movie_id}",
        "vote_average": rating,
        "vote_count": votes,
    }


@pytest.fixture
def fake_tmdb(monkeypatch):
    """
    Replaces get_recommendations with a fake that reads from a dictionary:
        { history film id: [films TMDB "recommends" for it] }

    Each test fills the dictionary with the scenario it needs.
    monkeypatch undoes the replacement when the test ends.
    """
    fake_lists = {}

    # The fake must replace the name inside recommender, because that's
    # where recommend() looks it up: "from tmdb import get_recommendations"
    # made a copy of the name in recommender's own namespace.
    monkeypatch.setattr(
        recommender,
        "get_recommendations",
        lambda movie_id: fake_lists.get(movie_id, []),
    )
    return fake_lists


def test_empty_history_returns_no_recommendations(fake_tmdb):
    assert recommend([]) == []


def test_counts_one_vote_per_history_film(fake_tmdb):
    # Film 100 is recommended by both history films, film 200 by only one
    fake_tmdb[1] = [film(100), film(200)]
    fake_tmdb[2] = [film(100)]

    results = recommend([film(1), film(2)])

    assert results[0]["id"] == 100
    assert results[0]["score"] == 2
    assert results[0]["because"] == ["Film 1", "Film 2"]
    assert results[1]["id"] == 200
    assert results[1]["score"] == 1


def test_more_votes_beat_a_higher_rating(fake_tmdb):
    # 100 has 2 votes and a low rating, 200 has 1 vote and a high rating
    fake_tmdb[1] = [film(100, rating=6.0), film(200, rating=9.5)]
    fake_tmdb[2] = [film(100, rating=6.0)]

    results = recommend([film(1), film(2)])

    assert [m["id"] for m in results] == [100, 200]


def test_rating_breaks_ties(fake_tmdb):
    # Same number of votes: the higher rating comes first
    fake_tmdb[1] = [film(100, rating=6.0), film(200, rating=8.0)]

    results = recommend([film(1)])

    assert [m["id"] for m in results] == [200, 100]


def test_skips_films_already_watched(fake_tmdb):
    # History film 2 shows up among film 1's recommendations
    fake_tmdb[1] = [film(2), film(100)]

    results = recommend([film(1), film(2)])

    assert [m["id"] for m in results] == [100]


def test_skips_films_with_few_ratings(fake_tmdb):
    fake_tmdb[1] = [
        film(100, votes=MIN_VOTE_COUNT - 1),  # one rating short: skipped
        film(200, votes=MIN_VOTE_COUNT),      # exactly the minimum: kept
    ]

    results = recommend([film(1)])

    assert [m["id"] for m in results] == [200]


def test_respects_the_limit(fake_tmdb):
    fake_tmdb[1] = [film(i) for i in range(100, 130)]  # 30 films

    assert len(recommend([film(1)], limit=5)) == 5


def test_film_without_recommendations_does_not_break_the_others(fake_tmdb):
    # Film 2 has no list, as when TMDB fails for it
    fake_tmdb[1] = [film(100)]

    results = recommend([film(1), film(2)])

    assert [m["id"] for m in results] == [100]