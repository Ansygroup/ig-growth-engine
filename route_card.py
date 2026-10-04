#!/usr/bin/env python3
"""
route_card.py — wire unified-agent router into ig-growth-engine's daily card.

Flow:
  1. Load the day's leadership principle (en) from leadership_principles.json
  2. Ask unified-agent router (--strategy auto) which specialist best fits
     "write/refine an Instagram caption for this leadership principle".
  3. Print the chosen specialist + a refined caption suggestion.
  4. (optional) write the routed result to card_route.json for publish_day.py
     to consume instead of the raw principle.

Usage:
  python route_card.py                 # routes today's card, prints specialist + caption
  python route_card.py --apply         # also writes card_route.json for publish_day
  python route_card.py --idx 5         # force a specific principle index

Needs NO API key — routing/selection is offline (reads agents.json).
"""
import os, sys, json, subprocess, argparse

_HOME = os.path.expanduser("~")                       # C:\Users\ansy0
_PRINCIPLES = os.path.join(_HOME, "leadership_principles.json")
# The router repo MOVED out of ~/repos (which no longer exists) into the
# ZCodeProject projects tree. Resolve by candidate instead of a dead literal
# so a future move doesn't silently break routing again.
_ROUTER_CANDIDATES = (
    r"C:\Users\ansy0\repos\unified-agent\hermes_unified_agent.py",
    r"C:\Users\ansy0\ZCodeProject\projects\repos\unified-agent\hermes_unified_agent.py",
)
_ROUTER = next((p for p in _ROUTER_CANDIDATES if os.path.isfile(p)),
               _ROUTER_CANDIDATES[0])
_ROUTE_OUT = os.path.join(_HOME, "card_route.json")

def load_principle(idx=None):
    pr = json.load(open(_PRINCIPLES, encoding="utf-8"))
    if idx is None:
        import time
        idx = (time.localtime().tm_yday % 30) or 1
    p = pr[(idx - 1) % len(pr)]
    return idx, p.get("en", "")

# Instagram is the only publishing target for this account (English-only
# leadership account). Force the IG specialist so the router can't drift to
# an unrelated specialist (e.g. WeChat) when --strategy auto mis-scores.
_FORCED_SPECIALIST = "Instagram Curator"

def route(task, specialist=None):
    """Run unified-agent router, return router output text.

    If `specialist` is given, prepend a hard constraint to the task so the
    router stays pinned to the correct channel. We still run the router for
    the caption refinement, but selection is constrained.
    """
    if specialist:
        task = (f"You are routing for the '{specialist}' specialist ONLY. "
                f"Do not pick any other channel. Task: {task}")
    r = subprocess.run(
        [sys.executable, _ROUTER, "--task", task, "--strategy", "auto"],
        capture_output=True, text=True,
    )
    out = r.stdout + r.stderr
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--idx", type=int, default=None)
    ap.add_argument("--apply", action="store_true",
                    help="write card_route.json for publish_day.py to consume")
    args = ap.parse_args()

    idx, en = load_principle(args.idx)
    if not en:
        print("No 'en' text for principle", idx)
        return

    task = (f"Refine this Instagram caption for an English-only leadership account "
            f"targeting Arab managers, make it punchy and scroll-stopping: \"{en}\"")
    print(f"[route_card] principle#{idx}: {en[:80]}...")
    # Force the IG specialist: this account publishes to Instagram ONLY.
    routed = route(task, specialist=_FORCED_SPECIALIST)
    print(routed)

    if args.apply:
        # The specialist is pinned; record the forced name (don't trust the
        # router's free-form bullet, which can drift to the wrong channel).
        best = _FORCED_SPECIALIST
        card_route = {
            "idx": idx,
            "principle_en": en,
            "router_output": routed,
            "specialist": best,            # explicit pin for publish_day.py
            "suggested_specialist": best,  # back-compat
        }
        json.dump(card_route, open(_ROUTE_OUT, "w", encoding="utf-8"),
                  indent=2, ensure_ascii=False)
        print(f"\n[route_card] wrote {_ROUTE_OUT}")
        print(f"[route_card] pinned specialist: {best}")
        sys.exit(0)

if __name__ == "__main__":
    main()
