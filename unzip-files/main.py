import os
import glob
import zipfile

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


def extract_zip(zip_path, dry_run):
    # Determine the target folder: same name as the zip file, minus the .zip extension
    parent = os.path.dirname(zip_path)
    stem = os.path.splitext(os.path.basename(zip_path))[0]
    target = os.path.join(parent, stem)

    # If the target folder already exists, append a numeric suffix to avoid overwriting
    if os.path.exists(target):
        suffix = 1
        while os.path.exists(f"{target}-{suffix}"):
            suffix += 1
        target = f"{target}-{suffix}"

    if dry_run:
        print(f"  DRY RUN: {os.path.basename(zip_path)}\n        →  {os.path.relpath(target, parent)}/\n")
        return True

    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            # Guard against zip slip: a crafted zip can contain entries with '..'
            # paths that would write files outside the target folder. Validate all
            # members up front before extracting anything.
            target_real = os.path.realpath(target) + os.sep
            for member in zf.infolist():
                member_path = os.path.realpath(os.path.join(target, member.filename))
                if not (member_path + os.sep).startswith(target_real):
                    raise Exception(f"unsafe path in zip entry: {member.filename}")
            zf.extractall(target)
        print(f"  EXTRACTED: {os.path.basename(zip_path)}\n          →  {os.path.relpath(target, parent)}/\n")
        return True
    except zipfile.BadZipFile:
        print(f"  SKIPPED (corrupt or not a real zip): {os.path.basename(zip_path)}\n")
        return False
    except Exception as e:
        print(f"  FAILED: {os.path.basename(zip_path)} — {e}\n")
        return False


# --- Collect inputs ---
folder = input("Folder path (or Enter for current dir): ").strip() or "."
# Resolve ~ and any relative path components to an absolute path
folder = os.path.realpath(os.path.expanduser(folder))
if not os.path.isdir(folder):
    print(f"Error: '{folder}' is not a valid directory.")
    exit(1)

# Offer to delete zip files after successful extraction
delete_after = input("Delete zip files after extraction? (y/N): ").strip().lower() == "y"

# Default to dry run so the user can preview changes before applying them
dry_run = input("Dry run? (Y/n): ").strip().lower() != "n"

# --- Find all zip files ---
# Scan the full directory tree up front so we only process the original zips,
# not any zips that happen to be inside the newly extracted folders.
zips = sorted(
    os.path.join(dirpath, filename)
    for dirpath, _, filenames in os.walk(folder)
    for filename in filenames
    if filename.lower().endswith(".zip")
)

if not zips:
    print("\nNo zip files found.")
    exit()

print(f"\nFound {len(zips)} zip file(s).\n")

# --- Extract ---
extracted = 0
for zip_path in zips:
    print(f"[ZIP] {zip_path}")
    ok = extract_zip(zip_path, dry_run)
    if ok:
        extracted += 1
        if not dry_run and delete_after:
            os.remove(zip_path)
            print(f"  DELETED: {os.path.basename(zip_path)}\n")

print(f"\nDone! {extracted}/{len(zips)} zip file(s) extracted." + (" (dry run — no files changed)" if dry_run else ""))
