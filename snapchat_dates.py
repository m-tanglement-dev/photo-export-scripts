"""Put the real date and place on unzipped Snapchat Memories. Free, MIT licence, tanglement.ai.

Run it in the folder that holds "memories" and "json". It needs ExifTool (exiftool.org); ffmpeg (ffmpeg.org)
draws captions onto videos. It writes into a new folder "finished" and leaves your files as they are.
"""
import json, re, shutil, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

NAME = re.compile(r'^(\d{4}-\d\d-\d\d)_(.+)-main\.(jpg|jpeg|mp4|mov)$', re.I)
tool = lambda name: shutil.which(name) or shutil.which('./' + name)
if not tool('exiftool'):
    sys.exit('ExifTool was not found. Get it from exiftool.org.')
lists = list(Path('.').rglob('memories_history.json'))
if not lists:
    sys.exit('memories_history.json was not found. Unzip every zip into this folder first.')
entries = json.loads(lists[0].read_text(encoding='utf-8'))['Saved Media']
done = Path('finished')
done.mkdir(exist_ok=True)
count, no_time = 0, []
no_caption = []
for main in sorted(Path('.').rglob('*')):
    found = NAME.match(main.name)
    if not found or done in main.parents:
        continue
    day, ident, ext = found.groups()
    video = ext.lower() in ('mp4', 'mov')
    out = done / f'{day}_{ident}.{ext.lower()}'
    merged = main.with_name(main.name.replace('-main', '-merged'))
    layer = main.with_name(f'{day}_{ident}-overlay.png')
    if video and layer.exists() and tool('ffmpeg'):
        kind = ['-c:v', 'webp'] if layer.read_bytes()[8:12] == b'WEBP' else []
        ways = ('[1:v][0:v]scale=rw:rh[top];[0:v][top]overlay',            # ffmpeg 7.1 and newer
                '[1:v][0:v]scale2ref[top][base];[base][top]overlay')       # older ones
        if not any(subprocess.run([tool('ffmpeg'), '-v', 'quiet', '-y', '-i', str(main), *kind, '-i', str(layer), '-filter_complex', way,
                                   '-crf', '18', '-c:a', 'copy', str(out)]).returncode == 0 for way in ways):
            shutil.copyfile(main, out)
            no_caption.append(out.name)
    else:
        shutil.copyfile(merged if merged.exists() else main, out)
        if layer.exists() and (video or not merged.exists()):
            no_caption.append(out.name)
    # its own line in the list: by the ID, else the only photo (or video) of that day
    same_day = [e for e in entries if e['Date'].startswith(day) and (e['Media Type'] == 'Video') == video]
    by_id = [e for e in same_day if ident.lower() in e.get('Download Link', '').lower()]
    hit = by_id or (same_day if len(same_day) == 1 else [])
    if hit:
        utc = datetime.strptime(hit[0]['Date'], '%Y-%m-%d %H:%M:%S UTC').replace(tzinfo=timezone.utc)
    else:
        utc = datetime.fromisoformat(day + 'T12:00:00').astimezone()
        no_time.append(out.name)
    local = utc.astimezone()
    stamp = local.strftime('%Y:%m:%d %H:%M:%S')
    zone = local.strftime('%z')
    zone = zone[:3] + ':' + zone[3:]
    if video:
        world = utc.astimezone(timezone.utc).strftime('%Y:%m:%d %H:%M:%S')
        tags = [f'-QuickTime:{t}={world}' for t in ('CreateDate', 'ModifyDate', 'TrackCreateDate', 'MediaCreateDate')]
    else:
        tags = [f'-DateTimeOriginal={stamp}', f'-CreateDate={stamp}', f'-OffsetTimeOriginal={zone}']
    place = re.findall(r'-?\d+\.\d+', hit[0].get('Location', '')) if hit else []
    if len(place) == 2 and any(float(x) for x in place):
        lat, lon = place
        tags += [f'-Keys:GPSCoordinates={lat}, {lon}'] if video else [f'-GPSLatitude*={lat}', f'-GPSLongitude*={lon}']
    subprocess.run([tool('exiftool'), '-q', '-m', '-overwrite_original', *tags, f'-FileModifyDate={stamp}{zone}', str(out)], check=True)
    count += 1
print(f'{count} files are in the folder "finished".')
if no_caption:
    print(f'{len(no_caption)} have no caption yet. Photos: run snapchat_merge_captions.py first. Videos: put ffmpeg into this folder. Then run this again:')
    print('\n'.join(no_caption))
if no_time:
    print(f'{len(no_time)} got the right day with 12:00 as the time, because the list does not say which line is theirs:')
    print('\n'.join(no_time))
