import os
import glob

# Enable tab-completion for folder path input.
# readline is not available on all platforms, so we fall back silently if missing.
try:
    import readline

    def _path_completer(text, state):
        matches = glob.glob(os.path.expanduser(text) + "*")
        matches = [m + "/" if os.path.isdir(m) else m for m in matches]
        return matches[state] if state < len(matches) else None

    readline.set_completer(_path_completer)
    readline.set_completer_delims(" \t\n;")
    # macOS uses libedit which requires a different binding
    if "libedit" in getattr(readline, "__doc__", ""):
        readline.parse_and_bind("bind ^I rl_complete")
    else:
        readline.parse_and_bind("tab: complete")
except ImportError:
    pass


def normalize_name(name, sep):
    # Replace every space with the chosen separator and lowercase the result
    return name.replace(" ", sep).lower()


def safe_rename(src, dst, dry_run):
    # Skip if the name is already correct
    if src == dst:
        return dst
    # If the target name already exists, append a numeric suffix to avoid overwriting
    if os.path.exists(dst):
        base, ext = os.path.splitext(dst)
        suffix = 1
        while os.path.exists(f"{base}-{suffix}{ext}"):
            suffix += 1
        dst = f"{base}-{suffix}{ext}"
    if dry_run:
        print(f"  DRY RUN: {os.path.basename(src)}\n        →  {os.path.basename(dst)}\n")
    else:
        os.rename(src, dst)
        print(f"  RENAMED: {os.path.basename(src)}\n       →  {os.path.basename(dst)}\n")
    return dst


# --- Collect inputs ---
folder = input("Folder path (or Enter for current dir): ").strip() or "."
# Resolve ~ and any relative path components to an absolute path
folder = os.path.realpath(os.path.expanduser(folder))
if not os.path.isdir(folder):
    print(f"Error: '{folder}' is not a valid directory.")
    exit(1)

sep_input = input("Replacement character for spaces (or Enter for '_'): ").strip()
sep = sep_input if sep_input else "_"
# '/' is a path separator and '\0' is a null byte — both are invalid in Linux filenames
if "/" in sep or "\0" in sep:
    print("Error: separator cannot contain '/' or a null byte.")
    exit(1)

# Default to dry run so the user can preview changes before applying them
dry_run = input("Dry run? (Y/n): ").strip().lower() != "n"

# --- Build the rename list ---
# Walk the directory tree bottom-up (topdown=False) so that files are always
# added before their containing folder. This ensures we rename files using the
# original folder path, then rename the folder itself — avoiding stale paths.
renames = []
for dirpath, dirnames, filenames in os.walk(folder, topdown=False):
    for filename in filenames:
        if " " in filename or filename != filename.lower():
            renames.append(os.path.join(dirpath, filename))
    # Exclude the root folder itself — only rename entries inside it
    base = os.path.basename(dirpath)
    if dirpath != folder and (" " in base or base != base.lower()):
        renames.append(dirpath)

# Count files vs folders before any renaming happens
files_count = sum(1 for p in renames if os.path.isfile(p))
dirs_count = sum(1 for p in renames if os.path.isdir(p))

if not renames:
    print("\nNo files or folders need renaming.")
    exit()

print(f"\nFound {files_count} file(s) and {dirs_count} folder(s) with spaces.\n")

# --- Perform renames ---
for path in renames:
    parent = os.path.dirname(path)
    old_name = os.path.basename(path)
    new_name = normalize_name(old_name, sep)
    new_path = os.path.join(parent, new_name)
    safe_rename(path, new_path, dry_run)

print("Done!" + (" (dry run — no files changed)" if dry_run else ""))
