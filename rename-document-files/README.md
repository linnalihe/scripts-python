# rename-document-files

Recursively renames all files and folders inside a directory to remove spaces from their names.

Spaces are replaced with a separator of your choice (default: `_`). Folders are renamed after their contents, so paths stay valid throughout.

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

2. **Replacement character** — Type the character (or string) to use in place of spaces, then press Enter. Press Enter without typing anything to use `_`.

3. **Dry run?** — Press Enter (or type `Y`) to preview what would be renamed without making any changes. Type `n` and press Enter to rename for real.

### Tips

- Always run with dry run first to check the output looks correct before committing to the rename.
- The script handles name collisions automatically — if the target name already exists, it appends a numeric suffix (e.g. `my_file-1.txt`).
- The root folder you pass in is never renamed, only its contents.
