from pathlib import Path
from PIL import Image

for main in Path('.').rglob('*-main.jpg'):
    over = main.with_name(main.name.replace('-main.jpg', '-overlay.png'))
    if over.exists():
        photo = Image.open(main).convert('RGBA')
        layer = Image.open(over).convert('RGBA').resize(photo.size)
        Image.alpha_composite(photo, layer).convert('RGB').save(
            main.with_name(main.name.replace('-main', '-merged')), quality=95)
        print('merged', main.name)
