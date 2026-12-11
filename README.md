# Animal Comedy Studio

Browser-operated, draft-only animal comedy Shorts batch producer.

## Start a batch from your browser

Open the [Animal Comedy Studio workflow](https://github.com/jhirmal10-droid/youtube-shorts-bot/actions/workflows/animal_comedy_batch.yml), choose **Run workflow**, select the `feature/ai-animal-comedy-studio` branch, and keep the zero-cost confirmation enabled. Download the generated MP4 and QA report from the run artifact.

The browser dashboard source is in [docs/index.html](docs/index.html). GitHub Pages is not enabled by this code change; the Actions workflow link works directly.

## Zero-cost and approval policy

- No paid API, cloud LLM, GPU rental, external TTS, stock footage, secrets, or automatic paid fallback is configured.
- Uses eSpeak NG offline voices, Pillow-generated original 2D cartoon characters, and FFmpeg.
- GitHub Actions is temporary batch compute, not a 24/7 service. Availability and included minutes depend on repository/account settings. Job timeout: 25 minutes. Artifacts retained for 7 days.
- Animal mouth animation uses approximate IPA-sequence-to-viseme timing. It is not forced phoneme alignment or neural lip-sync and needs human review.
- The batch creates drafts only. There is no YouTube upload or publishing step. Manual approval remains mandatory.

## Architecture

See [BROWSER_BATCH_ARCHITECTURE.md](BROWSER_BATCH_ARCHITECTURE.md).

The older `pipeline.py` / `hybrid_agents.py` path remains a separate local-Ollama prototype. It is not required by the browser batch workflow.
