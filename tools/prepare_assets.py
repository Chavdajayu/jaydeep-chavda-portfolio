# -*- coding: utf-8 -*-
"""Replace reference images with Jaydeep's own assets, keeping the exact
file names, sizes and formats the cloned pages expect."""
import os, glob, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *p: os.path.join(ROOT, *p)

WORK = {
    'medi-payment-reminder': R('assets', 'img', 'work', 'medi-payment-reminder.jpg'),
    'ssems': R('assets', 'img', 'work', 'ssems.jpg'),
    'visitsafe': R('assets', 'img', 'work', 'visitsafe.jpg'),
    'actionverse': R('assets', 'img', 'work', 'actionverse.jpg'),
    'portfolio-v1': R('assets', 'img', 'work', 'portfolio-v1.jpg'),
}
SLUG_ORDER = ['medi-payment-reminder', 'ssems', 'visitsafe', 'actionverse', 'portfolio-v1']
PORTRAIT = R('assets', 'img', 'Profile_LinkedIN.jpeg')


def fit(img, w, h, focus=(0.5, 0.5), zoom=1.0):
    """Cover-crop img to w x h around focus point (0..1)."""
    iw, ih = img.size
    scale = max(w / iw, h / ih) * zoom
    nw, nh = max(w, int(iw * scale)), max(h, int(ih * scale))
    im = img.resize((nw, nh), Image.LANCZOS)
    cx, cy = focus[0] * nw, focus[1] * nh
    x = min(max(0, int(cx - w / 2)), nw - w)
    y = min(max(0, int(cy - h / 2)), nh - h)
    return im.crop((x, y, x + w, y + h))


def save(img, path, quality=80):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    ext = os.path.splitext(path)[1].lower()
    if ext == '.webp':
        img.save(path, 'WEBP', quality=quality, method=6)
    elif ext == '.avif':
        img.save(path, 'AVIF', quality=quality)
    elif ext == '.png':
        img.save(path, 'PNG')
    else:
        img.save(path, quality=quality)


def load(path):
    return Image.open(path).convert('RGB')


def work_variant(slug, n):
    """Return a 640x480-ish landscape crop of a project screenshot."""
    img = load(WORK[slug])
    if n == 0:
        return img
    if n == 1:
        return fit(img, 1400, 1050, (0.22, 0.35), 1.35)
    return fit(img, 1400, 1050, (0.78, 0.45), 1.35)


# ---------- 1. Hero cards ----------
def hero():
    d = R('hero', 'cards')
    bases = sorted({os.path.basename(f).rsplit('.', 1)[0].replace('-261', '') for f in glob.glob(os.path.join(d, '*'))})
    for i, base in enumerate(bases):
        slug = SLUG_ORDER[i % len(SLUG_ORDER)]
        img = load(WORK[slug])
        big = fit(img, 522, 736, (0.5, 0.5))
        small = big.resize((261, 368), Image.LANCZOS)
        for suffix, im in (('', big), ('-261', small)):
            for ext in ('webp', 'avif'):
                save(im, os.path.join(d, f'{base}{suffix}.{ext}'))


