"""Safe draft stage for the animal-comedy build-and-upload pipeline.

This script deliberately has no YouTube client, OAuth token reader, or upload
code. It creates a review package only. Publishing remains a separate manual
action in YouTube Studio after the user reviews and approves the draft.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from browser_batch import main as render_draft

OUTPUT = Path("output")
REPORT = OUTPUT / "draft_report.json"
METADATA = OUTPUT / "youtube_metadata.json"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode",
        choices=("draft",),
        default="draft",
        help="Only draft mode is available; upload is intentionally disabled.",
    )
    args = parser.parse_args()
    if args.mode != "draft":
        raise SystemExit("Publishing is disabled. Review and upload manually in YouTube Studio.")

    if os.getenv("USE_API_ENRICHMENT", "0") == "1":
        required = ("GEMINI_API_KEY", "PIXABAY_API_KEY")
        missing = [name for name in required if not os.getenv(name, "").strip()]
        if missing:
            raise SystemExit("API draft mode stopped: missing required repository secrets: " + ", ".join(missing))
        subprocess.run([sys.executable, "api_enrichment.py"], check=True)
    render_draft()
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    title = str(report.get("title", "Funny Animal Moments #Shorts"))[:100]
    description = (
        "An original, family-friendly animal comedy short. "
        "Characters, dialogue and animation are created for entertainment.\n\n"
        "#Shorts #FunnyAnimals #AnimalComedy"
    )
    package = {
        "title": title,
        "description": description,
        "category": "Pets & Animals",
        "suggested_visibility": "Private for initial review",
        "video_file": report.get("video_file", "output/animal_comedy_draft.mp4"),
        "qa": report.get("qa", {}),
        "approval": {
            "status": "PENDING_USER_REVIEW",
            "upload_authorized": False,
            "required_before_upload": True,
        },
        "upload": {
            "status": "NOT_UPLOADED",
            "method": "Manual upload through YouTube Studio after explicit user approval",
            "oauth_or_api_used": False,
        },
        "api_research_file": "output/api_research.json" if Path("output/api_research.json").exists() else None,
        "cost_policy": "Gemini and Pixabay free-tier use only; provider billing must be disabled. No paid fallback. Pixabay results are source references, not rendered footage.",
    }
    METADATA.write_text(json.dumps(package, indent=2, ensure_ascii=False), encoding="utf-8")
    report["youtube_review_package"] = str(METADATA)
    report["publication"] = "NOT UPLOADED. Manual review and explicit user approval required."
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(package, indent=2, ensure_ascii=False))
    print("BUILD COMPLETE: draft and metadata are ready for human review; upload was not attempted.")


if __name__ == "__main__":
    main()
