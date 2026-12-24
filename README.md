<p><picture>
  <source media="(max-width: 600px)" srcset="assets/mobile/atlantis-header.svg">
  <img src="assets/atlantis-header.svg" alt="Tran Manh Hung, Computer Science student at UIT, VNU-HCM, heading into AI Engineering. Pixel-art lobster wearing headphones, swimming toward a beacon inside an Atlantean temple." width="100%">
</picture></p>

I'm a Computer Science student at the University of Information Technology (UIT), VNU-HCM, working toward AI Engineering. I build the backend and data side of AI applications, and I run controlled experiments to find out which parts of an AI system earn their cost.

## Engineering and research map

<p><picture>
  <source media="(max-width: 600px)" srcset="assets/mobile/engineering-map.svg">
  <img src="assets/engineering-map.svg" alt="Map with AI Engineering at the centre. Software and backend engineering is the foundation, AI/ML engineering supplies models, agentic systems put them to work, and AI research tests the claims." width="100%">
</picture></p>

These are the areas I'm learning by building. The orange labels name the project where I practised each one.

## Selected achievements

<p><picture>
  <source media="(max-width: 600px)" srcset="assets/mobile/achievements.svg">
  <img src="assets/achievements.svg" alt="First Prize, SEAPP 2026, Web/App Track, awarded to the BREATHE team. SEAPP 2026 was organized by the Faculty of Software Engineering, UIT, VNU-HCM. 3,300 program-repair runs in the Gemma-Loop study by five authors. Five datasets in the tabular ML robustness study." width="100%">
</picture></p>

