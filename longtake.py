#!/usr/bin/env python3
"""longtake-planner: plan a short-form script around AI video clip limits.

AI video models moved from ~8s clips to 15s, 30s and (in preview) 45s
single passes during 2026. Stitching many short clips breaks character and
lighting continuity; one long take keeps it but needs the whole beat planned
up front. This tool takes a plain-text script (one beat per line), estimates
spoken duration, packs beats into shots that fit a chosen clip limit, and
emits: a shot list with continuity-locked generation prompts, an .srt
subtitle file timed to the beats, and AI-disclosure text (English + Tamil).

No dependencies. No network. Original code, MIT licensed.
"""
import argparse
import json
import math
import sys

# Words per second for fast short-form narration. Tamil script lines are
# counted by characters because spaces do not mark words the same way.
WPS_EN = 2.6
CPS_TA = 11.0

DISCLOSURE = {
    "en": "Made with AI-generated visuals and voice. Facts checked before publishing.",
    "ta": "இந்த வீடியோ AI மூலம் உருவாக்கப்பட்ட காட்சிகள் மற்றும் குரலைப் பயன்படுத்துகிறது. வெளியிடும் முன் தகவல்கள் சரிபார்க்கப்பட்டன.",
}


def is_tamil(text):
    return any("\u0b80" <= ch <= "\u0bff" for ch in text)


def beat_seconds(text):
    text = text.strip()
    if not text:
        return 0.0
    if is_tamil(text):
        return max(1.2, len(text.replace(" ", "")) / CPS_TA)
    return max(1.2, len(text.split()) / WPS_EN)


def parse_script(raw):
    beats = []
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        visual = ""
        if "|" in line:  # "narration | visual direction"
            line, visual = (p.strip() for p in line.split("|", 1))
        beats.append({"narration": line, "visual": visual,
                      "seconds": round(beat_seconds(line), 2)})
    return beats


def pack_shots(beats, clip_limit):
    """Greedily pack consecutive beats into shots <= clip_limit seconds.

    A single beat longer than the limit becomes its own shot flagged
    over_limit so the creator splits the line instead of discovering a
    truncated clip after generation.
    """
    shots, current, total = [], [], 0.0
    for beat in beats:
        if current and total + beat["seconds"] > clip_limit:
            shots.append(current)
            current, total = [], 0.0
        current.append(beat)
        total += beat["seconds"]
    if current:
        shots.append(current)
    return [{"index": i + 1,
             "seconds": round(sum(b["seconds"] for b in s), 2),
             "over_limit": sum(b["seconds"] for b in s) > clip_limit,
             "beats": s} for i, s in enumerate(shots)]


def shot_prompt(shot, character, style, aspect):
    visuals = "; ".join(b["visual"] for b in shot["beats"] if b["visual"]) \
        or "one continuous scene matching the narration"
    return (f"{aspect} vertical video, single continuous take, "
            f"{shot['seconds']:.0f} seconds. Character (keep identical in "
            f"every shot): {character}. Style: {style}. Action: {visuals}. "
            f"Same lighting, same outfit, no text overlays, no watermark.")


def srt(beats):
    def ts(sec):
        ms = int(round(sec * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    out, t = [], 0.0
    for i, b in enumerate(beats, 1):
        out.append(f"{i}\n{ts(t)} --> {ts(t + b['seconds'])}\n{b['narration']}\n")
        t += b["seconds"]
    return "\n".join(out)


def plan(raw, clip_limit=30, character="a simple hand-drawn stick figure "
         "wearing a red scarf", style="clean 2D animation, warm light",
         aspect="9:16"):
    beats = parse_script(raw)
    if not beats:
        raise ValueError("script has no beats (one narration line per beat)")
    shots = pack_shots(beats, clip_limit)
    for shot in shots:
        shot["prompt"] = shot_prompt(shot, character, style, aspect)
    total = round(sum(b["seconds"] for b in beats), 2)
    return {
        "clip_limit_seconds": clip_limit,
        "total_seconds": total,
        "shot_count": len(shots),
        "stitch_points": max(0, len(shots) - 1),
        "warnings": [f"shot {s['index']} is {s['seconds']}s, over the "
                     f"{clip_limit}s limit - split that narration line"
                     for s in shots if s["over_limit"]],
        "shots": shots,
        "srt": srt(beats),
        "disclosure": DISCLOSURE,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("script", help="text file, one beat per line, "
                    "optional '| visual direction' after narration")
    ap.add_argument("--clip-limit", type=float, default=30,
                    help="model clip limit in seconds (8, 15, 30, 45)")
    ap.add_argument("--character", default="a simple hand-drawn stick "
                    "figure wearing a red scarf")
    ap.add_argument("--style", default="clean 2D animation, warm light")
    ap.add_argument("--aspect", default="9:16")
    ap.add_argument("--srt-out", help="also write subtitles to this .srt path")
    args = ap.parse_args(argv)
    with open(args.script, encoding="utf-8") as fh:
        result = plan(fh.read(), args.clip_limit, args.character,
                      args.style, args.aspect)
    if args.srt_out:
        with open(args.srt_out, "w", encoding="utf-8") as fh:
            fh.write(result["srt"])
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
