# How do I fix missing dates and captions on photos from Google Takeout, Instagram or Snapchat?

**New Year's Special: the first person to claim [Fix Google Photos Takeout Dates](https://tanglement.ai/google-photos-takeout-date-fixer/?utm_source=github&utm_medium=readme&utm_campaign=nye) gets it free (normal price $9.99). One free copy of each of our other downloads: [tanglement.ai/first-one-free](https://tanglement.ai/first-one-free/?utm_source=github&utm_medium=readme&utm_campaign=nye)**

**In your browser, nothing to install: [ExportFixer](https://tanglement.ai/export-fixer/?utm_source=github&utm_medium=readme&utm_campaign=places-1231), 500 files free.**

Four free Python scripts and one ExifTool command that work on the unzipped export, on your own computer.

| Your export | What is wrong | Use |
|---|---|---|
| Snapchat Memories | captions and stickers are in a separate `-overlay.png` | `snapchat_merge_captions.py` |
| Snapchat Memories | photos and videos carry the wrong date, and no place | `snapchat_dates.py` |
| Instagram data download (JSON format) | photos have no date | `instagram_restore_dates.py` |
| Google Takeout (Google Photos) | the date is in a `.json` file beside the photo | `takeout_dates.py`, or the one command in `google-takeout-exiftool.txt` |

![Three pictures: a photo without its caption, the caption alone on black, and the merged photo](docs/snapchat-before-after.jpg)

The picture shows made-up test files and a Snapchat caption put back.

## Install

- Snapchat captions: [Python](https://www.python.org/downloads/) and Pillow (`pip install pillow`).
- Snapchat dates: Python and [ExifTool](https://exiftool.org/); [ffmpeg](https://ffmpeg.org/download.html) for captions on videos.
- Instagram: [Python](https://www.python.org/downloads/) and [ExifTool](https://exiftool.org/).
- Google Takeout: [ExifTool](https://exiftool.org/); Python for `takeout_dates.py`.

## Use

Work on a copy of your export. Unzip all parts into one folder first.

**Snapchat:** save `snapchat_merge_captions.py` in the unzipped folder and run `python snapchat_merge_captions.py`. It keeps your originals and writes `...-merged.jpg` beside them.

**Snapchat dates:** when you request the export, switch on "Export JSON files" if you see it, so that `memories_history.json` is in the download. Save `snapchat_dates.py` in the same unzipped folder and run `python snapchat_dates.py`, after the captions script. It writes copies into a new folder, `finished`, with the date and place set, the merged photo where there is one, and captions drawn onto videos. Your files stay as they are. The files it could not caption, or had to give the time 12:00, are named at the end.

From January 2027 Snapchat archives Memories more than a year old beyond your oldest 5GB; they are not deleted and can still be downloaded. [The whole way, step by step, with pictures](https://tanglement.ai/export-fixer/snapchat-memories-storage-limit/?utm_source=github&utm_medium=readme&utm_campaign=release-1229).

**Instagram:** ask for the download in JSON format, save `instagram_restore_dates.py` in the unzipped folder and run `python instagram_restore_dates.py`.

**Google Takeout, the script:** unzip all parts, save `takeout_dates.py` in the folder that holds `Takeout` and run `python takeout_dates.py`. It copies every photo and video into a new folder, `finished`, and writes the date from the matching `.json` file into the copy. It also matches names that Google cut short, numbered copies such as `photo(1).jpg`, edited copies (`-edited`), videos, the video half of a live photo, and a `.json` that sits in another part of the download. Files it could not date are listed at the end with the reason. Your export stays as it is.

**Google Takeout, one command:** for plain JPG files you do not need the script. Open a terminal in the folder that holds `Takeout` and run, on one line:

```
exiftool -r -d %s -tagsFromFile "%d/%F.supplemental-metadata.json" "-DateTimeOriginal<PhotoTakenTimeTimestamp" "-FileModifyDate<PhotoTakenTimeTimestamp" -ext jpg -overwrite_original Takeout
```

It writes dates only. Google notes latitude 0, longitude 0 for photos without a place, so places are left alone. All steps with pictures, cut-off names, edited copies and videos: [copy every command here](https://tanglement.ai/export-fixer/google-takeout-exiftool-commands/?utm_source=github&utm_medium=readme&utm_campaign=takeout-1229).

Older exports name the sidecar `photo.jpg.json`: replace `%F.supplemental-metadata.json` with `%F.json`.

## Limits

- Snapchat captions script: photos only. It does not set the date of the merged copy; `snapchat_dates.py` does that.
- Snapchat dates script: only files named by Snapchat with a date and `-main` (`2023-07-21_...-main.jpg`, `.jpeg`, `.mp4` or `.mov`). It needs `memories_history.json`. Where that list does not say which entry belongs to a file, the file gets the day from its name and 12:00 as the time. Times are written in your computer's time zone.
- Instagram script: the date written is when you posted, not necessarily when the photo was taken. It matches files by name and rewrites them in place.
- Takeout script: dates only, no places. The date is the one Google Photos has, written in your computer's time zone; it replaces a camera's own date in the copy. Where two `.json` files with different dates fit one name, it does not guess. AVI, MKV and BMP files get the file date only. It needs free space for a second copy of your photos.
- Takeout command: JPG files whose JSON file has the full name; cut-off and numbered names are reported as not found. It rewrites the files in place, with times in your computer's time zone.

## License

MIT, see [LICENSE](LICENSE). Copyright 2026 Tanglement. Questions: support@tanglement.ai

AI-Assisted. Created by a professional software engineer with AI assistance.

---

[ExportFixer on tanglement.ai](https://tanglement.ai/export-fixer/?utm_source=github&utm_medium=readme&utm_campaign=traffic-1229) does these in your browser; its paid version ($9.99 once) removes the 500-file limit of the free one, so your whole export is fixed.