# ---------- 2. Work thumbnails ----------
def work_dirs():
    base = R('work')
    rename = {
        'weblix': 'medi-payment-reminder',
        'lumio-ai': 'ssems',
        'bloodlink': 'visitsafe',
        'foliofa': 'actionverse',
        'imsouane-wood-house': 'portfolio-v1',
        'darlux': 'more-1',
    }
    for old, new in rename.items():
        src, dst = os.path.join(base, old), os.path.join(base, new)
        if os.path.isdir(src) and src != dst:
            if os.path.isdir(dst):
                shutil.rmtree(dst)
            os.rename(src, dst)
    # regenerate every work image from the matching project screenshot
    for dirpath in [os.path.join(base, s) for s in rename.values()]:
        if not os.path.isdir(dirpath):
            continue
        slug = os.path.basename(dirpath)
        for f in sorted(glob.glob(os.path.join(dirpath, '*'))):
            name = os.path.basename(f)
            # work-<slug>-<n>-v<k>[-1x].(webp|avif)
            parts = name.split('-')
            try:
                n = int(parts[-2 if '-1x.' in name else -1].split('-')[0].replace('1x', ''))
            except Exception:
                n = 0
            try:
                n = int(parts[len(parts) - (3 if '-1x.' in name else 2)])
            except Exception:
                pass
            is1x = '-1x.' in name
            w, h = (320, 400) if is1x else (640, 800)
            shot = WORK.get(slug, WORK[SLUG_ORDER[0]])
            img = load(shot)
            focus = [(0.5, 0.45), (0.25, 0.35), (0.75, 0.4)][(n - 1) % 3]
            im = fit(img, w, h, focus, 1.0 if n == 1 else 1.25)
            save(im, f)
            # rename file slug if old prefix remains
            newname = name
            for o, nw in rename.items():
                if o != nw and o in newname:
                    newname = newname.replace(o, nw)
            if newname != name:
                os.replace(f, os.path.join(dirpath, newname))


# ---------- 3. Portrait ----------
def founder():
    img = load(PORTRAIT)
    im = fit(img, 533, 800, (0.5, 0.35), 1.0)
    save(im, R('founder', 'mohamed.webp'))


# ---------- 4. Testimonial avatars (now working-style items) ----------
def testimonials():
    d = R('testimonials')
    files = sorted(glob.glob(os.path.join(d, '*')))
    bases = ['testimonial-weblix-v2', 'testimonial-aziz-v1', 'testimonial-yassine-v1']
    for i, base in enumerate(bases):
        slug = SLUG_ORDER[i % len(SLUG_ORDER)]
        img = load(WORK[slug])
        for suffix, w in (('', 160), ('-1x', 80)):
            for ext in ('webp', 'avif'):
                p = os.path.join(d, f'{base}{suffix}.{ext}')
                if os.path.exists(p):
                    save(fit(img, w, w, (0.5, 0.4), 1.1), p)


