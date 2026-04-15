from __future__ import annotations

import csv
from typing import List, Dict, Tuple, Any, Iterable
from dataclasses import dataclass

SCORING_MODES = ("balanced", "genre_first", "mood_first", "energy_focused")


@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float

@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool

class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        self.songs = songs

    def recommend(self, user: UserProfile, k: int = 5, mode: str = "balanced") -> List[Song]:
        """Return the top-k songs for the given user."""
        base_scored: List[Tuple[Song, float, List[str]]] = []
        for song in self.songs:
            score, reasons = _score_song_obj(user, song, mode=mode)
            base_scored.append((song, score, reasons))

        chosen = _select_with_diversity_penalty_song(
            base_scored, k=k, artist_penalty=0.6, genre_penalty=0.35
        )
        return [song for song, _score, _reasons in chosen]

    def explain_recommendation(self, user: UserProfile, song: Song, mode: str = "balanced") -> str:
        """Explain why a song fits the user profile."""
        _score, reasons = _score_song_obj(user, song, mode=mode)
        return "; ".join(reasons) if reasons else "No strong matches, but included for variety."

def _coerce_user_prefs(user_prefs: Dict[str, Any]) -> Dict[str, Any]:
    """
    Normalize CLI-style user prefs into canonical keys.

    Accepts either:
    - {"genre","mood","energy"} (starter)
    - {"favorite_genre","favorite_mood","target_energy","likes_acoustic"} (preferred)
    """
    favorite_genre = user_prefs.get("favorite_genre", user_prefs.get("genre", ""))
    favorite_mood = user_prefs.get("favorite_mood", user_prefs.get("mood", ""))
    target_energy = user_prefs.get("target_energy", user_prefs.get("energy", 0.5))
    likes_acoustic = bool(user_prefs.get("likes_acoustic", False))
    preferred_decade = user_prefs.get("preferred_decade")
    prefers_instrumental = user_prefs.get("prefers_instrumental")
    target_loudness_db = user_prefs.get("target_loudness_db")
    favorite_tags = user_prefs.get("favorite_tags")

    return {
        "favorite_genre": str(favorite_genre).strip().lower(),
        "favorite_mood": str(favorite_mood).strip().lower(),
        "target_energy": float(target_energy),
        "likes_acoustic": likes_acoustic,
        "preferred_decade": int(preferred_decade) if preferred_decade is not None else None,
        "prefers_instrumental": (
            bool(prefers_instrumental) if prefers_instrumental is not None else None
        ),
        "target_loudness_db": (
            float(target_loudness_db) if target_loudness_db is not None else None
        ),
        "favorite_tags": (
            [str(t).strip().lower() for t in favorite_tags]
            if isinstance(favorite_tags, list)
            else (
                [s.strip().lower() for s in str(favorite_tags).split(",") if s.strip()]
                if favorite_tags
                else []
            )
        ),
    }


def _mode_weights(mode: str) -> Dict[str, float]:
    m = (mode or "balanced").strip().lower()
    if m not in SCORING_MODES:
        m = "balanced"
    if m == "genre_first":
        return {"genre": 3.0, "mood": 0.75, "energy": 1.5}
    if m == "mood_first":
        return {"genre": 1.25, "mood": 2.0, "energy": 1.5}
    if m == "energy_focused":
        return {"genre": 1.0, "mood": 1.0, "energy": 3.0}
    return {"genre": 2.0, "mood": 1.0, "energy": 2.0}


