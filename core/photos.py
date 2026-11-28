"""Normalize a single optional report photo; never persist the source file."""
from io import BytesIO
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_UPLOAD = 5 * 1024 * 1024
MAX_PIXELS = 16_000_000
MAX_OUTPUT = 2 * 1024 * 1024


def normalize_photo(upload):
    if upload.size > MAX_UPLOAD:
        raise ValueError('Ukuran foto maksimal 5 MB.')
    try:
        upload.seek(0)
        raw = upload.read(MAX_UPLOAD + 1)
        if len(raw) > MAX_UPLOAD:
            raise ValueError('Ukuran foto maksimal 5 MB.')
        with Image.open(BytesIO(raw), formats=['JPEG', 'PNG', 'WEBP']) as source:
            if source.width * source.height > MAX_PIXELS:
                raise ValueError('Resolusi foto maksimal 16 megapiksel.')
            if getattr(source, 'n_frames', 1) != 1:
                raise ValueError('Pilih foto diam, bukan gambar animasi.')
            source.load()
            image = ImageOps.exif_transpose(source).convert('RGBA')
            image.thumbnail((1600, 1600))
            clean = Image.new('RGB', image.size, 'white')
            clean.paste(image, mask=image.getchannel('A'))
            output = BytesIO()
            clean.save(output, format='JPEG', quality=82, optimize=True)
            if output.tell() > MAX_OUTPUT:
                raise ValueError('Foto terlalu besar setelah diproses. Pilih foto lain.')
            return output.getvalue()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError, OverflowError) as exc:
        raise ValueError('Foto tidak dapat dibaca. Gunakan JPG, PNG, atau WebP yang valid.') from exc
