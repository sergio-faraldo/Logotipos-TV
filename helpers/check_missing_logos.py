import os
from pathlib import Path

def find_missing_logos(channels_file=None, logos_dir=None):
    base_dir = Path(__file__).resolve().parent.parent if Path(__file__).parent.name == "helpers" else Path(__file__).resolve().parent
    
    if channels_file is None:
        channels_file = base_dir / "helpers" / "channels"
    else:
        channels_file = Path(channels_file)
        
    if logos_dir is None:
        logos_dir = base_dir / "logos"
    else:
        logos_dir = Path(logos_dir)

    if not channels_file.is_file():
        print(f"Error: Channels file not found at '{channels_file}'")
        return []

    if not logos_dir.is_dir():
        print(f"Error: Logos directory not found at '{logos_dir}'")
        return []

    # Get set of all logo filenames (both as exact and lower-cased)
    logo_files = {f.name.lower() for f in logos_dir.iterdir() if f.is_file()}

    missing = []
    with open(channels_file, "r", encoding="utf-8") as f:
        for line_num, raw_line in enumerate(f, start=1):
            line = raw_line.strip()
            if not line:
                continue
            
            # If the entry does not specify an extension, check with .png or as given
            candidate = line.lower()
            if not os.path.splitext(candidate)[1]:
                candidate_png = f"{candidate}.png"
            else:
                candidate_png = candidate

            if candidate not in logo_files and candidate_png not in logo_files:
                missing.append(line)

    return missing

def main():
    missing = find_missing_logos()
    if missing:
        print(f"Missing logos ({len(missing)}):")
        for channel in missing:
            print(f" - {channel}")
    else:
        print("All channel logos are present!")

if __name__ == "__main__":
    main()