# ---------- 5. "Clients" logos -> technologies I work with ----------
def clients():
    d = R('clients')
    techs = ['React', 'JavaScript', 'Python', 'Flask', 'Node.js', 'Firebase', 'MySQL', 'Tailwind CSS', 'WordPress']
    font_path = 'C:/Windows/Fonts/segoeuib.ttf'
    for i, name in enumerate(techs, 1):
        for suffix, w, h in (('', 360, 112), ('-1x', 180, 56)):
            size = int(h * 0.46)
            font = ImageFont.truetype(font_path, size)
            while True:
                tmp = Image.new('RGBA', (w, h), (0, 0, 0, 0))
                dr = ImageDraw.Draw(tmp)
                box = dr.textbbox((0, 0), name, font=font)
                tw, th = box[2] - box[0], box[3] - box[1]
                if tw <= w - 24:
                    break
                size -= 1
                font = ImageFont.truetype(font_path, size)
            dr.text(((w - tw) / 2 - box[0], (h - th) / 2 - box[1]), name, font=font, fill=(28, 28, 28, 235))
            for ext in ('webp', 'avif'):
                save(tmp, os.path.join(d, f'client-{i}-v1{suffix}.{ext}'))
    # small tag chips
    for i in [1, 2, 4, 8]:
        name = techs[i - 1]
        im = Image.new('RGBA', (52, 52), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle((0, 0, 51, 51), radius=14, fill=(28, 28, 28, 255))
        initials = ''.join([w[0] for w in name.replace('.', ' ').split()][:2]).upper()
        font = ImageFont.truetype(font_path, 20)
        box = dr.textbbox((0, 0), initials, font=font)
        dr.text(((52 - (box[2] - box[0])) / 2 - box[0], (52 - (box[3] - box[1])) / 2 - box[1]), initials, font=font, fill=(231, 255, 37, 255))
        save(im, os.path.join(d, 'tag', f'client-{i}-tag-v1.webp'))


# ---------- 6. CTA strips ----------
def cta():
    d = R('cta')
    for f in sorted(glob.glob(os.path.join(d, 'strip-*'))):
        name = os.path.basename(f)
        parts = name.split('-')
        idx = int(parts[1]) - 1
        slug = SLUG_ORDER[idx % len(SLUG_ORDER)]
        img = load(WORK[slug])
        small = '-640' in name
        w, h = (640, 480) if small else (960, 720)
        focus = [(0.5, 0.5), (0.3, 0.4), (0.7, 0.5)][idx % 3]
        save(fit(img, w, h, focus, 1.05), f)


# ---------- 7. Service images ----------
def services():
    d = R('services')
    mapping = {
        'idea': 'medi-payment-reminder',
        'ux': 'visitsafe',
        'ui': 'ssems',
        'dev': 'actionverse',
        'seo': 'ssems',
        'security': 'visitsafe',
        'launch': 'medi-payment-reminder',
        'marketing': 'portfolio-v1',
    }
    for key, slug in mapping.items():
        img = load(WORK[slug])
        for f in sorted(glob.glob(os.path.join(d, f'service-{key}-*'))):
            name = os.path.basename(f)
            thumb = 'thumb' in name
            onex = '-1x.' in name
            if thumb:
                w, h = (88, 110) if onex else (176, 220)
            else:
                w, h = (180, 150) if onex else (360, 300)
            save(fit(img, w, h, (0.5, 0.45), 1.15), f)


# ---------- 8. Brand marks ----------
def marks():
    def svg_mark(color, dot):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 468 466">'
                f'<text x="222" y="322" text-anchor="middle" font-family="Arial Black, Arial, Helvetica, sans-serif" '
                f'font-weight="900" font-size="286" letter-spacing="-14" fill="{color}">JC</text>'
                f'<circle cx="382" cy="366" r="30" fill="{dot}"/></svg>')
    save_svg = lambda p, s: open(p, 'w', encoding='utf-8').write(s)
    save_svg(R('brand', 'atlas-mark-white.svg'), svg_mark('#F9F9F9', '#E7FF25'))
    save_svg(R('brand', 'atlas-mark-black.svg'), svg_mark('#1C1C1C', '#E7FF25'))
    save_svg(R('brand', 'atlas-mark-lime.svg'), svg_mark('#E7FF25', '#F9F9F9'))
    # app icon
    icon = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            '<rect width="64" height="64" rx="16" fill="#1C1C1C"/>'
            '<text x="31" y="43" text-anchor="middle" font-family="Arial Black, Arial, sans-serif" font-weight="900" '
            'font-size="30" letter-spacing="-1.5" fill="#E7FF25">JC</text>'
            '<circle cx="50" cy="47" r="4" fill="#F9F9F9"/></svg>')
    save_svg(R('icon.svg'), icon)

    # 3D-style logo source used in the contact / brand card
    for size in (512, 1024):
        im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        pad = int(size * 0.06)
        dr.rounded_rectangle((pad, pad, size - pad, size - pad), radius=int(size * 0.24), fill=(20, 46, 34, 255))
        dr.rounded_rectangle((pad + int(size * 0.03), pad + int(size * 0.03), size - pad - int(size * 0.03), size - pad - int(size * 0.03)), radius=int(size * 0.21), fill=(16, 28, 22, 255))
        font = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', int(size * 0.42))
        box = dr.textbbox((0, 0), 'JC', font=font)
        tw, th = box[2] - box[0], box[3] - box[1]
        dr.text(((size - tw) / 2 - box[0] - int(size * 0.02), (size - th) / 2 - box[1]), 'JC', font=font, fill=(231, 255, 37, 255))
        r = int(size * 0.065)
        cx, cy = int(size * 0.73), int(size * 0.69)
        dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(249, 249, 249, 255))
        for ext in ('png', 'webp'):
            save(im, R('brand', f'atlas-logo-3d-{size}.{ext}'))


if __name__ == '__main__':
    hero()
    work_dirs()
    founder()
    testimonials()
    clients()
    cta()
    services()
    marks()
    print('assets updated')
