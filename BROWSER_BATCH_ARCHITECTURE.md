# Browser-only autonomous batch architecture

## Current zero-cost safety status

The repository is private. GitHub Actions standard runners are free for public repositories, while private repositories use plan allowances and can incur overage charges. The workflow is now fail-closed: it only starts a render job when the repository is public AND the zero-cost confirmation is checked. In this private repository, a manual dispatch will skip the compute job.

Do not make this repository public just to obtain free compute; that would expose its source and project history. Do not run private Actions jobs unless billing is checked and a hard no-spend configuration is confirmed.

## Production design

- Browser control: static dashboard at docs/index.html linking to GitHub Actions.
- Execution: temporary Ubuntu runner, only eligible when the repository is public and the zero-cost confirmation is true.
- Creative generation: deterministic original family-friendly comedy templates. No hosted LLM is used because AED 0 cannot guarantee unlimited free inference.
- Voice: offline eSpeak NG.
- Animal animation: original 2D cartoon frames with approximate IPA-sequence-to-viseme mouth shapes.
- Rendering: FFmpeg, 1080x1920 MP4.
- QA: file size, duration, resolution and scene-count checks.
- Delivery: review-only artifact, subject to GitHub artifact retention limits.
- Publication: no upload step or YouTube credentials. Manual approval remains mandatory.

## Browser-only reality

The static dashboard can run in a browser. Heavy rendering cannot be guaranteed remotely at AED 0. The genuinely no-subscription route is client-side rendering in a compatible browser, but mobile browser support and performance must be tested on the actual iPhone before adopting WebGPU/WebCodecs-heavy editors. No unlimited remote GPU provider has been verified as permanently free.

## Candidate local-in-browser editors

See [FREE_PLATFORM_AUDIT.md](FREE_PLATFORM_AUDIT.md). Vikado, My Motion Studio, FreeCut and StratosCut are candidates only; none is yet integrated or validated on iPhone Safari.

## Production limitations

- Templates are not an online AI language model.
- IPA-sequence-to-viseme timing is approximate, not forced phoneme alignment.
- Stylized 2D animal characters are used; this is not neural lip-sync on real animal footage.
- No external footage, music, paid API, cloud inference, GPU rental, or automatic paid fallback is configured.
- No video is uploaded to YouTube. Human approval is required.
