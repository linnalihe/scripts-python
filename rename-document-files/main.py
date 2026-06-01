import os
import glob

try:
    import readline

    def _path_completer(text, state):
        matches = glob.glob(os.path.expanduser(text) + "*")
        matches = [m + "/" if os.path.isdir(m) else m for m in matches]
        return matches[state] if state < len(matches) else None

    readline.set_completer(_path_completer)
    readline.set_completer_delims(" \t\n;")
    if "libedit" in getattr(readline, "__doc__", ""):
        readline.parse_and_bind("bind ^I rl_complete")
    else:
        readline.parse_and_bind("tab: complete")
except ImportError:
    pass


def replace_spaces(name, sep):
    return name.replace(" ", sep)


def safe_rename(src, dst, dry_run):
    if src == dst:
        return dst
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


# --- Main ---
folder = input("Folder path (or Enter for current dir): ").strip() or "."
folder = os.path.realpath(os.path.expanduser(folder))
if not os.path.isdir(folder):
    print(f"Error: '{folder}' is not a valid directory.")
    exit(1)

sep_input = input("Replacement character for spaces (or Enter for '_'): ").strip()
sep = sep_input if sep_input else "_"
if "/" in sep or "\0" in sep:
    print("Error: separator cannot contain '/' or a null byte.")
    exit(1)

dry_run = input("Dry run? (Y/n): ").strip().lower() != "n"

# Collect all entries depth-first (topdown=False ensures children are renamed before parents)
renames = []
for dirpath, dirnames, filenames in os.walk(folder, topdown=False):
    for filename in filenames:
        if " " in filename:
            renames.append(os.path.join(dirpath, filename))
    if dirpath != folder and " " in os.path.basename(dirpath):
        renames.append(dirpath)

files_count = sum(1 for p in renames if os.path.isfile(p))
dirs_count = sum(1 for p in renames if os.path.isdir(p))

if not renames:
    print("\nNo files or folders with spaces found.")
    exit()

print(f"\nFound {files_count} file(s) and {dirs_count} folder(s) with spaces.\n")

for path in renames:
    parent = os.path.dirname(path)
    old_name = os.path.basename(path)
    new_name = replace_spaces(old_name, sep)
    new_path = os.path.join(parent, new_name)
    safe_rename(path, new_path, dry_run)

print("Done!" + (" (dry run — no files changed)" if dry_run else ""))
