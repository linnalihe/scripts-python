import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

# mutagen is the only third-party dependency; fail early with a clear message
# if it isn't installed rather than crashing mid-run
try:
    from mutagen.id3 import ID3, TIT2, TPE1, TALB, TDRC, TRCK, TCON, ID3NoHeaderError
except ImportError:
    print("Error: mutagen is not installed. Run: pip install mutagen")
    sys.exit(1)

# Maps each CLI flag name to its ID3 frame ID and the mutagen class used to
# write it. Adding support for a new tag only requires a new entry here.
TAG_MAP = {
    "title":  ("TIT2", TIT2),   # song title
    "artist": ("TPE1", TPE1),   # lead performer / artist
    "album":  ("TALB", TALB),   # album name
    "year":   ("TDRC", TDRC),   # recording year
    "track":  ("TRCK", TRCK),   # track number (e.g. "3" or "3/12")
    "genre":  ("TCON", TCON),   # genre string
}


def update_file(path: Path, updates: dict[str, str]) -> None:
    # Load existing ID3 tags; if the file has no ID3 header at all, start fresh
    try:
        tags = ID3(path)
    except ID3NoHeaderError:
        tags = ID3()

    # Apply each requested update, recording the before/after values for the summary
    changes = []
    for field, value in updates.items():
        frame_id, frame_cls = TAG_MAP[field]
        old = str(tags.get(frame_id, "")).strip()
        # encoding=3 means UTF-8
        tags[frame_id] = frame_cls(encoding=3, text=value)
        changes.append((field, old or "(none)", value))

    # Write to a temp file in the same directory, then atomically rename over the
    # original. This ensures a crash or disk-full error during the write leaves
    # the original file untouched rather than partially overwritten.
    fd, tmp_path = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    tmp = Path(tmp_path)
    try:
        os.close(fd)
        shutil.copy2(path, tmp)  # copy audio data so mutagen can locate it
        tags.save(tmp)
        tmp.replace(path)        # atomic rename on the same filesystem
    except Exception:
        tmp.unlink(missing_ok=True)
        raise

    # Print per-file change summary
    print(f"{path.name}")
    for field, old, new in changes:
        print(f"  {field}: {old!r} -> {new!r}")


def collect_mp3s(path: Path) -> list[Path]:
    # Recurse into subdirectories so --dir works on nested album folders
    return sorted(path.rglob("*.mp3"))


def main():
    # --- Argument parsing ---
    parser = argparse.ArgumentParser(description="Batch-update ID3 metadata tags on MP3 files.")

    # --file and --dir are mutually exclusive; exactly one is required
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--file", metavar="FILE", help="Single MP3 file to update")
    source.add_argument("--dir",  metavar="DIR",  help="Directory of MP3 files to update (recursive)")

    # All tag flags are optional; omitted ones are left unchanged on the file
    parser.add_argument("--artist", metavar="ARTIST")
    parser.add_argument("--album",  metavar="ALBUM")
    parser.add_argument("--title",  metavar="TITLE")
    parser.add_argument("--year",   metavar="YEAR")
    parser.add_argument("--track",  metavar="TRACK")
    parser.add_argument("--genre",  metavar="GENRE")

    args = parser.parse_args()

    # Build a dict of only the tags the user actually passed
    updates = {
        field: getattr(args, field)
        for field in TAG_MAP
        if getattr(args, field) is not None
    }

    if not updates:
        parser.error("Provide at least one tag to update (--artist, --album, --title, --year, --track, --genre).")

    # --- Resolve input files ---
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

    # --- Process files and print summary ---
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
