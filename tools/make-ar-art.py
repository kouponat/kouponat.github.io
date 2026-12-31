from PIL import Image, ImageFilter
import numpy as np, sys, os

IMG = "/workspace/kp2/img"

def bbox_of_group(im, thr=10):
    a = np.asarray(im.convert("RGB")).astype(int)
    bg = a[3, 3, :]
    diff = np.abs(a - bg).max(axis=2)
    mask = diff > thr
    # require at least 3 px in a row/col so jpeg specks don't stretch the box
    cols = np.where(mask.sum(axis=0) >= 3)[0]
    rows = np.where(mask.sum(axis=1) >= 3)[0]
    if not len(cols) or not len(rows):
        return None
    return cols[0], rows[0], cols[-1] + 1, rows[-1] + 1, tuple(int(v) for v in bg)

def clean_edges(im, bg, min_area=400):
    """Erase small stray leftovers (specks and thin slivers from an earlier erase
    step) by keeping only foreground connected components of at least min_area
    pixels, then repainting the rest with the background colour."""
    from collections import deque
    a = np.asarray(im.convert("RGB")).astype(int)
    diff = np.abs(a - np.array(bg)).max(axis=2)
    mask = diff > 10
    h, w = mask.shape
    seen = np.zeros_like(mask)
    drop = np.zeros_like(mask)
    for sy in range(h):
        row = mask[sy]
        for sx in np.nonzero(row & ~seen[sy])[0]:
            if seen[sy, sx]:
                continue
            comp = []
            q = deque([(sy, sx)])
            seen[sy, sx] = True
            while q:
                y, x = q.popleft()
                comp.append((y, x))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        q.append((ny, nx))
            if len(comp) < min_area:
                for y, x in comp:
                    drop[y, x] = True
    out = a.copy()
    out[drop] = np.array(bg)
    return Image.fromarray(out.astype(np.uint8))


def rebuild(name, out, band, anchor_right=None, top=None, clean=False):
    """band = (xmin, xmax, ymin, ymax) allowed box for the product group."""
    im = Image.open(os.path.join(IMG, name)).convert("RGB")
    box = bbox_of_group(im)
    x0, y0, x1, y1, bg = box
    if clean:
        im = clean_edges(im, bg)
    grp = im.crop((x0, y0, x1, y1))
    bw, bh = grp.size
    xmin, xmax, ymin, ymax = band
    s = min(1.0, (xmax - xmin) / bw, (ymax - ymin) / bh)
    if s < 1.0:
        grp = grp.resize((max(1, int(bw * s)), max(1, int(bh * s))), Image.LANCZOS)
    gw, gh = grp.size
    if anchor_right is not None:
        nx = anchor_right - gw
    else:
        nx = (x0 + x1) / 2 - gw / 2
    ny = y0 if top is None else top
    canvas = Image.new("RGB", im.size, bg)
    canvas.paste(grp, (int(nx), int(ny)))
    canvas.save(os.path.join(IMG, out), quality=92, optimize=True)
    print("%-34s group %dx%d at (%d,%d) -> scale %.3f, pasted at (%d,%d) size %dx%d bg %s"
          % (name, bw, bh, x0, y0, s, nx, ny, gw, gh, bg))

# desktop: the Arabic copy sits on the right. 1440x640 canvas.
# per-store right edge measured from the live page (text/logo leftmost paint at
# 1504 and 1591 wide, minus 45px clearance), converted to image pixels.
TARGET = {"namshi": 1019, "mumzworld": 1035, "miniso": 1067,
          "reebok": 1075, "clarks": 1067, "dkny": 1109}
for store, tgt in TARGET.items():
    rebuild("slide-%s-hero-v4.jpg" % store, "slide-%s-hero-v4-ar.jpg" % store,
            band=(41, tgt, 20, 620), anchor_right=tgt, clean=(store == "mumzworld"))

# mobile: 780x1040, logo chip starts at y=546 -> group must end by y=516
for store in ["namshi", "clarks", "dkny"]:
    rebuild("slide-%s-hero-v5-m.jpg" % store, "slide-%s-hero-v5-m-ar.jpg" % store,
            band=(45, 735, 45, 516), top=50)
