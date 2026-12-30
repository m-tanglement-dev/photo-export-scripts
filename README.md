# How do I fix missing dates and captions on photos from Google Takeout, Instagram or Snapchat?

Two free Python scripts and one ExifTool command that work on the unzipped export, on your own computer.

| Your export | What is wrong | Use |
|---|---|---|
| Snapchat Memories | captions and stickers are in a separate `-overlay.png` | `snapchat_merge_captions.py` |
| Instagram data download (JSON format) | photos have no date | `instagram_restore_dates.py` |
| Google Takeout (Google Photos) | the date is in a `.json` file beside the photo | `google-takeout-exiftool.txt` |

![Three pictures: a photo without its caption, the caption alone on black, and the merged photo](docs/snapchat-before-after.jpg)

The picture shows made-up test files and a Snapchat caption put back.

## Install

- Snapchat: [Python](https://www.python.org/downloads/) and Pillow (`pip install pillow`).
- Instagram: [Python](https://www.python.org/downloads/) and [ExifTool](https://exiftool.org/).
- Google Takeout: [ExifTool](https://exiftool.org/).

## Use

Work on a copy of your export. Unzip all parts into one folder first.

**Snapchat:** save `snapchat_merge_captions.py` in the unzipped folder and run `python snapchat_merge_captions.py`. It keeps your originals and writes `...-merged.jpg` beside them.

**Instagram:** ask for the download in JSON format, save `instagram_restore_dates.py` in the unzipped folder and run `python instagram_restore_dates.py`.

**Google Takeout:** open a terminal in the folder that holds `Takeout` and run, on one line:

```
exiftool -r -d %s -tagsFromFile "%d/%F.supplemental-metadata.json" "-DateTimeOriginal<PhotoTakenTimeTimestamp" "-FileModifyDate<PhotoTakenTimeTimestamp" "-GPSLatitude*<GeoDataLatitude" "-GPSLongitude*<GeoDataLongitude" -ext jpg -overwrite_original Takeout
```

Older exports name the sidecar `photo.jpg.json`: replace `%F.supplemental-metadata.json` with `%F.json`.

## Limits

- Snapchat script: photos only, not videos. It does not set the date of the merged copy.
- Instagram script: the date written is when you posted, not necessarily when the photo was taken. It matches files by name and rewrites them in place.
- Takeout command: JPG files whose JSON file has the full name; cut-off and numbered names are reported as not found. It rewrites the files in place, with times in your computer's time zone.

## License

MIT, see [LICENSE](LICENSE). Copyright 2026 Tanglement. Questions: support@tanglement.ai

AI-Assisted. Created by a professional software engineer with AI assistance.

---

[ExportFixer on tanglement.ai](https://tanglement.ai/export-fixer/?utm_source=github&utm_medium=readme&utm_campaign=traffic-1229) does these in your browser; its paid version ($9.99 once) removes the 500-file limit of the free one, so your whole export is fixed.
