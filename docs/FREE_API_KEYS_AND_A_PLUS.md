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

The feature-branch `build_and_upload.py --mode draft` currently invokes the
offline `browser_batch.py` renderer. It does **not** call Gemini, Pixabay or
YouTube. The original `main` branch `pipeline.py` contains Gemini, Pixabay
and YouTube upload code, but it is a separate pipeline and must not be copied
into the draft workflow without review: its upload function can publish when
a token file is present.

The current feature-branch workflow:
- is draft-only;
- does not read API keys or YouTube OAuth credentials;
- has a private-repository guard to avoid unexpected GitHub Actions billing;
- must remain private and must not be run by changing repository visibility.

Therefore, this file is a credential/setup inventory, **not a claim that the
three API integrations have already been activated**. Do not add keys until
the API-enabled draft path and its tests are implemented and reviewed.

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
