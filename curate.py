"""Build verses.json from the public-domain BSB CSV: exact text + a scene prompt per passage."""
import csv, json, sys

SRC = sys.argv[1]
bsb = {}
with open(SRC, newline='', encoding='utf-8') as f:
    for row in csv.DictReader(f):
        bsb[(row['Book'], int(row['Chapter']), int(row['Verse']))] = row['Text'].strip()

# (book, chapter, first verse, last verse, scene for the illustration)
PASSAGES = [
    ("Proverbs", 3, 5, 6, "a winding footpath through hills that becomes straight as it reaches a rising sun on the horizon"),
    ("Psalms", 23, 1, 3, "a shepherd with a crook leading a flock of sheep beside still waters through green pastures"),
    ("Isaiah", 40, 31, 31, "a great eagle soaring with wings fully spread above mountain peaks"),
    ("Psalms", 46, 10, 10, "a perfectly still mountain lake at dawn with reflections of the peaks"),
    ("Philippians", 4, 6, 7, "a dove carrying an olive branch above a quiet walled garden"),
    ("Joshua", 1, 9, 9, "a round shield and sword resting against a rock before a mountain pass, banners in the wind"),
    ("Jeremiah", 29, 11, 11, "an open road leading toward a walled city on a hill at sunrise"),
    ("Romans", 8, 28, 28, "a weaver's loom with an intricate tapestry being woven, threads coming together"),
    ("Psalms", 119, 105, 105, "an ancient oil lamp casting light along a dark rocky path at night"),
    ("John", 8, 12, 12, "sunbeams breaking through clouds into a dark valley"),
    ("Matthew", 11, 28, 29, "a weary traveller resting in the shade of a large tree beside a stone well"),
    ("Isaiah", 41, 10, 10, "a lion resting calmly on a rock above a valley"),
    ("Psalms", 18, 2, 2, "a stone fortress built on a high rocky cliff"),
    ("Proverbs", 18, 10, 10, "a strong stone tower on a hill with an open gate"),
    ("Hebrews", 6, 19, 19, "a ship's anchor holding firm on the sea floor beneath stormy waves"),
    ("Psalms", 1, 3, 3, "a large fruitful tree planted beside streams of water"),
    ("Jeremiah", 17, 7, 8, "a tree with deep roots spreading toward a river, leaves green in a dry land"),
    ("John", 15, 5, 5, "a grapevine with branches heavy with clusters of grapes"),
    ("Galatians", 5, 22, 23, "a branch laden with many different fruits: pomegranates, figs, grapes and olives"),
    ("Matthew", 6, 26, 26, "birds flying freely over ripe wheat fields and a barn"),
    ("Matthew", 6, 28, 29, "wild lilies blooming across a meadow"),
    ("Lamentations", 3, 22, 23, "the sun rising over a calm sea at early morning"),
    ("Psalms", 30, 5, 5, "night sky giving way to dawn over a sleeping village"),
    ("Psalms", 118, 24, 24, "morning sun shining over a village with people walking out to the fields"),
    ("Psalms", 19, 1, 1, "a vast starry sky over desert hills"),
    ("Psalms", 147, 3, 4, "countless stars above a shepherd's tent in the wilderness"),
    ("Genesis", 15, 5, 5, "an old man standing outside his tent looking up at a sky full of stars"),
    ("Psalms", 121, 1, 2, "a pilgrim with a staff looking up toward towering hills"),
    ("Isaiah", 43, 2, 2, "a traveller crossing a rushing river on stepping stones"),
    ("Mark", 4, 39, 39, "a small fishing boat on a sea that has suddenly become calm under clearing storm clouds"),
    ("Matthew", 5, 14, 14, "a city on a hill at night with its windows glowing"),
    ("Matthew", 7, 7, 7, "a heavy wooden door with an iron knocker, slightly open with light spilling out"),
    ("John", 3, 16, 16, "a cross on a hill with radiant light shining behind it"),
    ("Romans", 5, 8, 8, "an empty cross on a hill at sunset"),
    ("2 Corinthians", 5, 17, 17, "a new green shoot growing from an old tree stump"),
    ("Isaiah", 43, 19, 19, "a river flowing through a desert wasteland with new plants along its banks"),
    ("Galatians", 6, 9, 9, "sheaves of harvested wheat standing in a field with a sickle"),
    ("John", 12, 24, 24, "a single grain of wheat sprouting in the soil with ripe stalks above"),
    ("2 Timothy", 4, 7, 8, "a laurel wreath crown resting on an open scroll"),
    ("Hebrews", 12, 1, 1, "an ancient stone stadium with a running track and spectators in the stands"),
    ("Ephesians", 6, 10, 11, "a full suit of ancient armour: helmet, breastplate, shield and sword"),
    ("Psalms", 91, 4, 4, "a mother bird sheltering her chicks under her outstretched wings"),
    ("1 Corinthians", 13, 4, 7, "two doves perched together on a flowering branch"),
    ("Psalms", 51, 10, 10, "a clear spring of water flowing from a rock into a pool"),
    ("Proverbs", 4, 23, 23, "a walled garden with a fountain at its centre"),
    ("Psalms", 127, 1, 1, "builders raising the stone walls of a house with a watchman on the city wall"),
    ("Joshua", 24, 15, 15, "a family home with an open door and a lamp in the window"),
    ("Psalms", 37, 4, 4, "a garden in full bloom with roses and climbing vines"),
    ("John", 6, 35, 35, "loaves of bread and sheaves of wheat on a wooden table"),
    ("John", 10, 11, 11, "a shepherd carrying a lamb across his shoulders"),
    ("Isaiah", 26, 3, 3, "a small boat moored on a perfectly still lake beneath willows"),
    ("John", 14, 27, 27, "a dove flying low over calm water"),
    ("Matthew", 17, 20, 20, "a tiny mustard seedling in the foreground before a great mountain"),
    ("Isaiah", 54, 10, 10, "mountains and hills under a rainbow"),
    ("Romans", 15, 13, 13, "a fountain overflowing into a stone basin"),
    ("Numbers", 6, 24, 26, "the sun shining with broad rays over peaceful fields and a village"),
    ("Psalms", 8, 3, 4, "the moon and stars above a young shepherd lying in a field"),
    ("Micah", 6, 8, 8, "a traveller walking humbly along a country road with a staff"),
    ("Psalms", 55, 22, 22, "a pilgrim setting down a heavy load beside the road"),
    ("Deuteronomy", 31, 8, 8, "a path through the wilderness with a pillar of light going before"),
    ("Psalms", 16, 11, 11, "a path leading through an archway into a beautiful garden"),
    ("Zephaniah", 3, 17, 17, "songbirds singing on a blossoming branch"),
    ("Psalms", 139, 14, 14, "an intricate botanical study of ferns, leaves and flowers"),
    ("Isaiah", 40, 11, 11, "a shepherd gently gathering lambs into his arms"),
    ("Psalms", 27, 1, 1, "a lantern shining brightly in the darkness at the edge of a forest"),
    ("Romans", 12, 12, 12, "a lighthouse standing firm on rocks as waves crash"),
]

