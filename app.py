"""Passage order and illustration generation for the daily wallpaper."""
import datetime as dt, json, os, random

import render

HERE = os.path.dirname(os.path.abspath(__file__))
PASSAGES = json.load(open(os.path.join(HERE, "verses.json"), encoding="utf-8"))
ORDER = list(range(len(PASSAGES)))
random.Random(316).shuffle(ORDER)            # fixed shuffle so OT/NT and themes alternate
ORDER.remove(0)
ORDER.insert(0, 0)                           # Proverbs 3:5-6 opens the cycle
EPOCH = dt.date(2026, 12, 11)
MODEL = os.environ.get("IMAGE_MODEL", "black-forest-labs/FLUX.1-schnell")


def passage_for(day: dt.date):
    i = ORDER[(day - EPOCH).days % len(ORDER)]
    return i, PASSAGES[i]


def generate_art(p, seed):
    token = os.environ.get("HF_TOKEN")
    if not token:
        return None
    try:
        from huggingface_hub import InferenceClient
        client = InferenceClient(token=token, timeout=90)
        return client.text_to_image(render.prompt_for(p), model=MODEL, width=1024, height=768, seed=seed)
    except Exception as e:  # any provider error -> procedural fallback, never a broken wallpaper
        print("image generation failed:", repr(e))
        return None
