# Timeline and series

Keep the camera height, light and scale consistent. For three studies use A for contents, B for a scene and C for a mechanism. Save each PNG separately. Reuse one drawing per place with distinct IDs for different branches. Keep names of companions, dates and private notes outside the library.

## Plan a batch

From the skill directory, use Python 3.9+ and a public visual brief per row. Preserve leading zeros. Use one or two reference IDs. Mark a real place observed only after [checking its photograph](places.md). These examples are fictional.

```csv
id,subject,detail,basis,references
harbor-terminal,Harbor terminal,Curving roof above an enclosed jet bridge,imagined,sg-jewel 206
orchard-market,Orchard market,Corner window with a single crate of pears,imagined,sg-lau-pa-sat 275
```

`python3 scripts/library.py plan briefs.csv` prints one 3D job per unique ID. Paths start at `references/images/`. Pass the selected PNGs to the image generator. Render each job separately outside the skill. Check silhouette, inlays and joins at full size and 96 px. Keep lighting consistent on dark backgrounds without inverting the image. Report resampling.

## Add a reference when requested

After visual review, save one 960 × 960 PNG and add its stable ID, subject, category, city if known, brief and image path to [catalog.csv](catalog.csv). Run `python3 scripts/library.py check` for coverage, size and duplicates. Keep the visual guide selective.