- **First Prize — SEAPP 2026, Web/App Track.** Awarded to the BREATHE team at SEAPP 2026, organized by the Faculty of Software Engineering, University of Information Technology (UIT), VNU-HCM.
- **Gemma-Loop**, a research write-up by five authors, including me, on Kaggle: [doi.org/10.34740/kaggle/w/116237](https://doi.org/10.34740/kaggle/w/116237). It is not peer-reviewed.

## Featured projects

### BREATHE: air quality you can hear

[Live demo](https://breathe-frontend.blueforest-c6eaa715.eastasia.azurecontainerapps.io/) · [Repository](https://github.com/MazeFlaze/BREATH-EarthJukebox)

Air pollution data is hard to grasp from numbers alone. BREATHE turns NASA GEOS-CF v2 atmospheric data into interactive maps and sound. Our team built it for the NASA Space Apps Challenge 2026.

**What I worked on**

- **Data processing:** exploratory analysis of NetCDF-4 files, unit conversion, and the log-scale normalization that prepares pollutant values for sound.
- **Backend:** FastAPI endpoints for region statistics and time series, and a compact binary endpoint for live map rasters.
- **Operations:** a GitHub Actions job that syncs new NASA data every 12 hours, and fixes to the Azure deployment.
- **Integration:** the Next.js API proxy and the raster decoding behind the live map.

Teammates built the sound engine and most of the interface.

<details>
<summary><b>Architecture</b></summary>
<br>

<p><picture>
  <source media="(max-width: 600px)" srcset="assets/mobile/breathe-architecture.svg">
  <img src="assets/breathe-architecture.svg" alt="BREATHE architecture: NASA GEOS-CF v2 to a scheduled catalog sync, then Azure Files and Neon PostgreSQL, then FastAPI services, then a Next.js client and the Web Audio sonification engine." width="100%">
</picture></p>

A scheduled job downloads hourly NASA grids, keeps a rolling 48-hour catalog on Azure Files, and updates Neon PostgreSQL. FastAPI reads both and serves the Next.js client, which draws the map and drives the sound engine.

</details>

### MusicTrack: Spotify history, analysed

[Repository](https://github.com/TranManhHung206/music_tracking)

Spotify's API returns only your 50 most recent plays. MusicTrack collects them over time, removes duplicates, and shows how your listening changes by week, month and year. This is my own project. It runs locally and has no hosted demo yet.

**What it demonstrates**

- **Backend:** a Django REST API with Spotify OAuth, encrypted token storage and automatic sync.
- **Audio analysis:** tempo and energy measured from 30-second clips with librosa.
- **Assistant:** an intent router and data tools, so answers draw on the listener's real history.
- **Codebase RAG:** vector and keyword search combined, reranked, then checked for valid citations. On the repository's 14-question test set, this raised recall@5 from 0.50 to 0.86 over vector search alone. The set is small, so I treat that as a sanity check.

<details>
<summary><b>Architecture</b></summary>
<br>

<p><picture>
  <source media="(max-width: 600px)" srcset="assets/mobile/musictrack-architecture.svg">
  <img src="assets/musictrack-architecture.svg" alt="MusicTrack's three flows: listening data from Spotify to a React dashboard, a music assistant that routes questions to data tools, and a codebase RAG pipeline with a citation check." width="100%">
</picture></p>

The three flows share one Django backend. The RAG pipeline indexes only the backend code and the README, and is separate from the music assistant.

</details>

## Research and experiments

### Gemma-Loop: is each agent step worth its tokens?

[Write-up and DOI](https://doi.org/10.34740/kaggle/w/116237)

Program-repair agents often add diagnosis and reflection steps, and each one costs tokens. Our five-member research team studied which steps help when the token budget is tight. We compared five setups of Gemma 4 12B on 330 Python repair tasks at two budgets, 3,300 runs in total.

<p><picture>
  <source media="(max-width: 600px)" srcset="assets/mobile/gemma-loop-results.svg">
  <img src="assets/gemma-loop-results.svg" alt="Bar chart of tasks solved on MBPP+Fix Hard at 512 and 1,024 patch tokens. One shot 46.4% and 48.2%. Raw feedback 63.9% and 67.5%. Lint and short feedback 62.0% and 66.9%. Fused diagnosis 63.9% and 74.1%. With reflection 66.9% and 75.9%." width="100%">
</picture></p>

- **Feedback and retries helped most:** 17 to 19 points over a single attempt on the harder benchmark.
- **Diagnosis needed room:** it added 7.2 points at 1,024 tokens (p = 0.004) and no significant gain at 512.
- **Reflection was not worth it here:** gains were not significant, and token use rose 35 to 40%.

The study covers one quantized model, function-level Python tasks and one seed schedule.

<details>
<summary><b>Repair loop and full results</b></summary>
<br>

<p><picture>
  <source media="(max-width: 600px)" srcset="assets/mobile/gemma-loop-workflow.svg">
  <img src="assets/gemma-loop-workflow.svg" alt="Gemma-Loop repair loop: the model writes a diagnosis and patch, Flake8 and pytest check it, and failures return as short feedback and stored lessons for at most three attempts." width="100%">
</picture></p>

The diagram shows the full setup, B5. The other setups remove parts of it.

| Setup | HumanEvalFix, 512 | HumanEvalFix, 1,024 | MBPP+Fix Hard, 512 | MBPP+Fix Hard, 1,024 |
| :-- | --: | --: | --: | --: |
| B1 One shot | 87.8% | 92.7% | 46.4% | 48.2% |
| B2 Raw feedback | 91.5% | 98.2% | 63.9% | 67.5% |
| B3 Lint, short feedback | 91.5% | 97.6% | 62.0% | 66.9% |
| B4 Fused diagnosis | 85.4% | 96.3% | 63.9% | 74.1% |
| B5 With reflection | 88.4% | 96.3% | 66.9% | 75.9% |

</details>

### Tabular ML robustness: can feature selection protect a neural network?

[Repository](https://github.com/TranManhHung206/tabular-ml-robustness)

Neural networks tend to lose accuracy when tabular data contains irrelevant features. With two co-authors, I tested whether random-forest feature selection helps, using XGBoost and random selection as controls.

- **It usually helped:** it beat the plain network in 13 of 15 noisy conditions across five datasets.
- **It also failed:** on `eye_movements`, accuracy dropped by up to 4.35 points.
- **It rarely closed the gap** to XGBoost trained on every feature.

The repository includes frozen configurations, a test suite and a compute-cost breakdown.

## Technical toolkit

- **Languages:** Python, with TypeScript for frontend integration
- **Backend and APIs:** Django, Django REST Framework, FastAPI, Pydantic, PostgreSQL
- **Data and scientific computing:** NumPy, pandas, xarray, librosa
- **ML and experimentation:** PyTorch, scikit-learn, XGBoost, Hugging Face Transformers, bitsandbytes
- **Agents and retrieval:** tool calling, ChromaDB, BM25, rank fusion
- **Infrastructure and testing:** Docker, GitHub Actions, Azure Container Apps, pytest

<br>

<p><picture>
  <source media="(max-width: 600px)" srcset="assets/mobile/last-explorer.svg">
  <img src="assets/last-explorer.svg" alt="The Last Explorer. The lobster, seen from behind, follows a line of guide lights toward a glowing gate in the ruins of Atlantis. Still wandering. Still listening." width="100%">
</picture></p>
