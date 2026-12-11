# AED 0 platform audit — Animal Comedy Studio

Audit date: 2026-12-11
Scope: browser-operated animal-comedy Shorts production, with animal mouth animation and human publication approval.

## Non-negotiable cost policy

- Do not enter a card, enable billing, buy credits, start a trial, or upgrade a plan.
- Do not invoke a provider's paid fallback.
- Stop a job before a quota overrun. A platform described as "free tier" is not automatically approved.
- Do not publish or upload to YouTube. Drafts require explicit human approval.
- Do not make this private repository public to obtain a free allowance.

## Approved core components (free/open-source software)

| Component | Role | Cost/licensing note | Decision |
|---|---|---|---|
| Browser HTML/CSS/JavaScript + Canvas/SVG | Dashboard and stylized animal animation | Open web standards; runs on the user's device | Use for browser UI and light animation |
| eSpeak NG | Offline speech synthesis | Open-source GPL-3.0 project; generated audio is not automatically GPL | Use in batch renderer where permitted |
| FFmpeg | Audio/video assembly and encoding | LGPL by default; optional GPL components change the licensing obligations. The current script selects libx264, so check the installed build's license configuration before distributing binaries | Use for draft rendering; retain license notices |
| Pillow | Raster artwork and frames | Open-source Python imaging library; verify exact installed version/license in dependency lock | Use for simple vector-like frames |
| Python standard library | Orchestration, QA, reports | Python Software Foundation License | Use |
| GitHub repository | Source control | Existing private repo remains private | Use |
| GitHub Pages | Static dashboard hosting | GitHub Free supports Pages for public repositories; a private repo on GitHub Free is not eligible. Pages is static hosting, not compute | Not enabled; do not expose private source |
| GitHub Actions | Remote batch compute | Standard runners are free for public repos; private repos have included monthly minutes and storage, with possible billing beyond allowance | Do not run until billing is verified and hard spending controls are confirmed |

## Candidate browser tools found

These are candidates, not yet integrated or validated on iPhone Safari:

- Vikado: https://github.com/koneb71/vikado — open-source local-first browser video editor. Check project maturity, license and iOS compatibility before adopting.
- My Motion Studio: https://github.com/rodolphe37/my-motion-studio — offline-first browser motion editor; repository describes MIT licensing. Test iOS Safari export and performance before adopting.
- FreeCut: https://github.com/walterlow/freecut — browser-based editor using WebGPU/WebCodecs and local storage. Test browser API support and iPhone compatibility; do not assume all features work on iOS.
- StratosCut: https://github.com/stratoslab/Workflowtool — open-source browser editor candidate. Independently verify repository activity, license, export reliability and mobile compatibility before use.

These tools edit/render on the user's device. They are not a free remote GPU or always-on automation backend.

## Platforms excluded as core production compute

- Google Colab Free: resources are not guaranteed; idle/runtime limits apply; Google explicitly says free runtimes are commonly terminated when users bypass notebook UI and use a web UI as a content-generation backend. Do not use it as our web worker.
  https://research.google.com/colaboratory/faq.html
- Hugging Face Spaces: static Spaces are free; compute-backed Gradio/Docker Spaces require a paid plan according to current launch/docs guidance. Free Spaces can sleep. Use only for static public demos if ever appropriate, not our private compute backend.
  https://huggingface.co/docs/hub/en/spaces-overview
  https://huggingface.co/spaces/launch
- Cloudflare Workers: a limited free plan exists, but it is metered and the paid plan has a minimum monthly charge. Static assets can be served free; do not use Workers as a video-rendering engine or enable paid plan.
  https://developers.cloudflare.com/workers/platform/pricing/
  https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/
- Hosted LLM/TTS/video APIs, rented GPUs, free trials, promo credits, and services that require payment details are excluded unless independently verified as genuinely no-charge and not likely to incur overage.

## Critical repository-specific finding

The repository `jhirmal10-droid/youtube-shorts-bot` is currently **private**. Therefore the public-repository GitHub Actions free-running rule does not apply. GitHub Free currently lists a monthly included allowance for private-repository Actions; overage may be billed when a payment method is on file. Never assume a workflow run is free merely because the repository uses GitHub Actions.

Before any Actions render job is started, the owner must inspect GitHub Billing and Actions usage, ensure any budget/usage-stop control is configured, and confirm that no payment can occur. If that cannot be guaranteed, do not run the job.

References:
- GitHub Actions billing: https://docs.github.com/en/billing/concepts/product-billing/github-actions
- GitHub Pages eligibility and limits: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
- Blender free/open source license (desktop tool, not browser-only): https://www.blender.org/about/
- eSpeak NG: https://github.com/espeak-ng/espeak-ng
- FFmpeg legal/license notes: https://ffmpeg.org/legal.html

## Practical conclusion

There is no verified, unlimited, always-on, remote GPU/video-generation platform that can be promised at AED 0. A browser-only AED 0 system must either:
1. perform lightweight animation/rendering on the user's device, or
2. use a strictly capped free compute allowance that may stop when exhausted.

The safe default is option 1 for routine production and option 2 only after explicit cost/billing verification. Production output remains draft-only; manual publishing approval is mandatory.
