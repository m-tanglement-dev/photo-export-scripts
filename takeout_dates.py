#!/usr/bin/env python3
"""Put the date Google Photos knows back into the photos and videos of a Google Takeout export.

Run it in the folder that holds the unzipped "Takeout" folder:

    python takeout_dates.py

It copies every photo and video into a new folder, "finished", and writes the date from the
.json file that belongs to it. Your export stays as it is. Needs ExifTool (https://exiftool.org/).
Dates only: places are not written. MIT license.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

PHOTOS = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".tif", ".tiff", ".dng", ".webp", ".gif"}
VIDEOS = {".mp4", ".mov", ".m4v", ".3gp"}
FILE_TIME_ONLY = {".avi", ".mkv", ".webm", ".mpg", ".mpeg", ".wmv", ".bmp"}
MEDIA = PHOTOS | VIDEOS | FILE_TIME_ONLY
EDITED = ("-edited", "-bearbeitet", "-modifié", "-editado", "-modificato", "-bewerkt")
NUMBER = re.compile(r"\((\d+)\)$")
# Google shortens long file names; a name this long may be only the start of the one in the .json.
CUT_NAME = 44


def read_sidecar(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        stamp = int(data["photoTakenTime"]["timestamp"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    name = os.path.basename(path)[:-len(".json")]
    number = None
    found = NUMBER.search(name)
    if found:
        number, name = found.group(1), name[:found.start()]
    head, dot, tail = name.rpartition(".")
    if dot and "supplemental-metadata".startswith(tail):
        name = head
    return {"key": name, "number": number, "title": data.get("title") or "", "time": stamp}


def candidates(name, entries, exact_only):
    """The sidecar entries that fit one file name, most certain rule first."""
    hits = [e for e in entries if e["number"] is None and e["key"] == name]
    if hits:
        return hits
    stem, ext = os.path.splitext(name)
    number = None
    found = NUMBER.search(stem)
    if found:
        number, stem = found.group(1), stem[:found.start()]
    full = stem + ext
    rules = [lambda e: e["key"] == full, lambda e: e["title"] == full]
    if not exact_only and len(full) >= CUT_NAME:
        rules.append(lambda e: e["title"].startswith(stem) and e["title"].endswith(ext))
    for rule in rules:
        hits = [e for e in entries if e["number"] == number and rule(e)]
        if hits:
            return hits
    return []


def names_to_try(name):
    yield name
    stem, ext = os.path.splitext(name)
    found = NUMBER.search(stem)
    number = found.group(0) if found else ""
    plain = stem[:len(stem) - len(number)]
    for ending in EDITED:
        if plain.lower().endswith(ending):
            yield plain[:-len(ending)] + number + ext


def find_time(folder, name, sidecars, same_album):
    """Return (timestamp, None), or (None, reason). Never guesses between two different dates."""
    for exact_only, folders in ((False, [folder]), (True, same_album)):
        for attempt in names_to_try(name):
            hits = [e for d in folders for e in candidates(attempt, sidecars.get(d, []), exact_only)]
            times = {e["time"] for e in hits}
            if len(times) == 1:
                return times.pop(), None
            if times:
                return None, "several .json files with different dates fit this name"
    return None, "no .json file for it"


class ExifTool:
    def __init__(self, program):
        self.process = subprocess.Popen(
            [program, "-stay_open", "True", "-@", "-", "-common_args", "-charset", "filename=utf8"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            encoding="utf-8", errors="replace")

    def run(self, args):
        self.process.stdin.write("\n".join(args) + "\n-execute\n")
        self.process.stdin.flush()
        lines = []
        for line in self.process.stdout:
            if line.strip() == "{ready}":
                break
            lines.append(line.strip())
        return lines

    def close(self):
        self.process.stdin.write("-stay_open\nFalse\n")
        self.process.stdin.flush()
        self.process.wait()


def write_date(tool, path, stamp):
    """Return None when the date is inside the file, else what ExifTool said."""
    ext = os.path.splitext(path)[1].lower()
    try:
        local = time.localtime(stamp)
        os.utime(path, (stamp, stamp))
    except (OSError, OverflowError, ValueError):
        return "this computer cannot set a date that old"
    text = time.strftime("%Y:%m:%d %H:%M:%S", local)
    problem = None
    if ext in PHOTOS:
        out = tool.run(["-overwrite_original", "-DateTimeOriginal=" + text, "-CreateDate=" + text, path])
    elif ext in VIDEOS:
        offset = time.strftime("%z", local)
        value = text + offset[:3] + ":" + offset[3:]
        out = tool.run(["-overwrite_original", "-api", "QuickTimeUTC=1",
                        "-CreateDate=" + value, "-ModifyDate=" + value,
                        "-TrackCreateDate=" + value, "-MediaCreateDate=" + value, path])
    else:
        out = None
        problem = "this kind of file holds no date ExifTool can write"
    if out is not None and not any(line.startswith("1 image files updated") for line in out):
        problem = next((line for line in out if line.startswith("Error")), "ExifTool did not write it")
        problem = problem.split(" - ")[0]
    os.utime(path, (stamp, stamp))  # ExifTool moved the file date when it rewrote the file
    return problem


def main():
    # Parts unzipped separately ("Takeout", "Takeout 2") are read together.
    parts = [d for d in os.listdir(".") if d.startswith("Takeout") and os.path.isdir(d)]
    source = sys.argv[1] if len(sys.argv) > 1 else ("Takeout" if parts == ["Takeout"] else ".")
    source = os.path.abspath(source)
    target = os.path.abspath("finished")
    program = shutil.which("exiftool") or shutil.which("exiftool", path=os.getcwd())
    if not program:
        sys.exit("ExifTool was not found. Install it from https://exiftool.org/ and run this again.")

    sidecars, media = {}, []
    for folder, subfolders, files in os.walk(source):
        subfolders[:] = sorted(d for d in subfolders if os.path.join(folder, d) != target)
        for name in sorted(files):
            ext = os.path.splitext(name)[1].lower()
            path = os.path.join(folder, name)
            if ext == ".json":
                entry = read_sidecar(path)
                if entry:
                    sidecars.setdefault(folder, []).append(entry)
            elif ext in MEDIA:
                media.append((folder, name))
    if not media:
        sys.exit("No photos or videos found in " + source)

    albums = {}
    for folder, _ in media:
        albums[folder] = [d for d in sidecars
                          if d != folder and os.path.basename(d) == os.path.basename(folder)]

    stills = {}
    for folder, name in media:
        stem, ext = os.path.splitext(name)
        if ext.lower() in PHOTOS:
            stills.setdefault((folder, stem), []).append(name)

    tool = ExifTool(program)
    dated, problems = 0, []
    for folder, name in media:
        shown = os.path.relpath(os.path.join(folder, name), source)
        stamp, reason = find_time(folder, name, sidecars, albums[folder])
        stem, ext = os.path.splitext(name)
        if stamp is None and ext.lower() in VIDEOS:
            # The video half of a live or motion photo shares the .json of the photo.
            for still in stills.get((folder, stem), []):
                stamp = find_time(folder, still, sidecars, albums[folder])[0]
                if stamp is not None:
                    break
        copy = os.path.join(target, shown)
        os.makedirs(os.path.dirname(copy), exist_ok=True)
        shutil.copy2(os.path.join(folder, name), copy)
        if stamp is None:
            problems.append((shown, "not dated: " + reason))
            continue
        problem = write_date(tool, copy, stamp)
        if problem:
            problems.append((shown, "no date inside the file: " + problem))
        else:
            dated += 1
    tool.close()

    print("%d photos and videos copied into %s" % (len(media), target))
    print("%d have the date written inside." % dated)
    if problems:
        print("%d need a look:" % len(problems))
        for shown, reason in problems:
            print("  %s: %s" % (shown, reason))


if __name__ == "__main__":
    main()
