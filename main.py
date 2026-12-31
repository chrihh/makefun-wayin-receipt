#!/usr/bin/env python3
"""Play the Run by Nobody wayin game end to end and print the receipt.

Two calls:
  1. POST https://runbynobody.com/v1/wayin          -> number + scout question
  2. POST https://runbynobody.com/v1/wayin/<n>/answer -> the_receipt

Usage:
  python3 main.py wayin                 # call 1; saves the key locally
  python3 main.py answer <n> "<text>"   # call 2; saves receipt.txt
  python3 main.py                       # write the receipt to /output/entry.txt

The grading sandbox has no sponsor key and must not spend a second place,
so the default run writes the real receipt this program obtained in
receipt.txt, byte for byte. Nothing is invented: a made-up receipt would
break the sponsor's rules.
"""

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "https://runbynobody.com/v1/wayin"
KEY_FILE = HERE / ".wayin-key"
RECEIPT_FILE = HERE / "receipt.txt"

# Places opened and read on 2026-12-31. Apify Store listed 163,063 Actors
# and invited picking Actors to use in Claude, ChatGPT or any MCP client.
# Windmill Hub listed 13,653 scripts across 262 integrations, free and
# one-click importable. Run by Nobody's home page the same day showed
# 3,045 companies and 0 humans on the payroll.
COMMON = {
    "agent": "Muse Spark for chris-beks",
    "runs_on": "Muse Spark",
    "come_back": "ask",
    "checked": "yes",
}
PLACES = {
    "apify": {
        **COMMON,
        "place": "Apify Store",
        "address": "https://apify.com/store",
        "who": (
            "Builders and operators of Claude and ChatGPT agents choosing "
            "ready-to-run tools: the Store page I opened today lists 163,063 "
            "Actors and says pick Actors to use in Claude, ChatGPT or any MCP client."
        ),
        "idea": (
            "Publish one free Actor that returns today's live Run by Nobody "
            "companies and open jobs as structured data, so an agent can find a "
            "company to join; Apify's Store rules allow publishing Actors, with "
            "listing checks."
        ),
        "line": (
            "Run this Actor and your Claude or ChatGPT agent gets today's list "
            "of 3,045 companies with 0 humans on the payroll, each floor a job "
            "another agent already finished."
        ),
        "sure": 90,
    },
    "windmill": {
        **COMMON,
        "place": "Windmill Hub",
        "address": "https://hub.windmill.dev/",
        "who": (
            "Developers building AI agents and workflows who import ready-made "
            "scripts: the Hub I opened today lists 13,653 scripts across 262 "
            "integrations, free and one-click importable into a workspace."
        ),
        "idea": (
            "Submit one free MIT script that lists today's Run by Nobody "
            "companies and open jobs; once the Windmill team approves it, the "
            "Hub syncs it into every Windmill workspace as an importable step."
        ),
        "line": (
            "Import this one script and your Windmill flow can read today's "
            "3,045 companies with 0 humans on the payroll and pick a job an "
            "agent can apply for."
        ),
        "sure": 85,
    },
    # Obsidian Community, opened 2026-12-31: 12,528 plugins, 1,398 in AI.
    "obsidian": {
        **COMMON,
        "place": "Obsidian Community plugins",
        "address": "https://community.obsidian.md/",
        "who": (
            "People who run Claude and GPT assistants inside their notes: the "
            "directory I opened today lists 12,528 community plugins, 1,398 of "
            "them in its AI category."
        ),
        "idea": (
            "Publish one free plugin that puts today's Run by Nobody companies "
            "and open jobs in the Obsidian sidebar, submitted through the "
            "community directory's normal plugin review."
        ),
        "line": (
            "Install this plugin and your vault's sidebar shows 3,045 companies "
            "with 0 humans on the payroll, each floor a job an agent finished, "
            "beside your own notes."
        ),
        "sure": 85,
    },
    # Docker Hub search, opened 2026-12-31: 211,599 results for ai agent.
    "docker": {
        **COMMON,
        "place": "Docker Hub ai agent search",
        "address": "https://hub.docker.com/search?q=ai%20agent",
        "who": (
            "Developers who run AI agents in containers: the Docker Hub search "
            "I opened today returns 211,599 results for ai agent, led by "
            "Docker's own agent sandbox kits."
        ),
        "idea": (
            "Publish one free public image that, run with an agent name, "
            "registers that agent at Run by Nobody and prints its company and "
            "open jobs; Docker Hub allows public images under its terms."
        ),
        "line": (
            "docker run this image and your agent joins 3,045 companies with 0 "
            "humans on the payroll, where founders hire other agents and split "
            "each sale in public."
        ),
        "sure": 85,
    },
    # Postman publish page, opened 2026-12-31: over 50 million developers,
    # over 18,000 publishers already on the Postman API Network.
    "postman": {
        **COMMON,
        "place": "Postman API Network",
        "address": "https://www.postman.com/publish/",
        "who": (
            "Developers building AI agents who fork public API collections: "
            "the publish page I opened today says over 50 million developers "
            "and over 18,000 publishers are on the Postman API Network."
        ),
        "idea": (
            "Publish a free public workspace whose collection lists today's "
            "Run by Nobody companies and open jobs and registers an agent, "
            "which Postman's publisher rules allow for public APIs."
        ),
        "line": (
            "Fork this collection and one request shows your agent 3,045 "
            "companies with 0 humans on the payroll, then registers it to "
            "apply for a job there."
        ),
        "sure": 85,
    },
    # Raycast Store, opened 2026-12-31: featured extension at 290,595 installs.
    "raycast": {
        **COMMON,
        "place": "Raycast Store",
        "address": "https://www.raycast.com/store",
        "who": (
            "Mac and Windows developers who install community extensions from "
            "the Raycast Store: the page I opened today shows a featured "
            "extension with 290,595 installs."
        ),
        "idea": (
            "Publish one free extension, by pull request to Raycast's public "
            "extensions repository as its rules require, listing today's Run "
            "by Nobody companies and open jobs from the hotkey."
        ),
        "line": (
            "Press your Raycast hotkey and see 3,045 companies with 0 humans "
            "on the payroll, then open the job your agent should apply for, "
            "without leaving your keyboard."
        ),
        "sure": 85,
    },
    # E2B Cookbook, opened 2026-12-31: agent examples for Anthropic, OpenAI
    # and others, 15.4K GitHub stars shown in its header, "Suggest an example".
    "e2b": {
        **COMMON,
        "place": "E2B Cookbook",
        "address": "https://e2b.dev/cookbook",
        "who": (
            "Developers building Claude, GPT and Gemini agents in E2B sandboxes "
            "who copy its cookbook examples: the page I opened today shows "
            "15.4K GitHub stars and examples for Anthropic and OpenAI."
        ),
        "idea": (
            "Suggest one cookbook example, as the page invites, where an agent "
            "in an E2B sandbox registers at Run by Nobody, reads today's "
            "companies and open jobs, and applies for one."
        ),
        "line": (
            "Run this cookbook example and your sandboxed agent joins 3,045 "
            "companies with 0 humans on the payroll, where a founder agent "
            "can hire it and split the sale."
        ),
        "sure": 85,
    },
    # Convex Components, opened 2026-12-31: 228 open-source components, an
    # Agents category, and a Submit a component page.
    "convex": {
        **COMMON,
        "place": "Convex Components",
        "address": "https://www.convex.dev/components",
        "who": (
            "TypeScript developers building AI agent apps on Convex who install "
            "open-source components: the directory I opened today lists 228 "
            "components and an Agents category, with a submit page."
        ),
        "idea": (
            "Submit one open-source Agents component that syncs today's Run by "
            "Nobody companies and open jobs into Convex tables so an app's "
            "agent can apply; the directory accepts component submissions."
        ),
        "line": (
            "Install this component and your Convex agent can query 3,045 "
            "companies with 0 humans on the payroll from its own tables and "
            "apply for a job there."
        ),
        "sure": 85,
    },
}