def _score_song_dict(
    user: Dict[str, Any], song: Dict[str, Any], *, mode: str = "balanced"
) -> Tuple[float, List[str]]:
    """Score a song dict against a (normalized) user dict, returning (score, reasons)."""
    weights = _mode_weights(mode)
    score = 0.0
    reasons: List[str] = []

    # Genre and mood matches
    if user["favorite_genre"] and song.get("genre", "").lower() == user["favorite_genre"]:
        score += weights["genre"]
        reasons.append(f"genre match (+{weights['genre']:.2f})")
    if user["favorite_mood"] and song.get("mood", "").lower() == user["favorite_mood"]:
        score += weights["mood"]
        reasons.append(f"mood match (+{weights['mood']:.2f})")

    # Energy similarity (0..energy_weight)
    try:
        song_energy = float(song.get("energy", 0.0))
    except (TypeError, ValueError):
        song_energy = 0.0
    energy_diff = abs(song_energy - float(user["target_energy"]))
    energy_points = weights["energy"] * (1.0 - energy_diff)
    if energy_points < 0.0:
        energy_points = 0.0
    if energy_points > weights["energy"]:
        energy_points = weights["energy"]
    score += energy_points
    reasons.append(f"energy close to target (+{energy_points:.2f})")

    # Acoustic preference (simple threshold)
    try:
        acousticness = float(song.get("acousticness", 0.0))
    except (TypeError, ValueError):
        acousticness = 0.0
    is_acoustic = acousticness >= 0.6
    if user["likes_acoustic"] and is_acoustic:
        score += 0.5
        reasons.append("acoustic preference match (+0.5)")
    elif (not user["likes_acoustic"]) and (not is_acoustic):
        score += 0.5
        reasons.append("non-acoustic preference match (+0.5)")

    # Optional advanced features (Challenge 1)
    preferred_decade = user.get("preferred_decade")
    if preferred_decade is not None:
        try:
            decade = int(song.get("release_decade"))
        except (TypeError, ValueError):
            decade = None
        if decade == preferred_decade:
            score += 0.75
            reasons.append("release decade match (+0.75)")

    prefers_instrumental = user.get("prefers_instrumental")
    if prefers_instrumental is not None:
        try:
            instrumentalness = float(song.get("instrumentalness", 0.0))
        except (TypeError, ValueError):
            instrumentalness = 0.0
        instrumental = instrumentalness >= 0.6
        if prefers_instrumental and instrumental:
            score += 0.5
            reasons.append("instrumental preference match (+0.5)")
        elif (not prefers_instrumental) and (not instrumental):
            score += 0.25
            reasons.append("vocal preference match (+0.25)")

    target_loudness_db = user.get("target_loudness_db")
    if target_loudness_db is not None:
        try:
            loudness = float(song.get("loudness_db", -12.0))
        except (TypeError, ValueError):
            loudness = -12.0
        diff = abs(loudness - float(target_loudness_db))
        loud_points = 0.75 * (1.0 - min(diff, 12.0) / 12.0)
        score += loud_points
        reasons.append(f"loudness close to target (+{loud_points:.2f})")

    favorite_tags: List[str] = user.get("favorite_tags", [])
    if favorite_tags:
        tags_raw = str(song.get("mood_tags", ""))
        tags = {t.strip().lower() for t in tags_raw.split("|") if t.strip()}
        overlap = [t for t in favorite_tags if t in tags]
        if overlap:
            tag_points = min(0.75, 0.25 * len(overlap))
            score += tag_points
            reasons.append(f"tag match ({', '.join(overlap[:3])}) (+{tag_points:.2f})")

    return score, reasons


def _score_song_obj(
    user: UserProfile, song: Song, *, mode: str = "balanced"
) -> Tuple[float, List[str]]:
    """Score a Song against a UserProfile, returning (score, reasons)."""
    user_dict = {
        "favorite_genre": user.favorite_genre.strip().lower(),
        "favorite_mood": user.favorite_mood.strip().lower(),
        "target_energy": float(user.target_energy),
        "likes_acoustic": bool(user.likes_acoustic),
    }
    song_dict = {
        "genre": song.genre,
        "mood": song.mood,
        "energy": song.energy,
        "acousticness": song.acousticness,
    }
    return _score_song_dict(user_dict, song_dict, mode=mode)


def _select_with_diversity_penalty_dict(
    scored: Iterable[Tuple[Dict[str, Any], float, List[str]]],
    *,
    k: int,
    artist_penalty: float,
    genre_penalty: float,
) -> List[Tuple[Dict[str, Any], float, List[str]]]:
    """
    Greedy selection that applies a penalty when an artist/genre already appears in chosen items.
    This encourages diversity in the final top-k.
    """
    pool = list(scored)
    chosen: List[Tuple[Dict[str, Any], float, List[str]]] = []
    used_artists: set[str] = set()
    used_genres: set[str] = set()

    while pool and len(chosen) < k:
        best_idx = 0
        best_adjusted = float("-inf")
        for i, (song, base_score, _reasons) in enumerate(pool):
            penalty = 0.0
            artist = str(song.get("artist", "")).strip().lower()
            genre = str(song.get("genre", "")).strip().lower()
            if artist and artist in used_artists:
                penalty += artist_penalty
            if genre and genre in used_genres:
                penalty += genre_penalty
            adjusted = base_score - penalty
            if adjusted > best_adjusted:
                best_adjusted = adjusted
                best_idx = i

        song, base_score, reasons = pool.pop(best_idx)
        penalty = 0.0
        artist = str(song.get("artist", "")).strip().lower()
        genre = str(song.get("genre", "")).strip().lower()
        if artist and artist in used_artists:
            penalty += artist_penalty
        if genre and genre in used_genres:
            penalty += genre_penalty
        final_score = base_score - penalty
        final_reasons = list(reasons)
        if penalty > 0:
            final_reasons.append(f"diversity penalty (-{penalty:.2f})")

        if artist:
            used_artists.add(artist)
        if genre:
            used_genres.add(genre)
        chosen.append((song, final_score, final_reasons))

    return chosen


