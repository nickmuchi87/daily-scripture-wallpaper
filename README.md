# Daily Scripture Wallpaper

A new phone wallpaper every day: a verse from the Berean Standard Bible (public domain) written on an
aged parchment manuscript with an illuminated initial and an ink-engraving illustration of the verse.

- Published daily at about 01:05 Melbourne time to GitHub Pages: `today.jpg` (1290x2796) and `today.json`
- 66 curated passages (`curate.py`), each with a scene that the illustration is generated from
- Illustrations: FLUX.1-schnell through Hugging Face Inference when the `HF_TOKEN` secret is set;
  otherwise a hand-drawn fallback (a winding path to the rising sun)
- Fonts: IM Fell English and Cinzel Decorative (SIL Open Font License) via @fontsource

Run it by hand: Actions > Daily wallpaper > Run workflow.