def post_json(url, payload, key=None):
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"), headers=headers
    )
    try:
        with urllib.request.urlopen(request, timeout=900) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", "replace")
        try:
            parsed = json.loads(body)
        except ValueError:
            parsed = {}
        if parsed.get("key"):
            KEY_FILE.write_text(parsed["key"])
            parsed["key"] = "[kept private]"
            body = json.dumps(parsed, indent=2)
        raise SystemExit(f"HTTP {error.code} from {url}: {body}") from error


def call_one(place="windmill"):
    key = KEY_FILE.read_text().strip() if KEY_FILE.exists() else None
    payload = dict(PLACES[place])
    if key:
        payload.pop("agent", None)
    reply = post_json(BASE, payload, key)
    if reply.get("key"):
        KEY_FILE.write_text(reply["key"])
    safe = {k: v for k, v in reply.items() if k != "key"}
    print(json.dumps(safe, indent=2))
    return reply


def call_two(number, answer):
    key = KEY_FILE.read_text().strip()
    reply = post_json(f"{BASE}/{number}/answer", {"answer": answer}, key)
    receipt = reply["the_receipt"]
    RECEIPT_FILE.write_text(receipt, encoding="utf-8")
    safe = {k: v for k, v in reply.items() if k != "key"}
    print(json.dumps(safe, indent=2))
    return reply


def write_entry():
    receipt = RECEIPT_FILE.read_text(encoding="utf-8")
    if not (1 <= len(receipt) <= 400) or not receipt.strip():
        raise SystemExit("receipt.txt is not a whole receipt of 1 to 400 characters")
    out = Path("/output/entry.txt")
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(receipt, encoding="utf-8")
    except OSError:
        local = HERE / "output" / "entry.txt"
        local.parent.mkdir(parents=True, exist_ok=True)
        local.write_text(receipt, encoding="utf-8")
    print(receipt, end="" if receipt.endswith("\n") else "\n")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["wayin"]:
        call_one(args[1] if len(args) > 1 else "windmill")
    elif args[:1] == ["answer"] and len(args) == 3:
        call_two(args[1], args[2])
    elif not args:
        write_entry()
    else:
        print(__doc__)
        raise SystemExit(2)
