# unzip-files

Scans a directory for `.zip` files and extracts each one to a subfolder of the same name. The script extracts one level only — if a zip contains another zip inside it, the inner zip will not be extracted automatically.

Example: `documents/archive.zip` → `documents/archive/`

At the end, the script reports how many zip files were extracted.

---

## Requirements

| Requirement | Used for |
|-------------|----------|
| Python 3.6+ | Running the script |

No external libraries needed — the script uses only the Python standard library.

---

## Running the script

```bash
python main.py
```

### Answer the prompts

The script will ask three questions before making any changes:

1. **Folder path** — Type the path to the folder you want to process, then press Enter. Press Enter without typing anything to use the current directory. Tab-completion is supported.

2. **Delete zip files after extraction?** — Type `y` and press Enter to delete each zip file after it has been successfully extracted. Press Enter without typing anything (or type `n`) to keep the original zip files.

3. **Dry run?** — Press Enter (or type `Y`) to preview which zip files would be extracted without making any changes. Type `n` and press Enter to extract for real.

### Example output

```
Found 3 zip file(s).

[ZIP] /Users/you/documents/reports.zip
  EXTRACTED: reports.zip
          →  reports/

[ZIP] /Users/you/documents/archive.zip
  EXTRACTED: archive.zip
          →  archive/

[ZIP] /Users/you/documents/old/backup.zip
  EXTRACTED: backup.zip
          →  backup/

Done! 3/3 zip file(s) extracted.
```

### Tips

- Always run with dry run first to confirm the script has found the right zip files before extracting.
- If a zip file is corrupt or is not a valid zip, the script will skip it with a warning and continue.
- If the target folder already exists, the script will create a new folder with a numeric suffix (e.g. `archive-1/`) rather than overwriting anything.
- The script only extracts one level. If a zip contains another zip inside it, the inner zip will appear as a file in the extracted folder but will not be extracted automatically. Run the script again on the same folder to extract it.
