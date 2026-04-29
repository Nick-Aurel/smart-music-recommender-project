# 🎵 Music Recommender Simulation

## Project Summary

In this project you will build and explain a small music recommender system.

**Base project (Modules 1-3):** `ai110-module3show-musicrecommendersimulation-starter`  
The original project implemented a transparent, content-based recommender that scored songs from a fixed catalog using user preferences (genre, mood, energy, acousticness). This final version extends that base into a more complete applied AI system by adding richer features, multiple scoring modes, and an integrated reliability/evaluation layer with confidence and warning signals.

Your goal is to:

- Represent songs and a user "taste profile" as data
- Design a scoring rule that turns that data into recommendations
- Evaluate what your system gets right and wrong
- Reflect on how this mirrors real world AI recommenders

This version simulates a **transparent, content-based recommender**: given a small catalog of songs with audio/metadata features, it scores each song against a user “taste profile,” ranks songs by total score, and returns the top \(k\) recommendations along with short, human-readable reasons for why each song ranked highly.

---

## How The System Works

Real-world music platforms often combine multiple strategies:

- **Collaborative filtering**: uses patterns across many users (likes, skips, playlists, watch time) to infer “people like you also liked…”
- **Content-based filtering**: uses attributes of items themselves (genre, mood, tempo, audio features) to match items to a user’s stated or inferred preferences

This project focuses on a **content-based** approach so the logic is easy to inspect. For each song, the system computes a weighted score based on how well the song matches the user’s preferred genre/mood and how close numeric features (like energy) are to the user’s target. Then it sorts the full catalog by score and returns the top results.

### System architecture diagram

```mermaid
flowchart LR
    %% ---------- Inputs ----------
    U[User Preferences]
    C[(Song Catalog CSV)]

    %% ---------- Core system ----------
    subgraph CORE[Recommender Core]
        N[Normalize Profile]
        L[Load Song Features]
        S[Score Songs]
        D[Rank + Diversify]
        R[Top-K Results + Explanations]
        N --> S
        L --> S
        S --> D --> R
    end

    %% ---------- Reliability ----------
    subgraph REL[Reliability & Guardrails]
        E[Evaluate Output Quality<br/>genre/mood hit rate,<br/>energy error, confidence]
        W[Confidence + Warning Flags]
        E --> W
    end

    %% ---------- Human loop ----------
    subgraph HIL[Human-in-the-Loop]
        H[Human Review]
        T[Tune Weights & Profiles]
        H --> T
    end

    %% ---------- Main flow ----------
    U --> N
    C --> L
    R --> E
    W --> H
    T -. update scoring config .-> S

    %% ---------- Visual styles ----------
    classDef input fill:#eaf4ff,stroke:#3b82f6,stroke-width:1px,color:#0f172a
    classDef core fill:#eefcf3,stroke:#22c55e,stroke-width:1px,color:#052e16
    classDef eval fill:#fff7ed,stroke:#f97316,stroke-width:1px,color:#431407
    classDef human fill:#f5f3ff,stroke:#8b5cf6,stroke-width:1px,color:#2e1065
    classDef data fill:#f8fafc,stroke:#64748b,stroke-width:1px,color:#0f172a

    class U input
    class C data
    class N,L,S,D,R core
    class E,W eval
    class H,T human
```

This diagram shows the main components, end-to-end data flow, and where human/testing feedback loops into tuning.
Diagram source is also saved at `assets/system_architecture.mmd` for easy export to PNG.
Static PNG export: `assets/system_architecture.png`.

![System architecture diagram](assets/system_architecture.png)

Some prompts to answer:

- What features does each `Song` use in your system
  - For example: genre, mood, energy, tempo
- What information does your `UserProfile` store
- How does your `Recommender` compute a score for each song
- How do you choose which songs to recommend

You can include a simple diagram or bullet list if helpful.

### Features used in this simulation

- **`Song` features** (from `data/songs.csv` / `src/recommender.py`)
  - `genre`, `mood`
  - Numeric audio features: `energy`, `tempo_bpm`, `valence`, `danceability`, `acousticness`
- **`UserProfile` features** (from `src/recommender.py`)
  - `favorite_genre`, `favorite_mood`
  - `target_energy`
  - `likes_acoustic` (a simple boolean preference)

### Phase 2 plan: user profile + algorithm recipe (weights)

Example taste profile (the “target” the recommender tries to match):

