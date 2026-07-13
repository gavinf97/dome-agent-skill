#!/usr/bin/env python3
"""
submit_registry.py — Step 8 of the DOME Agent Skill pipeline.

Submits a human-reviewed DOME entry JSON to the DOME Registry API
(https://registry.dome-ml.org/api). Per the documented v2 API contract
(dome-registry-v2's api-docs page):
    1. POST /api/registry              -> creates an empty draft, returns {uuid, ...}
    2. PATCH /api/registry/:uuid        -> body {"data": <entry fields>, "changeNote": "..."}
    3. POST /api/registry/:uuid/submit  -> transitions draft -> pending (moderation review)

IMPORTANT — known open risk (see plan / README): as of this skill's build
date, a plain GET to /api/registry on production returned 404, while the
legacy /api/review endpoint still serves old-schema data. Production may be
mid-migration. This script is written against the *documented* contract and
will surface the raw HTTP response on any failure rather than guessing or
silently retrying — if the live endpoint doesn't match, that's a signal to
check with the DOME team, not something for this script to paper over.

Auth: write endpoints require a JWT obtained via ORCID OAuth in a browser
(this skill cannot complete that flow itself). Log in at
https://registry.dome-ml.org once, retrieve your token, and set it as:
    export DOME_REGISTRY_TOKEN="<your JWT>"

Usage:
    python submit_registry.py entry.json --dry-run
    python submit_registry.py entry.json --change-note "Initial AI-assisted entry"
    python submit_registry.py entry.json --submit-for-review   # also calls /submit
"""

import argparse
import json
import os
import sys

import requests

DEFAULT_BASE_URL = "https://registry.dome-ml.org/api"
SYSTEM_FIELDS = {"_id", "uuid", "shortid", "__v", "update", "score", "reviewState",
                  "created", "updated", "user"}


def log(msg: str) -> None:
    print(msg, file=sys.stderr)


def strip_system_fields(entry: dict) -> dict:
    return {k: v for k, v in entry.items() if k not in SYSTEM_FIELDS}


def dry_run_report(base_url: str, entry_fields: dict, change_note: str, submit_for_review: bool) -> None:
    log("--- DRY RUN: no requests will be sent ---\n")
    print(json.dumps({
        "step_1": {"method": "POST", "url": f"{base_url}/registry",
                   "headers": {"Authorization": "Bearer <DOME_REGISTRY_TOKEN>"}, "body": {}},
        "step_2": {"method": "PATCH", "url": f"{base_url}/registry/<uuid-from-step-1>",
                   "headers": {"Authorization": "Bearer <DOME_REGISTRY_TOKEN>"},
                   "body": {"data": entry_fields, "changeNote": change_note}},
        "step_3": ({"method": "POST", "url": f"{base_url}/registry/<uuid>/submit",
                     "headers": {"Authorization": "Bearer <DOME_REGISTRY_TOKEN>"}, "body": {}}
                    if submit_for_review else None),
    }, indent=2))


def submit(base_url: str, token: str, entry_fields: dict, change_note: str, submit_for_review: bool) -> dict:
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    log("Step 1/3: creating draft entry (POST /registry)…")
    r = requests.post(f"{base_url}/registry", headers=headers, json={}, timeout=30)
    if r.status_code not in (200, 201):
        raise RuntimeError(f"Draft creation failed: HTTP {r.status_code} — {r.text}")
    uuid = r.json().get("uuid")
    if not uuid:
        raise RuntimeError(f"Draft creation response had no 'uuid': {r.text}")
    log(f"  Draft created: uuid={uuid}")

    log("Step 2/3: patching entry data (PATCH /registry/:uuid)…")
    r = requests.patch(f"{base_url}/registry/{uuid}", headers=headers,
                        json={"data": entry_fields, "changeNote": change_note}, timeout=30)
    if r.status_code not in (200, 201):
        raise RuntimeError(f"Patching entry data failed: HTTP {r.status_code} — {r.text}")
    log("  Entry data saved.")

    if submit_for_review:
        log("Step 3/3: submitting for moderation review (POST /registry/:uuid/submit)…")
        r = requests.post(f"{base_url}/registry/{uuid}/submit", headers=headers, json={}, timeout=30)
        if r.status_code not in (200, 201):
            raise RuntimeError(f"Submitting for review failed: HTTP {r.status_code} — {r.text}")
        log("  Submitted for moderation review.")

    return {"uuid": uuid, "url": f"https://registry.dome-ml.org/entry/{uuid}",
            "submitted_for_review": submit_for_review}


def main() -> None:
    parser = argparse.ArgumentParser(description="Submit a reviewed DOME entry JSON to the DOME Registry API.")
    parser.add_argument("entry_json", help="Path to the human-reviewed DOME entry JSON file")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help=f"API base URL (default: {DEFAULT_BASE_URL})")
    parser.add_argument("--change-note", default="Initial AI-assisted DOME entry via dome-agent-skill.")
    parser.add_argument("--submit-for-review", action="store_true",
                         help="Also transition the draft to 'pending' moderation review after saving")
    parser.add_argument("--dry-run", action="store_true", help="Print the requests that would be sent; send nothing")
    args = parser.parse_args()

    with open(args.entry_json, "r", encoding="utf-8") as fh:
        entry = json.load(fh)
    entry_fields = strip_system_fields(entry)

    if args.dry_run:
        dry_run_report(args.base_url, entry_fields, args.change_note, args.submit_for_review)
        return

    token = os.environ.get("DOME_REGISTRY_TOKEN")
    if not token:
        log("ERROR: DOME_REGISTRY_TOKEN is not set. Log in at https://registry.dome-ml.org, "
            "retrieve your JWT, and run:\n  export DOME_REGISTRY_TOKEN=\"<your JWT>\"\n"
            "Or use --dry-run to preview the request without submitting.")
        sys.exit(1)

    try:
        result = submit(args.base_url, token, entry_fields, args.change_note, args.submit_for_review)
    except Exception as exc:
        log(f"ERROR: submission failed — {exc}")
        log("This may mean the live API doesn't (yet) match the documented v2 contract this "
            "script targets — see the note at the top of this file.")
        sys.exit(1)

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
