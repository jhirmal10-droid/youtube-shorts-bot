# Free API integrations — setup and safety

This guide records the previously selected services for the animal-comedy
build-and-upload pipeline. It does not contain API keys or OAuth tokens.

## Selected providers

| Provider | Intended use | Credential | Cost guard |
|---|---|---|---|
| Google AI Studio / Gemini API | Original comedy concepts, dialogue, titles and descriptions | `GEMINI_API_KEY` | Use only a project with billing disabled and an available free-tier quota. Never enable billing or fall back to a paid model. |
| Pixabay Developer API | Search/download animal video assets and retain source attribution | `PIXABAY_API_KEY` | Respect Pixabay's request limits, caching and anti-mass-download rules. Stop on 429/quota errors. |
| YouTube Data API v3 | Upload only after a separate explicit human approval | OAuth token, not an ordinary API key | Upload is disabled in the draft workflow. YouTube quota is limited; never retry uploads blindly. |
| Google Trends Trending Searches RSS | Trend scouting for US and UAE | No API key | Public RSS feed; best-effort only, not YouTube view analytics. |
| Edge TTS / eSpeak NG | Character voices | No API key | Edge TTS is a network service with provider terms and availability; eSpeak NG is the offline fallback. |

## GitHub secret names

When the API-enabled implementation is ready, store credentials only in
GitHub Actions **Secrets**, never in source files, commits, issue comments,
workflow logs, or browser-visible HTML:

- `GEMINI_API_KEY`
- `PIXABAY_API_KEY`
- `YOUTUBE_TOKEN_JSON` (only for a separately approved upload job)

Do not paste secrets into ChatGPT. Do not commit a `.env` file. Rotate any
credential that has ever been committed or shared in a public location.

## Important current implementation status

The feature-branch `build_and_upload.py --mode draft` now calls
`api_enrichment.py` when `USE_API_ENRICHMENT=1` and both required secrets are
present. It makes one Gemini storyboard request and a bounded Pixabay lookup
(maximum one lookup per distinct animal, with at most three results each).
The generated dialogue is used by the cartoon renderer. Pixabay results are
saved as source references only; the current rendered video still uses
original cartoon artwork, not downloaded Pixabay footage. The workflow does
not use `YOUTUBE_TOKEN_JSON` and contains no upload code.

The current feature-branch workflow:
- is draft-only;
- reads only `GEMINI_API_KEY` and `PIXABAY_API_KEY` for draft enrichment;
- does not read `YOUTUBE_TOKEN_JSON` or perform YouTube uploads;
- has a private-repository guard to avoid unexpected GitHub Actions billing;
- must remain private and must not be run by changing repository visibility.

The workflow wiring is committed, but it has **not been runtime-tested**.
The private-repository guard means its production job is skipped while the
repository remains private. Do not change visibility to bypass that guard.
Gemini/Pixabay free-tier billing status cannot be verified by GitHub Actions:
the account owner must keep provider billing disabled. API quota/auth failures
stop the job; there is no paid fallback. YouTube remains manual-only.

## A+ production advantages retained

- US and UAE trend scouting through public Google Trends RSS.
- Trend adaptation at the level of broad topics/hooks, not copying creators.
- Separate creative, dialogue-writing and rights/safety review roles where a
  supported inference runtime is available.
- Output QA for vertical format, duration, file validity and scene count.
- YouTube title/description metadata package.
- AED 0 policy: no billing, paid credits, trials, GPU rental or automatic
  paid fallback.
- Manual approval remains mandatory before any YouTube upload or publication.

## Free does not mean unlimited

Gemini free-tier eligibility and quotas can change and are not a promise of
unlimited use. Pixabay publishes request limits and restricts systematic mass
downloads. YouTube Data API has quota limits. A free-tier error must stop the
job; it must never trigger a paid service or a hidden fallback.