```python
user_profile_example = {
  "favorite_genre": "pop",
  "favorite_mood": "happy",
  "target_energy": 0.8,
  "likes_acoustic": False,
}
```

Algorithm recipe (weighted scoring idea):

- **Genre match**: +2.0 points if `song.genre == user.favorite_genre`
- **Mood match**: +1.0 point if `song.mood == user.favorite_mood`
- **Energy similarity**: add up to +2.0 points based on closeness to the target:
  - \( \text{energy_points} = 2.0 \times (1 - |song.energy - user.target\_energy|) \)
- **Acoustic preference**:
  - if `user.likes_acoustic` and `song.acousticness >= 0.6`: +0.5
  - if not `user.likes_acoustic` and `song.acousticness < 0.6`: +0.5

Expected bias/limitation (up front):

- This scoring can **over-prioritize genre labels** and can under-recommend “cross-genre” songs that match the vibe numerically (energy/valence) but don’t share the exact genre string.

---

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m src.main
```

### Running Tests

Run the starter tests with:

```bash
pytest
```

Current tests include recommendation behavior and evaluation metrics:

- `tests/test_recommender.py`
- `tests/test_evaluation.py`

### Reliability/Evaluation summary

The app now includes built-in reliability reporting during normal runs:

- `genre_hit_rate`
- `mood_hit_rate`
- `avg_energy_error`
- `confidence` (0-1)
- warnings for poor alignment or low diversity

This is integrated in the main execution flow (`python -m src.main`), not only in a standalone script.

### Observed reliability results (latest run)

From a recent full run in `applied-ai-system-final`:

![Reliability metrics shown in terminal output](assets/phase4_reliability_output.png)

- **High-Energy Pop (balanced):** `confidence=0.59`, `genre_hit_rate=0.40`, `mood_hit_rate=0.40`, `avg_energy_error=0.07`, `unique_genres=4`
- **Chill Lofi (balanced):** `confidence=0.63`, `genre_hit_rate=0.60`, `mood_hit_rate=0.20`, `avg_energy_error=0.04`, `unique_genres=3`
- **Sparse prefs: only energy:** `confidence=0.62`, `genre_hit_rate=0.00`, `mood_hit_rate=0.00`, `avg_energy_error=0.09`, `unique_genres=5`

Interpretation:

- Confidence increases when multiple requested preferences are represented in the catalog and reflected in top-k results.
- Very low average energy error across these cases indicates strong numeric alignment on energy targets.
- Sparse preference inputs can still yield useful recommendations, but categorical hit rates remain zero by design.

---

## Experiments You Tried

Use this section to document the experiments you ran. For example:

- What happened when you changed the weight on genre from 2.0 to 0.5
- What happened when you added tempo or valence to the score
- How did your system behave for different types of users

### Optional extensions I implemented

- **Diversity penalty**: when selecting the final top \(k\), the recommender applies a small score penalty if a candidate song would repeat an artist or genre already present in the recommendations. This helps avoid “5 songs that are all basically the same.”
- **Visual summary table**: the CLI prints a simple ASCII table (rank/title/artist/score/reasons) to make results easier to scan.
- **Advanced song features**: expanded `data/songs.csv` with additional attributes (`popularity`, `release_decade`, `instrumentalness`, `loudness_db`, `mood_tags`) and added scoring rules that can use optional user preferences like `preferred_decade`, `prefers_instrumental`, `target_loudness_db`, and `favorite_tags`.
- **Multiple scoring modes**: added four ranking strategies (`balanced`, `genre_first`, `mood_first`, `energy_focused`) so you can see how changing weights shifts the top recommendations.
- **Integrated reliability report**: each profile run now computes quality signals (genre/mood hit rate, average energy error, confidence score, and warnings) to make evaluation part of normal execution.

### Phase 4 evaluation runs 

Below are example runs from `python -m src.main` using multiple user profiles, including a couple edge cases.

Screenshot example (High-Energy Pop, `balanced` mode):

![High-Energy Pop (balanced) terminal output](assets/phase4_high_energy_pop_balanced.png)

```text
======================================================================
Profile: High-Energy Pop (happy)
Prefs: {'genre': 'pop', 'mood': 'happy', 'energy': 0.85, 'likes_acoustic': False}
----------------------------------------------------------------------
Sunrise City — Neon Echo (pop, happy)
Score: 5.44
Because: genre match (+2.0); mood match (+1.0); energy close to target (+1.94); non-acoustic preference match (+0.5)

