# Animal Comedy Studio

Browser-operated, draft-only animal comedy Shorts project.

## Browser-local prototype

Open [browser_studio/index.html](browser_studio/index.html) in a compatible browser. It provides:
- Simple local script templates and role-labelled creative helpers (not an online LLM).
- A stylized animal avatar rendered with Canvas.
- Microphone recording combined with the canvas animation.
- Audio-volume-reactive mouth movement and local MP4/WebM recording when supported by the browser.
- A downloadable draft. Nothing is uploaded or published.

The prototype needs microphone permission and a browser that supports Canvas capture and MediaRecorder. iPhone Safari compatibility has not yet been verified. Mouth movement is audio-reactive, not phoneme-accurate lip-sync. It animates a cartoon avatar, not real animal footage.

## GitHub Actions status

The [manual batch workflow](https://github.com/jhirmal10-droid/youtube-shorts-bot/actions/workflows/animal_comedy_batch.yml) is deliberately fail-closed for this private repository. Its production job skips private repositories to avoid unexpected Actions usage or billing. Do not make the repository public or run private Actions compute just to bypass this safeguard.

The existing Python renderer is a separate offline runner prototype. It is not executed by the browser-local studio.

## Zero-cost and approval policy

- No paid API, cloud LLM, GPU rental, external TTS, stock footage, secret, or automatic paid fallback is used by the browser-local prototype.
- Browser recording and rendering consume the user's own device resources; long recordings may be slow or fail on mobile.
- No YouTube credentials, upload, or automatic publication. Manual approval remains mandatory.
- Do not merge to main, deploy, change repository visibility, spend, or publish without explicit approval.

## Architecture

See [BROWSER_BATCH_ARCHITECTURE.md](BROWSER_BATCH_ARCHITECTURE.md) and [FREE_PLATFORM_AUDIT.md](FREE_PLATFORM_AUDIT.md).


## Integrated build-and-upload pipeline (draft-first)

The feature branch now includes `build_and_upload.py` and
`.github/workflows/build-and-upload.yml`. This reuses the offline
`browser_batch.py` renderer to create:
- `output/animal_comedy_draft.mp4`
- `output/draft_report.json`
- `output/youtube_metadata.json` (title, description, QA and approval status)

**Upload is intentionally disabled.** The workflow does not read
`YOUTUBE_TOKEN_JSON`, `GEMINI_API_KEY`, or `PIXABAY_API_KEY`; it does not
call YouTube, Gemini, Pixabay, Edge TTS, or a cloud LLM. Review the artifact,
then upload manually through YouTube Studio only after explicit approval.

The workflow is fail-closed for this private repository because private
GitHub Actions minutes can incur charges after included quota. It will skip
the rendering job while the repository remains private. Do not make the
repository public or enable billing to bypass this guard.


## Free API keys and A+ safeguards

See [docs/FREE_API_KEYS_AND_A_PLUS.md](docs/FREE_API_KEYS_AND_A_PLUS.md) for the selected Gemini, Pixabay and YouTube Data API credentials, secret names, quota protections, and the additional production advantages. This is an integration inventory; the current draft workflow does not activate these API calls.
