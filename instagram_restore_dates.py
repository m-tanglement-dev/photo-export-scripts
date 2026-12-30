import json, pathlib, subprocess, time

for listing in pathlib.Path('.').rglob('*.json'):
    data = json.loads(listing.read_text())
    stack = [data]
    while stack:
        node = stack.pop()
        if isinstance(node, list):
            stack += node
        elif isinstance(node, dict):
            stack += node.values()
            if 'uri' in node and 'creation_timestamp' in node:
                for file in pathlib.Path('.').rglob(pathlib.Path(node['uri']).name):
                    when = time.strftime('%Y:%m:%d %H:%M:%S',
                                         time.localtime(node['creation_timestamp']))
                    subprocess.run(['exiftool', '-overwrite_original',
                        f'-DateTimeOriginal={when}', f'-FileModifyDate={when}', str(file)])
