from __future__ import annotations

from typing import Any, Dict, List, Tuple


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def evaluate_recommendations(
    user_prefs: Dict[str, Any],
    recommendations: List[Tuple[Dict[str, Any], float, str]],
) -> Dict[str, Any]:
    """
    Compute simple reliability metrics for top-k recommendations.

    The output is intentionally compact so it can be printed during normal app runs.
    """
    if not recommendations:
        return {
            "count": 0,
            "avg_score": 0.0,
            "genre_hit_rate": 0.0,
            "mood_hit_rate": 0.0,
            "avg_energy_error": 1.0,
            "unique_genres": 0,
            "confidence": 0.0,
            "warnings": ["no recommendations returned"],
        }

    n = len(recommendations)
    preferred_genre = str(
        user_prefs.get("favorite_genre", user_prefs.get("genre", ""))
    ).strip().lower()
    preferred_mood = str(
        user_prefs.get("favorite_mood", user_prefs.get("mood", ""))
    ).strip().lower()
    target_energy = _safe_float(user_prefs.get("target_energy", user_prefs.get("energy", 0.5)))

    avg_score = sum(score for _song, score, _exp in recommendations) / n
    genre_hits = 0
    mood_hits = 0
    energy_errors: List[float] = []
    genres: set[str] = set()

    for song, _score, _exp in recommendations:
        genre = str(song.get("genre", "")).strip().lower()
        mood = str(song.get("mood", "")).strip().lower()
        genres.add(genre)
        if preferred_genre and genre == preferred_genre:
            genre_hits += 1
        if preferred_mood and mood == preferred_mood:
            mood_hits += 1
        energy_errors.append(abs(_safe_float(song.get("energy"), 0.0) - target_energy))

    genre_hit_rate = genre_hits / n if preferred_genre else 0.0
    mood_hit_rate = mood_hits / n if preferred_mood else 0.0
    avg_energy_error = sum(energy_errors) / n

    # Confidence heuristic: weighted blend of categorical fit + energy fit.
    energy_component = max(0.0, 1.0 - avg_energy_error)
    confidence = 0.0
    confidence += 0.40 * genre_hit_rate if preferred_genre else 0.20
    confidence += 0.25 * mood_hit_rate if preferred_mood else 0.10
    confidence += 0.35 * energy_component
    confidence = min(1.0, max(0.0, confidence))

    warnings: List[str] = []
    if preferred_genre and genre_hits == 0:
        warnings.append("no genre matches in top recommendations")
    if preferred_mood and mood_hits == 0:
        warnings.append("no mood matches in top recommendations")
    if avg_energy_error > 0.30:
        warnings.append("energy alignment is weak")
    if len(genres) <= 1 and n >= 3:
        warnings.append("low genre diversity in top recommendations")

    return {
        "count": n,
        "avg_score": avg_score,
        "genre_hit_rate": genre_hit_rate,
        "mood_hit_rate": mood_hit_rate,
        "avg_energy_error": avg_energy_error,
        "unique_genres": len(genres),
        "confidence": confidence,
        "warnings": warnings,
    }
