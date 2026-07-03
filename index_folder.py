#!/usr/bin/env python3
"""
index_folder.py

Looks at every file in a folder and writes a Markdown file listing each
file's name, type, and last-modified date, sorted by date (oldest first).

Usage:
    python index_folder.py /path/to/folder
    python index_folder.py /path/to/folder my_output.md
"""

import sys
import os
from datetime import datetime


def collect_file_info(folder_path, skip_path=None):
    """Look at every file directly inside folder_path and gather info about it."""
    entries = []
    skip_name = os.path.basename(skip_path) if skip_path else None

    for name in os.listdir(folder_path):
        # Don't index the output file we're about to write/overwrite.
        if name == skip_name:
            continue

        full_path = os.path.join(folder_path, name)

        # Skip sub-folders — we only care about files.
        if not os.path.isfile(full_path):
            continue

        # The "type" is just the file extension, e.g. ".pdf", ".txt".
        # If there's no extension, we call it "no extension".
        _, extension = os.path.splitext(name)
        file_type = extension[1:].upper() if extension else "no extension"

        # Get the last-modified time and convert it to a readable date.
        modified_timestamp = os.path.getmtime(full_path)
        modified_date = datetime.fromtimestamp(modified_timestamp)

        entries.append({
            "name": name,
            "type": file_type,
            "modified": modified_date,
        })

    return entries


def write_markdown(entries, output_path, folder_path):
    """Write the collected file info out as Markdown: a full table sorted by
    date, followed by the same files grouped by type."""
    # Sort oldest to newest by last-modified date.
    entries.sort(key=lambda entry: entry["modified"])

    with open(output_path, "w") as f:
        f.write(f"# Index of {folder_path}\n\n")
        f.write(f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")

        f.write("## All Files (by date)\n\n")
        f.write("| Filename | Type | Last Modified |\n")
        f.write("|----------|------|----------------|\n")
        for entry in entries:
            date_str = entry["modified"].strftime("%Y-%m-%d %H:%M")
            f.write(f"| {entry['name']} | {entry['type']} | {date_str} |\n")

        # Group the same entries by their type, e.g. all PDFs together.
        by_type = {}
        for entry in entries:
            by_type.setdefault(entry["type"], []).append(entry)

        f.write("\n## Grouped by Type\n")
        for file_type in sorted(by_type.keys()):
            f.write(f"\n### {file_type} ({len(by_type[file_type])})\n\n")
            f.write("| Filename | Last Modified |\n")
            f.write("|----------|----------------|\n")
            for entry in by_type[file_type]:
                date_str = entry["modified"].strftime("%Y-%m-%d %H:%M")
                f.write(f"| {entry['name']} | {date_str} |\n")


def main():
    if len(sys.argv) < 2:
        print("Usage: python index_folder.py /path/to/folder [output.md]")
        sys.exit(1)

    folder_path = sys.argv[1]

    if not os.path.isdir(folder_path):
        print(f"Error: '{folder_path}' is not a valid folder.")
        sys.exit(1)

    # Default output file is "index.md" placed inside the folder you scanned.
    if len(sys.argv) >= 3:
        output_path = sys.argv[2]
    else:
        output_path = os.path.join(folder_path, "index.md")

    entries = collect_file_info(folder_path, skip_path=output_path)
    write_markdown(entries, output_path, folder_path)

    print(f"Done! Indexed {len(entries)} file(s) into '{output_path}'.")


if __name__ == "__main__":
    main()
