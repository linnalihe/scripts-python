import argparse
import os
import sys
from pathlib import Path

try:
    from mutagen.id3 import ID3, TIT2, TPE1, TALB, TDRC, TRCK, TCON, ID3NoHeaderError
except ImportError:
    print("Error: mutagen is not installed. Run: pip install mutagen")
    sys.exit(1)

TAG_MAP = {
    "title":  ("TIT2", TIT2),
    "artist": ("TPE1", TPE1),
    "album":  ("TALB", TALB),
    "year":   ("TDRC", TDRC),
    "track":  ("TRCK", TRCK),
    "genre":  ("TCON", TCON),
}


def update_file(path: Path, updates: dict[str, str]) -> None:
    try:
        tags = ID3(path)
    except ID3NoHeaderError:
        tags = ID3()

    changes = []
    for field, value in updates.items():
        frame_id, frame_cls = TAG_MAP[field]
        old = str(tags.get(frame_id, "")).strip()
        tags[frame_id] = frame_cls(encoding=3, text=value)
        changes.append((field, old or "(none)", value))

    tags.save(path)

    print(f"{path.name}")
    for field, old, new in changes:
        print(f"  {field}: {old!r} -> {new!r}")


def collect_mp3s(path: Path) -> list[Path]:
    return sorted(path.rglob("*.mp3"))


def main():
    parser = argparse.ArgumentParser(description="Batch-update ID3 metadata tags on MP3 files.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--file", metavar="FILE", help="Single MP3 file to update")
    source.add_argument("--dir",  metavar="DIR",  help="Directory of MP3 files to update")

    parser.add_argument("--artist", metavar="ARTIST")
    parser.add_argument("--album",  metavar="ALBUM")
    parser.add_argument("--title",  metavar="TITLE")
    parser.add_argument("--year",   metavar="YEAR")
    parser.add_argument("--track",  metavar="TRACK")
    parser.add_argument("--genre",  metavar="GENRE")

    args = parser.parse_args()

    updates = {
        field: getattr(args, field)
        for field in TAG_MAP
        if getattr(args, field) is not None
    }

    if not updates:
        parser.error("Provide at least one tag to update (--artist, --album, --title, --year, --track, --genre).")

    if args.file:
        target = Path(args.file)
        if not target.is_file():
            parser.error(f"File not found: {args.file}")
        if target.suffix.lower() != ".mp3":
            parser.error(f"Not an MP3 file: {args.file}")
        files = [target]
    else:
        target = Path(args.dir)
        if not target.is_dir():
            parser.error(f"Directory not found: {args.dir}")
        files = collect_mp3s(target)
        if not files:
            print(f"No MP3 files found in {args.dir}")
            sys.exit(0)

    updated = 0
    errors = 0
    for mp3 in files:
        try:
            update_file(mp3, updates)
            updated += 1
        except Exception as e:
            print(f"  ERROR {mp3.name}: {e}")
            errors += 1

    print(f"\nDone: {updated} updated, {errors} error(s).")


if __name__ == "__main__":
    main()