out = []
for book, ch, v1, v2, scene in PASSAGES:
    parts = []
    for v in range(v1, v2 + 1):
        src = {"1 Corinthians": "I Corinthians", "2 Corinthians": "II Corinthians", "2 Timothy": "II Timothy"}.get(book, book)
        t = bsb.get((src, ch, v))
        if t is None:
            sys.exit(f"missing {book} {ch}:{v}")
        parts.append(t)
    ref = f"{book} {ch}:{v1}" + (f"–{v2}" if v2 != v1 else "")
    text = " ".join(parts)
    # strip Psalm superscriptions that BSB folds into verse 1
    for pre in ["A Psalm of David. ", "For the choirmaster. A Psalm of David. ", "A song of ascents. Of Solomon. ",
                "A song of ascents. ", "Of David. "]:
        if text.startswith(pre):
            text = text[len(pre):]
            break
    # passage-specific trims (exact BSB wording kept, only cut at sentence boundaries)
    if ref == "Hebrews 6:19":
        text = "We have this hope as an anchor for the soul, firm and secure."
        ref = "Hebrews 6:19a"
    if ref == "Joshua 24:15":
        text = "As for me and my house, we will serve the LORD!"
        ref = "Joshua 24:15b"
    # balance curly double quotes broken by verse boundaries
    if text.count("“") < text.count("”") and text.endswith("”"):
        text = text[:-1]
    if text.count("“") < text.count("”"):
        text = "“" + text  # quote opened in an earlier verse
    if text.count("“") > text.count("”"):
        text = text + "”"
    out.append({"book": book, "chapter": ch, "v1": v1, "v2": v2, "ref": ref,
                "text": text, "scene": scene})

json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), "passages")
for o in out:
    print(f"{len(o['text'].split()):3d}w  {o['ref']}: {o['text']}")
