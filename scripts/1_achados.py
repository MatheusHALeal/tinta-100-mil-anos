"""As marcas dos mapas: que lugares têm sinal de gente entre 115 e 85 mil anos atrás.

Lê quatro bases em dados/, fica com o que tem posição e idade no período, junta o que está
a menos de ~33 km e separa por quem a base diz que esteve ali.
Sai em resultados/: registros.csv (cada linha usada), achados.csv (um lugar por linha) e achados.json (para o desenho)."""
import csv, glob, json, math, os, re, zipfile
import xml.etree.ElementTree as ET
AQUI = os.path.dirname(os.path.abspath(__file__)); DADOS = os.path.join(AQUI, '..', 'dados'); SAIDA = os.path.join(AQUI, '..', 'resultados')

# Em anos do calendário (negativo = a.C.); "antes do presente" conta de 1950
INICIO, FIM = -113000, -83000      # 115 e 85 mil anos atrás
FAIXA_MAXIMA = 60000               # idade mais vaga que isso não diz se o lugar é do período
PERTO = .3                         # em graus: registros a menos disso contam como um lugar

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
def num(v):
    try: x = float(str(v).strip().replace(',', '.')); return x if math.isfinite(x) else None
    except ValueError: return None
def limpo(v): v = (v or '').strip(); return '' if v in ('-', 'NA', 'n/a', 'N/A', 'N/D') else v
def ano(antes_do_presente): return None if antes_do_presente is None else round(1950 - antes_do_presente)

