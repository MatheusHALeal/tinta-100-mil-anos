"""Contorno dos continentes sem fronteiras, no tamanho do desenho. Sai em resultados/terra.path (traçado de SVG).

dados/continentes/continentes.json são os contornos dos países de 2024 da base Cliopatria, já simplificados: cada linha
é um polígono, com longitude e latitude alternadas. Aqui os países são pintados juntos e a borda da mancha é seguida."""
import json, math, os
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__)); K = 20; AREA_MINIMA, TOLERANCIA = 1.2, .1   # K em pontos por grau; o resto em graus
def simplifica(p, t):
    """Douglas-Peucker: tira os pontos que quase não mudam a linha."""
    fila, fica = [(0, len(p)-1)], {0, len(p)-1}
    while fila:
        a, b = fila.pop()
        if b-a < 2: continue
        x0, y0 = p[a]; dx, dy = p[b][0]-x0, p[b][1]-y0; L = math.hypot(dx, dy)
        d, i = max(((abs(dy*(p[q][0]-x0)-dx*(p[q][1]-y0))/L if L else math.hypot(p[q][0]-x0, p[q][1]-y0)), q) for q in range(a+1, b))
        if d > t: fica.add(i); fila += [(a, i), (i, b)]
    return [p[i] for i in sorted(fica)]
im = Image.new('L', (360*K, 150*K), 0); d = ImageDraw.Draw(im)
for r in json.load(open(os.path.join(AQUI, '..', 'dados', 'continentes', 'continentes.json'))):
    p = [((r[i]+180)*K, (78-r[i+1])*K) for i in range(0, len(r), 2)]
    if len(p) > 2: d.polygon(p, fill=255, outline=255)
im = im.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)).resize((360*K//4, 150*K//4), Image.LANCZOS)   # fecha as frestas entre países
o = []
for s in plt.contour(np.asarray(im, float), levels=[127]).allsegs[0]:
    q = [((x+.5)/5-180, 78-(y+.5)/5) for x, y in s]
    if abs(sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q))))/2 < AREA_MINIMA: continue
    o.append('M'+'L'.join(f'{(x+20)*4.4+15:.1f} {400-(y-15)*4.4:.1f}' for x, y in simplifica(q, TOLERANCIA))+'Z')
os.makedirs(os.path.join(AQUI, '..', 'resultados'), exist_ok=True); open(os.path.join(AQUI, '..', 'resultados', 'terra.path'), 'w').write(''.join(o)); print(len(o), 'pedaços de terra')
