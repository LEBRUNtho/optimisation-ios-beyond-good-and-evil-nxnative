# mesure.py <journal...> : lit le dernier bloc « pad geometry » d'un journal du banc (DM_PAD_GEOMETRY_LOG, voir capture.sh) et affiche
# la taille de la vue, l'unité u, la part de l'écran couverte par les rectangles des commandes, le losange, le stick, la barre d'objets et R3
import re, sys
def last_block(path):
    lines = open(path, errors='replace').read().splitlines()
    idx = [i for i, l in enumerate(lines) if 'pad geometry: view' in l]
    i = idx[-1]; view = re.search(r'view (\d+)x(\d+)', lines[i]); W, H = int(view[1]), int(view[2])
    u = re.search(r'u ([\d.]+)', lines[i])[1]
    rects = {}
    for l in lines[i+1:]:
        if 'pad geometry: view' in l: break
        m = re.search(r'pad geometry: (\S+)\s+(-?\d+),(-?\d+) (\d+)x(\d+)  to the safe', l)
        if m: rects[m[1]] = tuple(int(x) for x in m.groups()[1:])
    return W, H, u, rects
def cover(W, H, rects):
    g = bytearray(W * H)
    for x, y, w, h in rects.values():
        for yy in range(max(y, 0), min(y + h, H)):
            g[yy * W + max(x, 0): yy * W + min(x + w, W)] = b'\1' * (min(x + w, W) - max(x, 0))
    return sum(g) / (W * H)
for p in sys.argv[1:]:
    W, H, u, r = last_block(p)
    d = {k: r[k][2] for k in ('A', 'B', 'X', 'Y') if k in r}
    st = r.get('stick'); bar = [r[k] for k in ('◀', '↓') if k in r]
    print(f"{p.split('/')[-1]}: {W}x{H} u={u} couverture {cover(W,H,r)*100:.1f} %  losange {d}  stick x={st[0] if st else '-'} d={st[2] if st else '-'}  barre {bar[0][0] if bar else '-'},{bar[0][1] if bar else '-'}..{bar[-1][0]+bar[-1][2] if bar else '-'} h={bar[0][3] if bar else '-'}  R3 {r.get('R3')}")
