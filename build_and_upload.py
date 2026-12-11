"""Safe draft stage for the animal-comedy build-and-upload pipeline.

This script deliberately has no YouTube client, OAuth token reader, or upload
code. It creates a review package only. Publishing remains a separate manual
action in YouTube Studio after the user reviews and approves the draft.
"""
from __future__ import annotations

import argparse
import json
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
        "cost_policy": "No paid APIs, cloud AI, stock-video APIs, or automatic paid fallbacks.",
    }
    METADATA.write_text(json.dumps(package, indent=2, ensure_ascii=False), encoding="utf-8")
    report["youtube_review_package"] = str(METADATA)
    report["publication"] = "NOT UPLOADED. Manual review and explicit user approval required."
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(package, indent=2, ensure_ascii=False))
    print("BUILD COMPLETE: draft and metadata are ready for human review; upload was not attempted.")


if __name__ == "__main__":
    main()
