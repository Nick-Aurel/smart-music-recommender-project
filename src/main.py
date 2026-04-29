"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from src.recommender import load_songs, recommend_songs, SCORING_MODES
from src.evaluation import evaluate_recommendations


def _print_table(rows: list[list[str]]) -> None:
    if not rows:
        return
    widths = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
    for idx, r in enumerate(rows):
        line = " | ".join(r[i].ljust(widths[i]) for i in range(len(r)))
        print(line)
        if idx == 0:
            print("-+-".join("-" * w for w in widths))


def main() -> None:
    songs = load_songs("data/songs.csv")

    profiles = [
        (
            "High-Energy Pop (happy)",
            {
                "genre": "pop",
                "mood": "happy",
                "energy": 0.85,
                "likes_acoustic": False,
                "preferred_decade": 2020,
                "favorite_tags": "uplifting, summer",
                "target_loudness_db": -6.0,
            },
        ),
        (
            "Chill Lofi (focused)",
            {
                "genre": "lofi",
                "mood": "focused",
                "energy": 0.35,
                "likes_acoustic": True,
                "preferred_decade": 2010,
                "prefers_instrumental": True,
                "favorite_tags": ["study", "cozy"],
                "target_loudness_db": -15.0,
            },
        ),
        (
            "Intense Rock",
            {
                "genre": "rock",
                "mood": "intense",
                "energy": 0.95,
                "likes_acoustic": False,
                "preferred_decade": 2000,
                "target_loudness_db": -5.0,
                "favorite_tags": "driving, adrenaline",
            },
        ),
        # Edge/adversarial-ish profiles
        (
            "Conflicting: very high energy + sad mood",
            {"genre": "pop", "mood": "sad", "energy": 0.95, "likes_acoustic": False},
        ),
        (
            "Sparse prefs: only energy",
            {"energy": 0.6},
        ),
    ]

    modes = ["balanced", "genre_first", "mood_first", "energy_focused"]
    for m in modes:
        if m not in SCORING_MODES:
            raise ValueError(f"Unknown scoring mode: {m}")

    for name, user_prefs in profiles:
        for mode in modes:
            recommendations = recommend_songs(user_prefs, songs, k=5, mode=mode)

            print("\n" + "=" * 70)
            print(f"Profile: {name}")
            print(f"Mode: {mode}")
            print(f"Prefs: {user_prefs}")
            print("-" * 70)
            table = [["Rank", "Title", "Artist", "Genre", "Mood", "Score", "Top reasons"]]
            for i, (song, score, explanation) in enumerate(recommendations, start=1):
                short_reasons = explanation
                if len(short_reasons) > 70:
                    short_reasons = short_reasons[:67] + "..."
                table.append(
                    [
                        str(i),
                        song["title"],
                        song["artist"],
                        song["genre"],
                        song["mood"],
                        f"{score:.2f}",
                        short_reasons,
                    ]
                )
            _print_table(table)
            report = evaluate_recommendations(user_prefs, recommendations)
            print(
                "Reliability: "
                f"confidence={report['confidence']:.2f}, "
                f"genre_hit_rate={report['genre_hit_rate']:.2f}, "
                f"mood_hit_rate={report['mood_hit_rate']:.2f}, "
                f"avg_energy_error={report['avg_energy_error']:.2f}, "
                f"unique_genres={report['unique_genres']}"
            )
            if report["warnings"]:
                print("Warnings: " + "; ".join(report["warnings"]))
            print()


if __name__ == "__main__":
    main()
