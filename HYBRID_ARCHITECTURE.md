# Zero-cost hybrid architecture

## Operating rule

This project is **local-first and draft-only**. It does not require a paid AI API.
The local Ollama service performs AI inference. Public trend RSS feeds provide
online research data. The optional video/TTS providers remain separately gated;
they are not silently enabled by this architecture.

## Components

1. **Online research layer** — Google Trends public RSS for US and UAE. This is
   general search-interest data, not YouTube trend analytics.
2. **Local model gateway** — `hybrid_agents.py` calls only
   `http://127.0.0.1:11434/api/chat` by default. It never falls back to a
   cloud endpoint.
3. **Role-based agents** — Creative Director, Animal Dialogue Scriptwriter,
   and Rights & Safety Reviewer use separate prompts, hand-offs, and checks.
   Trend Scout and Trend Analyst remain deterministic research agents.
4. **Production** — FFmpeg assembles the video; Edge TTS and Pixabay are
   external services and remain behind the explicit external-call gate.
5. **QA and approval** — technical checks produce a draft report. Human review
   is mandatory. There is no upload step.

## Suggested setup on an 8 GB Mac

Install Ollama from https://ollama.com/download and FFmpeg from a trusted
package manager. In Terminal:

```bash
ollama pull llama3.2:3b
ollama serve
```

In another Terminal, install project requirements and configure:

```bash
cp .env.example .env
```

Set `OLLAMA_MODEL=llama3.2:3b`. First test only the local agent team (no Pixabay, TTS, or video generation) with `python hybrid_agents.py`. A 3B quantized model is a practical starting
point for 8 GB RAM, but performance depends on macOS, other running apps, and
available memory. Close memory-heavy apps. Larger models may be too slow or
fail to load.

## Zero-cost boundary

- Local Ollama inference has no per-token provider fee; electricity, hardware,
  and internet costs still exist.
- No Ollama Cloud endpoint is configured or called. Free cloud allowances can
  change and are not a reliable unlimited compute plan.
- Google Trends RSS is accessed without an API key, but availability/rate
  limits are not guaranteed.
- Pixabay requires its own free API key and is an external service.
- Edge TTS uses an online service; availability and terms can change.
- The existing pipeline stops unless `ALLOW_EXTERNAL_API_CALLS=1`. Do not set
  that flag until each external service's current terms and free quota have
  been checked. It does not guarantee a provider will never change its terms.
- GitHub Actions is limited to static validation only; no scheduled generation,
  secrets, uploads, or cloud AI calls.

## What this does not yet do

- It does not run 24/7 while the Mac is off. A continuously available agent
  needs an always-on computer or hosted compute; reliable unlimited free hosted
  compute is not guaranteed.
- It does not generate animal mouth animation or true lip-sync.
- It does not upload or publish to YouTube.
- Agent roles are separate software workers/prompts sharing one local model,
  not separate independently trained models.

## Configuration

See `.env.example`. Local Ollama is the only AI inference backend. If Ollama
is unreachable or the model is missing, the workflow fails closed rather than
switching to a paid API.
