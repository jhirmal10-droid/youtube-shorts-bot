# Browser-only autonomous batch architecture

## Implemented on the feature branch

- Browser control: static dashboard at docs/index.html linking to GitHub Actions.
- Execution: manual workflow_dispatch on a temporary Ubuntu runner, 25-minute timeout, read-only repository permission.
- Creative generation: deterministic original family-friendly comedy templates. No hosted LLM is used because AED 0 cannot guarantee unlimited free inference.
- Voice: offline eSpeak NG.
- Animal animation: original 2D cartoon frames with approximate IPA-sequence-to-viseme mouth shapes.
- Rendering: FFmpeg, 1080x1920 MP4.
- QA: file size, duration, resolution and scene-count checks.
- Delivery: review artifact retained for 7 days.
- Publication: no upload step or YouTube credentials. Manual approval remains mandatory.

## Run from browser

1. Open https://github.com/jhirmal10-droid/youtube-shorts-bot/actions/workflows/animal_comedy_batch.yml
2. Select Run workflow and choose feature/ai-animal-comedy-studio.
3. Confirm zero-cost mode.
4. Download the animal-comedy-draft artifact from the completed run.

## Limits

This is batch execution, not a 24/7 worker. GitHub Actions usage is subject to account/repository limits and availability. The script uses templates rather than a cloud LLM. Lip-sync is approximate IPA-to-viseme timing, not forced phoneme alignment. No paid API, GPU, stock footage, external TTS, secrets, or automatic paid fallback is configured. GitHub Pages is not enabled by this change; the workflow link works directly.
