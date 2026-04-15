## Reflection: Comparing Recommendation Outputs

This file compares recommendation outputs across different user profiles, focusing on what changed and why it makes sense given the scoring rules (genre match, mood match, energy closeness, and acoustic preference).

### User profiles tested (from `src/main.py`)

- **High-Energy Pop (happy)**: `{"genre":"pop","mood":"happy","energy":0.85,"likes_acoustic":False,...}`
- **Chill Lofi (focused)**: `{"genre":"lofi","mood":"focused","energy":0.35,"likes_acoustic":True,...}`
- **Intense Rock**: `{"genre":"rock","mood":"intense","energy":0.95,"likes_acoustic":False,...}`
- **Edge case: Conflicting (sad + very high energy)**: `{"genre":"pop","mood":"sad","energy":0.95,"likes_acoustic":False}`
- **Edge case: Sparse prefs (only energy)**: `{"energy":0.6}`

---

## Pairwise comparisons (what changed and why)

### High-Energy Pop (happy) vs Chill Lofi (focused)

- **What changed**: The Pop profile ranked high-energy, non-acoustic songs near the top (ex: pop tracks like “Sunrise City” / “Gym Hero”), while the Lofi profile ranked lofi tracks and more acoustic songs at the top (ex: “Focus Flow,” “Library Rain,” “Midnight Coding”).
- **Why it makes sense**: The Pop profile gets strong **genre** and **mood** boosts when labels match (“pop” + “happy”) and also rewards being close to **energy 0.85**. The Lofi profile shifts toward lower-energy songs near **energy 0.35** and gets an extra boost when **acousticness** is high (because `likes_acoustic=True`).

### Chill Lofi (focused) vs Intense Rock

- **What changed**: Lofi outputs favored low/medium energy and acoustic tracks, but Rock outputs favored very high-energy tracks and “intense” mood when available (ex: “Storm Runner”).
- **Why it makes sense**: The Rock profile’s target energy is very high (\(\approx 0.95\)), so even songs from other genres can rise if their energy is close. Meanwhile, the Lofi profile’s acoustic preference actively rewards tracks with high acousticness and penalizes “non-acoustic” matches by not granting that +0.5.

### High-Energy Pop (happy) vs Intense Rock

- **What changed**: Both profiles often surface high-energy tracks, but Pop is more likely to rank “pop” songs higher, while Rock is more likely to rank “rock/intense” songs higher *when present*.
- **Why it makes sense**: Both profiles share a preference for high energy, so “energy closeness” is a strong shared signal. The difference comes from the categorical boosts: Pop gets +points for `"pop"` and `"happy"`, while Rock gets +points for `"rock"` and `"intense"`.

### High-Energy Pop (happy) vs Conflicting (sad + very high energy)

- **What changed**: For the conflicting profile, the system did not meaningfully reward mood, and recommendations leaned heavily on **genre + energy** (and sometimes only energy).
- **Why it makes sense**: The catalog does not contain many (or any) songs labeled `"sad"`, so the “mood match” condition rarely triggers. In that situation, the recommender behaves like a fallback: it uses the signals that *do* exist (genre and energy), which can lead to recommendations that feel “close” in vibe/energy but miss the requested mood.

### Chill Lofi (focused) vs Sparse prefs (only energy)

- **What changed**: With sparse preferences, results became mostly “closest energy wins,” and the output included many different genres/moods. With the Lofi profile, results concentrated around lofi + acoustic tracks.
- **Why it makes sense**: When only energy is provided, the recommender can’t apply genre/mood matching because those preference keys are missing/empty, so the score is dominated by energy similarity (plus the default non-acoustic/acoustic preference behavior). With the full Lofi profile, multiple features agree (genre + energy + acousticness), so the top results become much more consistent and specific.

---

## Notes on a simple “experiment” (sensitivity)

In `src/main.py`, I also ran the same profiles under multiple scoring modes (`balanced`, `genre_first`, `mood_first`, `energy_focused`) to see how changing weights shifts rankings.

- **When genre weight increases (`genre_first`)**: songs with the exact genre label move upward, even if their mood/energy is slightly worse.
- **When mood weight increases (`mood_first`)**: songs sharing the exact mood label move upward (ex: “happy” songs rise for the Pop profile), sometimes overtaking closer-energy matches.
- **When energy weight increases (`energy_focused`)**: high-energy matches dominate and cross-genre songs can appear more often because energy similarity outweighs label mismatches.

Overall, this showed that the recommender is very sensitive to which feature gets the highest weight, and that missing labels (like a requested mood not present in the dataset) can cause the system to rely on other features and produce repetitive or unexpected results.