Gym Hero — Max Pulse (pop, intense)
Score: 4.34
Because: genre match (+2.0); energy close to target (+1.84); non-acoustic preference match (+0.5)

Rooftop Lights — Indigo Parade (indie pop, happy)
Score: 3.32
Because: mood match (+1.0); energy close to target (+1.82); non-acoustic preference match (+0.5)

======================================================================
Profile: Chill Lofi (focused)
Prefs: {'genre': 'lofi', 'mood': 'focused', 'energy': 0.35, 'likes_acoustic': True}
----------------------------------------------------------------------
Focus Flow — LoRoom (lofi, focused)
Score: 5.40
Because: genre match (+2.0); mood match (+1.0); energy close to target (+1.90); acoustic preference match (+0.5)

Library Rain — Paper Lanterns (lofi, chill)
Score: 4.50
Because: genre match (+2.0); energy close to target (+2.00); acoustic preference match (+0.5)

Midnight Coding — LoRoom (lofi, chill)
Score: 4.36
Because: genre match (+2.0); energy close to target (+1.86); acoustic preference match (+0.5)

======================================================================
Profile: Intense Rock
Prefs: {'genre': 'rock', 'mood': 'intense', 'energy': 0.95, 'likes_acoustic': False}
----------------------------------------------------------------------
Storm Runner — Voltline (rock, intense)
Score: 5.42
Because: genre match (+2.0); mood match (+1.0); energy close to target (+1.92); non-acoustic preference match (+0.5)

Gym Hero — Max Pulse (pop, intense)
Score: 3.46
Because: mood match (+1.0); energy close to target (+1.96); non-acoustic preference match (+0.5)

Neon Drop — Kinetik Vow (edm, euphoric)
Score: 2.50
Because: energy close to target (+2.00); non-acoustic preference match (+0.5)

======================================================================
Profile: Conflicting: very high energy + sad mood
Prefs: {'genre': 'pop', 'mood': 'sad', 'energy': 0.95, 'likes_acoustic': False}
----------------------------------------------------------------------
Gym Hero — Max Pulse (pop, intense)
Score: 4.46
Because: genre match (+2.0); energy close to target (+1.96); non-acoustic preference match (+0.5)

Sunrise City — Neon Echo (pop, happy)
Score: 4.24
Because: genre match (+2.0); energy close to target (+1.74); non-acoustic preference match (+0.5)

======================================================================
Profile: Sparse prefs: only energy
Prefs: {'energy': 0.6}
----------------------------------------------------------------------
Ocean Skank — Tide & Timber (reggae, carefree)
Score: 2.50
Because: energy close to target (+2.00); non-acoustic preference match (+0.5)

Velvet Heartbeat — Nova Rue (r&b, romantic)
Score: 2.40
Because: energy close to target (+1.90); non-acoustic preference match (+0.5)
```

### What looked right / what surprised me

- For **High-Energy Pop**, the top results were mostly high-energy tracks and a clear pop/happy match ranked first.
- For **Chill Lofi**, lofi tracks with high acousticness were consistently boosted, which matches the intended preference.
- For the **conflicting** profile (sad + very high energy), the system mostly ignored mood (because there is no `sad` mood in the dataset) and fell back to genre + energy, which is realistic behavior for a content-based system with missing labels.

---

## Limitations and Risks

Summarize some limitations of your recommender.

Examples:

- It only works on a tiny catalog
- It does not understand lyrics or language
- It might over favor one genre or mood

You will go deeper on this in your model card.

---

## Reflection

Read and complete:

- [**Model Card**](model_card.md)
- [**Reflection comparisons (profile outputs)**](reflection.md)

What I learned is that recommendation is mostly **turning preferences into a score and then ranking**. Even with a small set of rules (genre match, mood match, and “energy closeness”), the results can feel personalized because the system consistently rewards whatever it can measure from the data.

I also saw how bias can show up through **missing labels and limited catalogs**: if a user asks for a mood that isn’t represented (like “sad”), that preference effectively gets ignored and the system falls back to other signals, which can cause repetitive results and “filter bubble” behavior over time.

---

## Demo Walkthrough (Submission Requirement)

Add your Loom walkthrough URL here once recorded:

`TODO: https://www.loom.com/share/<your-video-id>`

The walkthrough should show:

- 2-3 end-to-end example inputs and outputs
- AI feature behavior (content-based ranking + reliability report)
- at least one edge case and resulting warnings/confidence behavior
