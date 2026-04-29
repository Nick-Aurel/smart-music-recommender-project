from src.evaluation import evaluate_recommendations


def test_evaluate_recommendations_reports_expected_metrics():
    user = {"genre": "pop", "mood": "happy", "energy": 0.8}
    recs = [
        ({"genre": "pop", "mood": "happy", "energy": 0.82}, 5.1, "match"),
        ({"genre": "pop", "mood": "intense", "energy": 0.77}, 4.4, "match"),
        ({"genre": "edm", "mood": "happy", "energy": 0.88}, 4.0, "match"),
    ]

    report = evaluate_recommendations(user, recs)

    assert report["count"] == 3
    assert report["genre_hit_rate"] == 2 / 3
    assert report["mood_hit_rate"] == 2 / 3
    assert 0.0 <= report["confidence"] <= 1.0
    assert report["avg_energy_error"] < 0.15


def test_evaluate_recommendations_handles_empty_results():
    report = evaluate_recommendations({"energy": 0.5}, [])

    assert report["count"] == 0
    assert report["confidence"] == 0.0
    assert "no recommendations returned" in report["warnings"]
