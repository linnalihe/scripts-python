# update-music-metadata

A CLI script for batch-updating ID3 metadata tags on MP3 files.

## Requirements

- Python 3.10+
- [mutagen](https://mutagen.readthedocs.io/)

```bash
pip install mutagen
```

## Usage

### Update a single file

```bash
python main.py --file song.mp3 --artist "Arctic Monkeys" --album "AM"
```

### Update all MP3s in a directory

```bash
python main.py --dir ./music --artist "Arctic Monkeys" --album "AM"
```

`--dir` is recursive — it finds MP3s in subdirectories too.

### Available tag flags

| Flag | ID3 tag | Example |
|------|---------|---------|
| `--artist` | TPE1 | `"Arctic Monkeys"` |
| `--album` | TALB | `"AM"` |
| `--title` | TIT2 | `"Do I Wanna Know?"` |
| `--year` | TDRC | `"2013"` |
| `--track` | TRCK | `"1"` or `"1/12"` |
| `--genre` | TCON | `"Indie Rock"` |

Any omitted flag is left unchanged on the file.

## Output

The script prints a summary of every change made per file:

```
Do I Wanna Know?.mp3
  artist: '(none)' -> 'Arctic Monkeys'
  album: 'old album' -> 'AM'

Done: 1 updated, 0 error(s).
```

## Notes

- Only MP3 files are supported.
- Files with no existing ID3 header are handled — tags are created from scratch.
- Writes are atomic: each file is written to a temp file first, then renamed over the original. If the process is interrupted mid-write (crash, disk full, etc.), the original file is left untouched.
- If a file fails to update (e.g. permissions error), it is skipped and counted in the error total; other files still process.
