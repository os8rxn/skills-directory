"""Search local style references and turn public drawing briefs into a render list."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import struct
import unicodedata

REFS = Path(__file__).resolve().parents[1] / "references"
IMAGES = REFS / "images"
CURRENT = {"places", "fine-inlay", "miniatures"}


def load_catalog():
    records = {}
    with (REFS / "catalog.csv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            key = row["id"].casefold()
            image = IMAGES / row["image"]
            if not key or key in records:
                raise ValueError(f"Missing or repeated reference ID {key}")
            if not image.resolve().is_relative_to(IMAGES.resolve()) or not image.is_file():
                raise ValueError(f"Invalid reference path {image}")
            records[key] = row
    return records


def words(value):
    plain = unicodedata.normalize("NFKD", value.casefold())
    plain = "".join(c for c in plain if not unicodedata.combining(c))
    return re.findall(r"\w+", plain.replace("’", "").replace("'", ""))


def find(records, args):
    query = " ".join(args.query)
    exact = records.get(query.casefold())
    matches = []
    for row in records.values():
        if exact and row != exact:
            continue
        if not exact and Path(row["image"]).parts[0] not in CURRENT and not args.archive:
            continue
        terms = words(" ".join(row.values()))
        if exact or all(word in terms for word in words(query)):
            matches.append(row)
    if not matches:
        raise ValueError("No match. Try a single subject or use --archive.")
    for row in matches:
        print(row["id"], row["subject"], row["city"], IMAGES / row["image"], sep="\t")


def check(records):
    seen = {}
    listed = set()
    for row in records.values():
        image = IMAGES / row["image"]
        data = image.read_bytes()
        if data[:8] != b"\x89PNG\r\n\x1a\n" or data[-8:] != b"IEND\xaeB`\x82":
            raise ValueError(f"Invalid PNG {image}")
        w, h = struct.unpack(">II", data[16:24])
        if (w, h) != (960, 960):
            raise ValueError(f"Unexpected size {w} by {h} for {image}")
        digest = hashlib.sha256(data).digest()
        if digest in seen:
            raise ValueError(f"Duplicate images {image} and {seen[digest]}")
        seen[digest] = image
        listed.add(image)
    if not listed or listed != set(IMAGES.rglob("*.png")):
        raise ValueError("The catalog and PNG folder differ.")
    print(f"Checked {len(listed)} distinct 960 × 960 PNGs. Review 3D appearance visually.")


def plan(records, file):
    """Accept only illustration fields. Never copy event metadata into a brief."""
    jobs = {}
    for line, row in enumerate(csv.DictReader(file), 2):
        key = (row.get("id") or "").strip()
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key):
            raise ValueError(f"Row {line} needs a stable lowercase ID.")
        subject = (row.get("subject") or "").strip()
        detail = (row.get("detail") or "").strip()
        source = (row.get("basis") or "").strip()
        if not subject or not detail or source not in ("observed", "imagined"):
            raise ValueError(f"Check subject, detail and basis on row {line}.")
        refs = (row.get("references") or "").split()
        if not 1 <= len(refs) <= 2 or any(r.casefold() not in records for r in refs):
            raise ValueError(f"Choose one or two catalog IDs on row {line}.")
        treatment = (row.get("treatment") or "").strip().lower() or "3d"
        if treatment != "3d":
            raise ValueError(f"This skill renders 3D miniatures only. Check treatment on row {line}.")
        job = {
            "treatment": "3D",
            "style": "Monochrome 3D scale miniature with fine Indic inlays, modeled surfaces, soft directional light and subtle contact shadow",
            "review": "Check two signs of volume on the subject at 96 px and full size. Reject flat drawings.",
            "output": key + ".png", "size": 960, "subject": subject,
            "detail": detail, "basis": source,
            "references": [records[r.casefold()]["image"] for r in refs],
        }
        if key in jobs and jobs[key] != job:
            raise ValueError(f"Conflicting briefs for {key}. Give separate branches distinct IDs.")
        jobs[key] = job
    if not jobs:
        raise ValueError("The brief list is empty.")
    for job in jobs.values():
        print(json.dumps(job, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    search = commands.add_parser("find", help="Search subject, location, visual features or exact ID")
    search.add_argument("query", nargs="+")
    search.add_argument("--archive", action="store_true")
    commands.add_parser("check", help="Check catalog membership, PNG framing, size and uniqueness")
    batch = commands.add_parser("plan", help="Print one drawing job per distinct POI as JSON lines")
    batch.add_argument("file", type=argparse.FileType("r", encoding="utf-8-sig"))
    args = parser.parse_args()
    try:
        records = load_catalog()
        if args.action == "find":
            find(records, args)
        elif args.action == "plan":
            plan(records, args.file)
        else:
            check(records)
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