def planilha(caminho):
    """Lê um .xlsx sem depender de biblioteca: devolve {aba: [{coluna: valor}, ...]}."""
    z = zipfile.ZipFile(caminho); textos = []
    if 'xl/sharedStrings.xml' in z.namelist():
        textos = [''.join(t.text or '' for t in s.iter(NS+'t')) for s in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    alvos = {r.get('Id'): r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}; abas = {}
    for s in ET.fromstring(z.read('xl/workbook.xml')).iter(NS+'sheet'):
        alvo = alvos[s.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')].lstrip('/'); linhas = []
        for r in ET.fromstring(z.read(alvo if alvo.startswith('xl/') else 'xl/'+alvo)).iter(NS+'row'):
            d = {}
            for c in r.iter(NS+'c'):
                v = c.find(NS+'v'); k = re.match('[A-Z]+', c.get('r'))[0]
                if c.get('t') == 'inlineStr': d[k] = ''.join(t.text or '' for t in c.iter(NS+'t'))
                elif v is not None: d[k] = textos[int(v.text)] if c.get('t') == 's' else v.text
            if d: linhas.append(d)
        abas[s.get('name')] = linhas
    return abas

def timmermann():
    """Timmermann e outros, 2022: sítios com fósseis ou ferramentas, já com a espécie atribuída."""
    corrige = {('Orgnac 3', 4.45): 'troca', ('Beauvais-la-Justice', 43.43257): (49.43257, None), ('Karain Cave', 46.97791): (37.07777, 30.570833)}  # erros de digitação da fonte
    for i, r in enumerate(planilha(glob.glob(os.path.join(DADOS, 'sitios-hominineos', '*.xlsx'))[0])['raw data'][1:], 2):
        nome, la, lo = limpo(r.get('E')), num(r.get('D')), num(r.get('C')); c = corrige.get((nome, la))
        if c == 'troca': la, lo = lo, la
        elif c: la, lo = c[0], c[1] or lo
        yield 'timmermann-2022', i, nome, limpo(r.get('B')), la, lo, ano(num(r.get('G'))), ano(num(r.get('I'))), limpo(r.get('A'))
def noroeste():
    """Noroeste da África: uma linha por datação. As de carbono-14 não chegam a 85 mil anos e ficam de fora."""
    abas = planilha(os.path.join(DADOS, 'africa-noroeste', 'dataset_msa_lsa_nafr.xlsx')); sitio = {r['A']: r for r in abas['S1 - INVENTORY'][1:]}
    for r in abas['S2 - CHRONOLOGY'][1:]:
        v, e = num(r.get('T')), max(num(r.get('U')) or 0, 0)
        if v is None or r.get('M') == 'C14': continue
        yield 'africa-noroeste', 'd'+r['B'], limpo(r.get('D')), limpo(r.get('Z')), num(sitio[r['A']].get('E')), num(sitio[r['A']].get('D')), ano(v+e), ano(max(v-e, 0)), limpo(r.get('AD'))
def arabia():
    with open(os.path.join(DADOS, 'arabia', 'Stone_Age_Locations_Arabia_Red_Sea_Region_v1.0.csv'), encoding='utf-8-sig', newline='') as h:
        for r in csv.DictReader(h):
            a, b = num(r['k max']), num(r['k min'])
            yield 'arabia', r['record_id'], limpo(r['Site']), limpo(r['AGE']), num(r['y']), num(r['x']), ano(a*1000 if a else None), ano(b*1000 if b else None), limpo(r['Reference'])
def sudao():
    """No Sudão as idades vêm em texto. Estas três, em mil anos, são as que caem no período."""
    idades = {'EDAR-135': (136, 103), 'EDAR-134': (99.2, 86.4), 'EDAR-155': (94.8, 81.8)}
    for i, r in enumerate(planilha(os.path.join(DADOS, 'sudao-sum', 'SUM-DATABASE.xlsx'))['SH2'][1:], 2):
        nome = limpo(r.get('A'))
        if nome in idades: yield 'sudao', i, nome, 'MSA', num(r.get('C')), num(r.get('D')), ano(idades[nome][0]*1000), ano(idades[nome][1]*1000), limpo(r.get('CR'))

def na_africa(la, lo): return -36 < la < 35.95 and -18 < lo < 52 and not (la > 29.5 and lo > 32.6) and not (la > 12.6 and lo > 43) and not (la > 22 and lo > 35.5)
def quem(nome, la, lo, grupos):
    """A cor da marca. É a parte mais frágil: na África e na Arábia quase tudo é ferramenta, sem osso que diga a espécie."""
    if la < 35.95 and lo < 32.6 or la < 31 and lo < 35 or la < 12.6 and lo < 52 or la < 18 and lo < 39: return 'nossa espécie', 'lugar na África'
    if 'Denisova' in nome: return 'outros ou em dúvida', 'neandertais e denisovanos na mesma caverna'
    if lo < 62 and la < 30.5: return 'nossa espécie', 'lugar na Arábia'
    if any(x in grupos for x in ('sapiens', 'erectus', 'heidel')): return 'outros ou em dúvida', 'espécie na fonte'
    return ('neandertais', 'espécie na fonte') if 'eand' in grupos else ('outros ou em dúvida', 'fonte não diz')

if __name__ == '__main__':
    COLUNAS = ['fonte', 'id_na_fonte', 'nome', 'grupo_na_fonte', 'lat', 'lon', 'ano_inicio', 'ano_fim', 'referencia']; usa = []
    for r in [r for f in (timmermann, sudao, arabia, noroeste) for r in f()]:
        d = dict(zip(COLUNAS, r))
        if None in (d['lat'], d['lon'], d['ano_inicio'], d['ano_fim']): continue
        if d['ano_inicio'] <= FIM and d['ano_fim'] >= INICIO and d['ano_inicio']-d['ano_fim'] >= -FAIXA_MAXIMA: usa.append(d)
    lugares = []
    for d in usa:
        for l in lugares:
            if math.hypot(l['lat']-d['lat'], (l['lon']-d['lon'])*math.cos(math.radians(d['lat']))) < PERTO: l['regs'].append(d); break
        else: lugares.append(dict(nome=d['nome'], lat=d['lat'], lon=d['lon'], regs=[d]))
    for l in lugares:
        g = ' '.join(sorted({d['grupo_na_fonte'] for d in l['regs']})); l['marca'], l['por_que'] = quem(l['nome'], l['lat'], l['lon'], g)
        l.update(nome=l['nome'] or next((d['nome'] for d in l['regs'] if d['nome']), ''), na_africa='sim' if na_africa(l['lat'], l['lon']) else 'não', grupos_na_fonte=g, registros=len(l['regs']), fontes=' '.join(sorted({d['fonte'] for d in l['regs']})))
    os.makedirs(SAIDA, exist_ok=True)
    def grava(nome, colunas, linhas):
        with open(os.path.join(SAIDA, nome), 'w', encoding='utf-8', newline='') as h: w = csv.DictWriter(h, colunas, extrasaction='ignore', lineterminator='\n'); w.writeheader(); w.writerows(linhas)
    grava('registros.csv', COLUNAS, usa); grava('achados.csv', ['nome', 'lat', 'lon', 'marca', 'por_que', 'na_africa', 'registros', 'fontes', 'grupos_na_fonte'], lugares)
    p = lambda m: [[round(l['lon'], 2), round(l['lat'], 2)] for l in lugares if l['marca'] == m]
    o = dict(S=p('nossa espécie'), N=p('neandertais'), O=p('outros ou em dúvida')); o['africa'] = sum(l['na_africa'] == 'sim' for l in lugares)
    o['suposta'] = [[round(l['lon'], 2), round(l['lat'], 2)] for l in lugares if l['marca'] == 'nossa espécie' and 'sapiens' not in l['grupos_na_fonte']]  # a fonte não diz a espécie: marca vazada no mapa
    json.dump(o, open(os.path.join(SAIDA, 'achados.json'), 'w')); print(f"{len(usa)} registros em {len(lugares)} lugares: {len(o['S'])} da nossa espécie ({o['africa']} na África), {len(o['N'])} de neandertais, {len(o['O'])} de outros ou em dúvida")
