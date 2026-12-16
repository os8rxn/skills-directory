# Exports and series

Reuse one standalone GLB per subject or branch. Share repeated meshes and materials. Render its 960 × 960 PNG with 8% margins, slightly elevated near-frontal framing and upper-left light. Omit lettering and unrequested props or figures.

Run `python3 scripts/library.py plan briefs.csv` from the skill directory. Use public details only. Preserve leading zeros in reference IDs. Mark verified subjects `observed`.

```csv
id,subject,detail,basis,references
harbor-terminal,Harbor terminal,Curved roof over a jet bridge,imagined,sg-jewel
```

Each job names a model and preview. Style paths start at `references/images/`. Export outside the skill.

When asked to add a reference, save the preview under `references/images/`, register it in [catalog.csv](catalog.csv) and run `python3 scripts/library.py check`.
