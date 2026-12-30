"""Onde estava o mar: o nível há 100 e há 20 mil anos, a distância da caverna até a água e os contornos do litoral.

Usa a curva de Spratt e Lisiecki (2016) e o relevo ETOPO 2022, que inclui o fundo do mar.
Sai em resultados/: nivel_do_mar.csv, distancia_do_mar.csv, litoral.json (perto) e recuo.json (longe)."""
import csv, json, os, struct
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__)); DADOS = os.path.join(AQUI, '..', 'dados'); SAIDA = os.path.join(AQUI, '..', 'resultados')
LAT, LON = -34.414, 21.222                       # caverna Blombos
KM_LON, KM_LAT = 111.32*np.cos(np.radians(LAT)), 110.9   # quilômetros por grau, nessa latitude

def curva():
    """A curva do nível do mar: idade em mil anos, metros em relação a hoje e a faixa de 95%."""
    L = [l.rstrip('\n').split('\t') for l in open(os.path.join(DADOS, 'nivel-do-mar', 'spratt2016-noaa.txt')) if l.strip() and l[0] != '#']
    c = [L[0].index(n) for n in ('age_calkaBP', 'SeaLev_shortPC1', 'SeaLev_shortPC1_err_lo', 'SeaLev_shortPC1_err_up')]
    return [[float(r[i]) for i in c] for r in L[1:] if float(r[0]) <= 120]

def relevo():
    """Leitor mínimo de NetCDF clássico: devolve latitude, longitude e altura."""
    b = open(os.path.join(DADOS, 'relevo-etopo2022', 'etopo2022_sul_africa_15s.nc'), 'rb').read(); assert b[:3] == b'CDF'; longo = b[3] == 2; p = [8]
    def inteiro(): p[0] += 4; return struct.unpack('>i', b[p[0]-4:p[0]])[0]
    def nome(): n = inteiro(); s = b[p[0]:p[0]+n].decode(); p[0] += (n+3)//4*4; return s
    tamanho = {1: 1, 2: 1, 3: 2, 4: 4, 5: 4, 6: 8}
    def pula_atributos():
        inteiro()
        for _ in range(inteiro()): nome(); t = inteiro(); n = inteiro()*tamanho[t]; p[0] += (n+3)//4*4
    inteiro(); dim = [(nome(), inteiro()) for _ in range(inteiro())]; pula_atributos(); inteiro(); o = {}
    for _ in range(inteiro()):
        n = nome(); d = [dim[inteiro()][1] for _ in range(inteiro())]; pula_atributos(); t = inteiro(); inteiro()
        if longo: ini = struct.unpack('>q', b[p[0]:p[0]+8])[0]; p[0] += 8
        else: ini = inteiro()
        o[n] = np.frombuffer(b, {3: '>i2', 4: '>i4', 5: '>f4', 6: '>f8'}[t], int(np.prod(d)), ini).reshape(d).astype(float)
    return o['latitude'], o['longitude'], o['z']

def oceano(z, nivel):
    """Só a água ligada ao mar aberto, sem lagoas nem baixadas em terra."""
    im = Image.fromarray(((z <= nivel)*255).astype('uint8')).copy(); ImageDraw.floodfill(im, (0, 0) if LA[0] < LA[-1] else (0, z.shape[0]-1), 100); return np.asarray(im) == 100

def contornos(arquivo, oeste, leste, sul, norte, niveis):
    """Linhas da costa num quadro em volta da caverna (km), em unidades do desenho (800 x 800)."""
    x, y = (LO-LON)*KM_LON, (LA-LAT)*KM_LAT; i = (x > oeste-1) & (x < leste+1); j = (y > sul-1) & (y < norte+1); e = 760/(leste-oeste); S = {}
    X, Y, Q = x[i], y[j], Z[np.ix_(j, i)].copy(); Q[0, :] = Q[-1, :] = Q[:, 0] = Q[:, -1] = -999
    for n in niveis:
        c = plt.contour(X, Y, Q, levels=[n]); S[str(n)] = ''.join('M'+'L'.join(f'{20+(a-oeste)*e:.1f} {20+(norte-b)*e:.1f}' for a, b in s)+'Z' for s in c.allsegs[0] if len(s) > 6); plt.clf()
    S['caverna'] = [round(20-oeste*e, 1), round(20+norte*e, 1)]; S['km'] = round(e, 2); json.dump(S, open(os.path.join(SAIDA, arquivo), 'w'))

if __name__ == '__main__':
    os.makedirs(SAIDA, exist_ok=True); C = curva(); em = {r[0]: r for r in C}
    with open(os.path.join(SAIDA, 'nivel_do_mar.csv'), 'w', newline='') as h: w = csv.writer(h, lineterminator='\n'); w.writerow(['mil_anos_atras', 'metros', 'minimo_95', 'maximo_95']); w.writerows(C)
    folga = [r for r in C if 97 <= r[0] <= 105]; alto, baixo = max(r[3] for r in folga), min(r[2] for r in folga)   # a tinta tem 101 mil anos, com 4 mil de folga para cada lado
    print(f'há 101 mil anos: {em[101][1]:.0f} m (de {em[101][3]:.0f} a {em[101][2]:.0f}); contando a folga da data, de {alto:.0f} a {baixo:.0f}; há 20 mil anos: {em[20][1]:.0f} m')
    LA, LO, Z = relevo(); X, Y = np.meshgrid((LO-LON)*KM_LON, (LA-LAT)*KM_LAT); D = np.hypot(X, Y); T = []
    for n in sorted({0, round(alto), round(em[101][1]), round(em[101][2]), round(baixo), round(em[20][1])}, reverse=True):
        T.append([n, round(float(np.where(oceano(Z, n), D, 1e9).min()), 1)]); print(f'mar a {n:4} m: água a {T[-1][1]} km da caverna')
    with open(os.path.join(SAIDA, 'distancia_do_mar.csv'), 'w', newline='') as h: w = csv.writer(h, lineterminator='\n'); w.writerow(['nivel_do_mar_m', 'km_ate_a_agua']); w.writerows(T)
    contornos('litoral.json', -12, 12, -15.5, 8.5, (0, -18, -38)); contornos('recuo.json', -70, 110, -158, 22, (0, -18, -118))
