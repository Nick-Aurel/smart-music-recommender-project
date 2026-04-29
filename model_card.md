# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name  

Give your model a short, descriptive name.  
Example: **VibeFinder 1.0**  

**VibeFinder 1.0 (Weighted Vibe Match)**

---

## 2. Intended Use  

Describe what your recommender is designed to do and who it is for. 

Prompts:  

- What kind of recommendations does it generate  
- What assumptions does it make about the user  
- Is this for real users or classroom exploration  

This system recommends the top 3–5 songs from a **small, fixed catalog** (`data/songs.csv`) based on a user’s preferred **genre**, **mood**, and **target energy**, plus a simple preference for **acoustic vs non-acoustic** songs.

It is intended for **classroom exploration** of how recommendation systems can turn item attributes into ranked suggestions. It assumes a user’s taste can be represented by a small number of fixed preferences and that those preferences are stable.

Non-intended use: this should **not** be used to make high-stakes decisions, to profile real users, or to claim anything about a person’s identity or mental state based on music taste. It also is not designed to be a production recommender because the catalog is tiny and the scoring rules are simplistic.

---

## 3. How the Model Works  

Explain your scoring approach in simple language.  

Prompts:  

- What features of each song are used (genre, energy, mood, etc.)  
- What user preferences are considered  
- How does the model turn those into a score  
- What changes did you make from the starter logic  

Avoid code here. Pretend you are explaining the idea to a friend who does not program.

For each song, the model adds up points from several “match checks.” If a song has the user’s favorite genre, it gets bonus points. If it has the user’s favorite mood, it gets additional points. For energy, the model gives more points to songs whose energy is **closer** to the user’s target (rather than always rewarding higher energy). Finally, it slightly boosts songs that match the user’s preference for acoustic vs non-acoustic tracks.

After every song gets a total score, the model sorts the catalog from highest to lowest score and returns the top results, along with short explanations of which matches contributed to the score.

---

## 4. Data  

Describe the dataset the model uses.  

Prompts:  

- How many songs are in the catalog  
- What genres or moods are represented  
- Did you add or remove data  
- Are there parts of musical taste missing in the dataset  

The dataset is a small CSV catalog with **18 songs**. It includes a mix of genres and moods (e.g., pop, lofi, rock, ambient, jazz, synthwave, hip hop, reggae, r&b, classical, edm, country, metal, k-pop) and numeric audio features such as energy and acousticness.

Because it is tiny and hand-authored, it cannot represent the full diversity of music or listener preferences. Important signals like lyrics, language, cultural context, and novelty are missing.

---

## 5. Strengths  

Where does your system seem to work well  

Prompts:  

- User types for which it gives reasonable results  
- Any patterns you think your scoring captures correctly  
- Cases where the recommendations matched your intuition  

The model is most useful when a user has **clear preferences** that exist in the dataset labels (e.g., “lofi + focused + low energy”). It tends to produce sensible results for “vibe”-style queries where energy and acousticness matter, and it is easy to explain because every score is a sum of a few human-readable rules.

---

## 6. Limitations and Bias 

Where the system struggles or behaves unfairly. 

Prompts:  

- Features it does not consider  
- Genres or moods that are underrepresented  
- Cases where the system overfits to one preference  
- Ways the scoring might unintentionally favor some users  

This system can over-prioritize exact **genre string matches** and under-recommend songs that might fit well numerically but are labeled differently (a simple “filter bubble” effect). If a mood or genre is missing (e.g., a user asks for “sad”), that preference effectively becomes ignored and the recommender falls back to other features.

Because the catalog is small, repeated recommendations are likely, and users with tastes outside the represented genres/moods will be poorly served.

---

## 7. Evaluation  

How you checked whether the recommender behaved as expected. 

Prompts:  

- Which user profiles you tested  
- What you looked for in the recommendations  
- What surprised you  
- Any simple tests or comparisons you ran  

I evaluated the recommender by running multiple user profiles and checking whether the top results matched the intended vibe. I also integrated a lightweight evaluator into the main app run (`src/evaluation.py`), so each run reports reliability signals automatically:

- **genre hit rate**: fraction of top-k recommendations that match requested genre
- **mood hit rate**: fraction of top-k recommendations that match requested mood
- **average energy error**: mean absolute difference from target energy
- **confidence score (0-1)**: combined heuristic based on categorical matches + energy alignment
- **warnings**: automatic flags when there are no genre/mood hits, weak energy alignment, or low genre diversity

- **High-energy pop (happy)**: a pop/happy track ranked first, followed by other high-energy non-acoustic songs.
- **Chill lofi (focused, likes acoustic)**: lofi tracks and high-acousticness tracks were boosted as expected.
- **Intense rock**: the rock/intense track ranked first, but other very high-energy tracks also appeared, showing that energy can dominate when genre/mood matches are rare.
- **Edge cases** (conflicting or sparse preferences): when a mood was missing from the catalog (“sad”), the system mostly ignored mood and relied on genre/energy, which exposed the dependence on available labels.

Example interpretation from these runs:

- Typical well-aligned profiles produced higher confidence and lower average energy error.
- Profiles with missing labels (for example, a mood not represented in the catalog) produced warnings and lower mood hit rate.

Observed metrics from a recent `python -m src.main` run:

- **High-Energy Pop (balanced):** confidence `0.59`, genre hit rate `0.40`, mood hit rate `0.40`, average energy error `0.07`, unique genres `4`
- **Chill Lofi (balanced):** confidence `0.63`, genre hit rate `0.60`, mood hit rate `0.20`, average energy error `0.04`, unique genres `3`
- **Sparse prefs (energy only):** confidence `0.62`, genre hit rate `0.00`, mood hit rate `0.00`, average energy error `0.09`, unique genres `5`

---

## 8. Future Work  

Ideas for how you would improve the model next.  

Prompts:  

- Additional features or preferences  
- Better ways to explain recommendations  
- Improving diversity among the top results  
- Handling more complex user tastes  

If I had more time, I would:

- Add support for **multiple numeric preferences** (valence/danceability ranges) and allow users to weight what matters most.
- Tune the current diversity penalty and confidence heuristic using a larger benchmark set.
- Improve explanations by showing a short per-feature breakdown and highlighting when a preference could not be satisfied (e.g., “no songs labeled ‘sad’ in the catalog”).

---

## 9. Personal Reflection  

A few sentences about your experience.  

Prompts:  

- What you learned about recommender systems  
- Something unexpected or interesting you discovered  
- How this changed the way you think about music recommendation apps  

Building a small recommender made it clearer how recommendation is fundamentally **ranking**: once you define a scoring rule, the “model” is mostly sorting. It was also interesting to see how missing labels (like an unrepresented mood) silently change the system’s behavior, which mirrors how real recommenders can steer users based on what data is available rather than what the user actually wants.

Using AI tools helped most when brainstorming profile ideas and sanity-checking how to turn “closeness” into a numeric score, but I still had to double-check that the math stayed in a reasonable range and that the explanation strings matched the actual scoring behavior.