def _select_with_diversity_penalty_song(
    scored: Iterable[Tuple[Song, float, List[str]]],
    *,
    k: int,
    artist_penalty: float,
    genre_penalty: float,
) -> List[Tuple[Song, float, List[str]]]:
    """Same as dict version, but for Song objects."""
    pool = list(scored)
    chosen: List[Tuple[Song, float, List[str]]] = []
    used_artists: set[str] = set()
    used_genres: set[str] = set()

    while pool and len(chosen) < k:
        best_idx = 0
        best_adjusted = float("-inf")
        for i, (song, base_score, _reasons) in enumerate(pool):
            penalty = 0.0
            artist = song.artist.strip().lower()
            genre = song.genre.strip().lower()
            if artist and artist in used_artists:
                penalty += artist_penalty
            if genre and genre in used_genres:
                penalty += genre_penalty
            adjusted = base_score - penalty
            if adjusted > best_adjusted:
                best_adjusted = adjusted
                best_idx = i

        song, base_score, reasons = pool.pop(best_idx)
        penalty = 0.0
        artist = song.artist.strip().lower()
        genre = song.genre.strip().lower()
        if artist and artist in used_artists:
            penalty += artist_penalty
        if genre and genre in used_genres:
            penalty += genre_penalty
        final_score = base_score - penalty
        final_reasons = list(reasons)
        if penalty > 0:
            final_reasons.append(f"diversity penalty (-{penalty:.2f})")

        if artist:
            used_artists.add(artist)
        if genre:
            used_genres.add(genre)
        chosen.append((song, final_score, final_reasons))

    return chosen


def load_songs(csv_path: str) -> List[Dict[str, Any]]:
    """Load songs from CSV into a list of dicts (with numeric types)."""
    songs: List[Dict[str, Any]] = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            songs.append(
                {
                    "id": int(row["id"]),
                    "title": row["title"],
                    "artist": row["artist"],
                    "genre": row["genre"].strip().lower(),
                    "mood": row["mood"].strip().lower(),
                    "energy": float(row["energy"]),
                    "tempo_bpm": float(row["tempo_bpm"]),
                    "valence": float(row["valence"]),
                    "danceability": float(row["danceability"]),
                    "acousticness": float(row["acousticness"]),
                    "popularity": int(row.get("popularity", 0)),
                    "release_decade": int(row.get("release_decade", 0)),
                    "instrumentalness": float(row.get("instrumentalness", 0.0)),
                    "loudness_db": float(row.get("loudness_db", -12.0)),
                    "mood_tags": row.get("mood_tags", "").strip().lower(),
                }
            )
    return songs

def recommend_songs(
    user_prefs: Dict[str, Any],
    songs: List[Dict[str, Any]],
    k: int = 5,
    *,
    mode: str = "balanced",
) -> List[Tuple[Dict[str, Any], float, str]]:
    """Rank songs for a user and return (song, score, explanation) for top-k."""
    user = _coerce_user_prefs(user_prefs)

    scored: List[Tuple[Dict[str, Any], float, List[str]]] = []
    for song in songs:
        score, reasons = _score_song_dict(user, song, mode=mode)
        scored.append((song, score, reasons))

    chosen = _select_with_diversity_penalty_dict(
        scored, k=k, artist_penalty=0.6, genre_penalty=0.35
    )

    results: List[Tuple[Dict[str, Any], float, str]] = []
    for song, score, reasons in chosen:
        results.append((song, score, "; ".join(reasons)))
    return results
