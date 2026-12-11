# Browser-local animal comedy architecture

## Current implementation

The new `browser_studio/index.html` is a standalone client-side prototype:
- UI and orchestration run in the browser.
- Creative Director / Scriptwriter / Reviewer labels represent simple deterministic template and keyword-check helpers. They are not autonomous LLM agents and do not fetch live trends.
- Animal artwork is drawn with HTML Canvas.
- The user records dialogue with the device microphone.
- Canvas animation and microphone audio are combined with MediaRecorder.
- Mouth opening follows microphone amplitude. This is audio-reactive cartoon animation, not phoneme-aligned lip-sync and not animation of real animal footage.
- Output is downloaded locally as MP4 or WebM only if the browser supports the relevant MediaRecorder format.

## Zero-cost guardrails

- No cloud AI, external API, subscription, trial, credit, remote GPU, or paid fallback is called by the browser prototype.
- Browser compute, memory, microphone and battery are supplied by the user's device.
- No data is uploaded by the prototype.
- No YouTube credentials or publishing step exist.
- Human review and explicit approval remain mandatory before any future publishing integration.

## iPhone/browser limitations

The prototype requires microphone permission, Canvas captureStream and MediaRecorder. Support and export format vary by browser version. iPhone Safari behavior has not yet been tested in this project. If recording APIs are unavailable, the prototype displays an error and stops; it does not switch to a paid service. Large or long recordings may exhaust mobile memory or battery.

The GitHub file preview is not itself an execution environment. A static HTML file must be opened in a browser context that permits microphone access. Because this repository is private and GitHub Pages is not enabled, the file is currently source in the repository, not a hosted live web app.

## Existing separate prototypes

- `hybrid_agents.py`: three role prompts (Creative Director, Animal Dialogue Scriptwriter, Rights and Safety Reviewer) using local Ollama at 127.0.0.1. It is not browser-only and is not connected to the browser studio.
- `browser_batch.py`: deterministic cartoon video renderer requiring Python, Pillow, eSpeak NG and FFmpeg on a machine with those tools. It is not run by the browser studio.
- `.github/workflows/animal_comedy_batch.yml`: manual workflow, fail-closed for private repositories. Its render job skips this private repository to avoid unexpected Actions compute or billing.

## Not yet implemented / verified

- No autonomous multi-agent LLM orchestration in the browser.
- No live YouTube trend discovery.
- No real-animal video lip-sync or phoneme-level forced alignment.
- No multi-character voice synthesis pipeline in the browser.
- No iPhone Safari end-to-end recording test.
- No generated MP4/WebM artifact has been verified from this prototype.

Do not make the repository public, enable billing, run remote compute, merge, deploy, or publish to bypass these limitations. Keep the project draft-only and AED 0.


## Integrated build-and-upload coordinator

`build_and_upload.py --mode draft` calls the offline `browser_batch.py`
renderer and creates a YouTube metadata review package. Despite the historical
workflow name, this stage does not upload. It has no YouTube API client, OAuth
token access, or upload function. The metadata package records
`PENDING_USER_REVIEW` and `upload_authorized: false`.

The new `.github/workflows/build-and-upload.yml` installs only FFmpeg,
eSpeak NG and Pillow, renders the draft, and stores the output as a review
artifact. It does not use Gemini, Pixabay, Edge TTS, Ollama, YouTube secrets,
or cloud inference. It is manual-dispatch only. The job skips on private
repositories to avoid uncertain GitHub Actions overage costs; this repo
remains private, so no claim is made that this workflow can currently render
inside GitHub Actions at AED 0.

Publishing remains a separate manual action in YouTube Studio after the user
reviews and explicitly approves the specific video.
