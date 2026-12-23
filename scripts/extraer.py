#!/usr/bin/env python3
"""Convierte los PDF oficiales (ya pasados por `pdftotext -layout`, carpeta fuentes/) en public/datos/.
Se detiene si alguna suma no coincide al centavo con los totales impresos en los documentos."""
import csv, html, json, re, sys
from decimal import Decimal as D
from pathlib import Path
R = Path(__file__).resolve().parent.parent; F = R/'fuentes'
num = lambda s: D(s.replace(',', ''))
AMT = r'([\d,]+\.\d\d)'
def leer(n): return (F/n).read_text(encoding='utf-8').replace('\f', '\n').splitlines()
def exige(c, m):
    if not c: sys.exit('ERROR: ' + m)

MINUS = set('de del la las los el y a al en para por con e o como'.split())
SIGLAS = set('FORTAMUN FISM ZOFEMAT IV III BC LED IVA'.split())
FIX = {'Proteccion':'Protección','Basica':'Básica','Fich':'Fitch','Academica':'Académica','Armonizacion':'Armonización',
 'Publico':'Público','Publicos':'Públicos','Civica':'Cívica','Alcoholicas':'Alcohólicas','Apóyo':'Apoyo','Semaforos':'Semáforos','Sindico':'Síndico',
 'Insituto':'Instituto','Indigenas':'Indígenas','Dsubdirección':'Subdirección','Depto':'Departamento','Deptos':'Departamentos','Adquisicion':'Adquisición','Caracter':'Carácter',
 'Secretaria':'Secretaría','Atencion':'Atención','Niños,':'Niños,','Par':'para el','Dau':'DAU','Doium':'DOIUM','Isabi':'(ISABI)','Hr':'HR','Sp':'','Mas':'Más','Pre-jubilados':'Prejubilados'}
def titulo(s):
    s = re.sub(r'\s+', ' ', s).strip(' .')
    out = []
    for i, w in enumerate(s.split(' ')):
        m = re.match(r'^(\W*)(.*?)(\W*)$', w); a, b, c = m.groups()
        if b.upper() in SIGLAS: b = b.upper()
        elif b.lower() in MINUS and i: b = b.lower()
        else: b = b[:1].upper() + b[1:].lower(); b = FIX.get(b, b)
        out.append(a + b + c)
    return ' '.join(out)
def limpia_unidad(s):
    p = re.split(r'\s*-\s+|\s+-\s*', s)
    while len(p) > 1 and re.fullmatch(r'[A-Z]{1,10}|R33|\d{3} R33', p[0].strip()): p.pop(0)
    while len(p) > 1 and re.fullmatch(r'[A-Z]{1,5}', p[-1].strip()): p.pop()
    t = titulo(' – '.join(p))
    return t.replace('del.la', 'de la').replace('Del.La', 'Delegación La').replace('Del.', 'Delegación').replace('(2.10)', '').replace('Inmuebles )', 'Inmuebles').replace('Banamex – Dpr', 'Banamex').replace('Sub-dirección', 'Subdirección').strip()
def lugares(t):
    t = t.replace('la del. ', 'la Delegación ').replace('Delegaciónla', 'Delegación La')
    return re.sub(r'\bla (Presa|Mesa)\b', r'La \1', t).strip()

RAMOS = {'16':'Paramunicipales (subsidios a organismos)','12':'Delegaciones municipales','13':'Tribunal Unitario Contencioso Administrativo','14':'Regidores','15':'Sindicatura Procuradora',
 '31':'Zona Federal Marítima Terrestre (ZOFEMAT)','32':'FORTAMUN: fondo federal para seguridad','33':'FISM: fondo federal para infraestructura social',
 '10':'Secretaría de Movilidad Urbana Sustentable','05':'Secretaría de Seguridad y Protección Ciudadana','26':'Secretaría de Protección al Ambiente','02':'Secretaría de Gobierno Municipal'}

# 1. Unidad ejecutora y partida
ramos = {}
ramo = uni = gran = pend = None; n = 0
for l in leer('2026_LDPEGP_PPE_PorUnidadEjecutorayPartida.txt'):
    # Nombres muy largos: el código queda en un renglón y el nombre con el monto en el siguiente
    if m := re.match(r'^ +(\d{5}) +(\d{1,3})\s*$', l): pend = m.groups(); continue
    if pend and (m := re.match(r'^ +(\S.*?) +'+AMT+r'\s*$', l)):
        l = f'  {pend[0]}  {m[1]}  {pend[1]}  {m[2]}'; pend = None
    if m := re.match(r'^(\d\d) {4,}(\S.*)$', l):
        ramo = ramos.setdefault(m[1], {'id': m[1], 'n': RAMOS.get(m[1]) or titulo(m[2]), 'u': {}})
    elif m := re.match(r'^ (\d{3}) (\S.*)$', l):
        uni = ramo['u'].setdefault(m[1], {'id': m[1], 'n': lugares(limpia_unidad(m[2])), 'o': m[2].strip(), 'p': []})
    # Partida 21103: el PDF omite el nombre y solo trae programa y monto
    elif m := re.match(r'^ +(\d{5}) +(\d{1,3}) +'+AMT+r'\s*$', l):
        uni['p'].append((m[1], int(m[2]), num(m[3]))); n += 1
    elif m := re.match(r'^ +(\d{5}) +(\S.*?) *(\d{1,3}) +'+AMT+r'\s*$', l):
        uni['p'].append((m[1], int(m[3]), num(m[4]))); n += 1
    elif re.match(r'^ *\d{5} ', l): sys.exit('Línea sin interpretar: ' + l)
    elif m := re.search(r'Total Unidad Ejecutora +'+AMT, l):
        exige(sum(x[2] for x in uni['p']) == num(m[1]), f"unidad {ramo['id']}-{uni['id']}")
    elif m := re.search(r'Total Ramo +'+AMT, l):
        exige(sum(x[2] for u in ramo['u'].values() for x in u['p']) == num(m[1]), 'ramo ' + ramo['id'])
    elif m := re.search(r'TOTAL UNIDADES ADMINISTRATIVAS +'+AMT, l): gran = num(m[1])
todo = [(r, u, *x) for r in ramos.values() for u in r['u'].values() for x in u['p']]
exige(sum(x[4] for x in todo) == gran, 'gran total')

# 2. Contra clasificación administrativa
for l in leer('2026_LDPEGP_PPE_ClasificacionAdministrativa.txt'):
    if m := re.match(r'^ +(\d\d) +.*? '+AMT, l):
        exige(sum(x[4] for x in todo if x[0]['id'] == m[1]) == num(m[2]), 'administrativa ' + m[1])

# 3. Partidas globales 2026 y 2025
def globales(f):
    d = {}
    for l in leer(f):
        if m := re.match(r'^ *(\d{5}) +(\S.*?) *'+AMT+r'\s*$', l): d[m[1]] = (m[2].strip(), num(m[3]))
        elif m := re.search(r'TOTAL PARTIDAS +'+AMT, l): t = num(m[1])
    # 2025 tiene un centavo de redondeo en el original; el renglón sin código de 2026 se resuelve abajo
    return d, t, t - sum(v[1] for v in d.values())
g26, t26, dif26 = globales('2026_LDPEGP_PPE_PorPartidasGlobales.txt'); g25, t25, dif25 = globales('2025_LDPEGP_PPE_PorPartidasGlobales.txt')
exige(abs(dif25) <= D('0.01'), f'partidas 2025 {dif25}')
# El PDF de partidas globales 2026 trae un monto sin código ni nombre: debe ser la única partida que falta
falta = {x[2] for x in todo} - set(g26)
print('partidas ausentes en globales:', falta, dif26)
exige(len(falta) == 1 and sum(x[4] for x in todo if x[2] in falta) == dif26, 'renglón sin código')
c0 = falta.pop(); nom0 = g25[c0][0]; g26[c0] = (nom0, dif26)
for c, (nom, v) in g26.items(): exige(sum(x[4] for x in todo if x[2] == c) == v, 'partida ' + c)
exige(t26 == gran, 'total 2026')

# 4. Definiciones oficiales
txt = '\n'.join(leer('2026_XV_ClasificadorporObjetodelGastodeTJBC_2026.txt')[1360:])
defs = {}
for m in re.finditer(r'(?m)^ *(\d{5}) +([^\n.]{4,}(?:\n[^\n.]+)?)\. +((?:.+\n)+)', txt):
    defs.setdefault(m[1], re.sub(r'\s+', ' ', re.split(r'CTA\. ?CONTABLE', m[3])[0]).strip())

# 5. Programas
prog = {}
for l in leer('2026_II_PPE_DescripcionClaradelosProgramas_2026.txt'):
    if m := re.match(r'^ *(\d{1,3}) +(\S.*?) +(\d[A-Z]) +([\d.]+) +'+AMT, l):
        prog[int(m[1])] = {'n': lugares(titulo(m[2])), 'cat': m[3], 'f': m[4]}
        exige(sum(x[4] for x in todo if x[3] == int(m[1])) == num(m[5]), 'programa ' + m[1])
exige({x[3] for x in todo} <= set(prog), 'programa faltante')
prog[2]['n'] = 'Movilidad Urbana Sustentable'; prog[67]['n'] = 'Fomento de Programas Sociales (Delegación Otay Centenario)'

# 6. Función
fun = {}
for l in leer('2026_LDPEGP_PPE_ClasificacionFuncional_FinalidadyFuncion.txt'):
    if m := re.match(r'^ *(\d\.\d) +(\S.*?) +'+AMT, l):
        exige(sum(x[4] for x in todo if prog[x[3]]['f'].startswith(m[1])) == num(m[3]), 'función ' + m[1]); fun[m[1]] = m[2]

# 7. Historia por capítulo
hist = {}
for a in range(2020, 2027):
    f = f'{a}_ObjetodelGasto.txt' if a < 2025 else f'{a}_LDPEGP_PPE_PorObjetodelGasto_CapituloyConcepto.txt'
    caps, t = {}, None
    for l in leer(f):
        if m := re.match(r'^ *([1-9])([1-9])000 +(\S.*?) +'+AMT, l): caps[m[1]] = caps.get(m[1], D(0)) + num(m[4])
        elif m := re.search(r'TOTAL +'+AMT, l): t = num(m[1])
    exige(abs(sum(caps.values()) - t) <= (0 if a == 2026 else D('0.05')), f'historia {a}: {sum(caps.values())} vs {t}'); hist[a] = {'t': float(t), 'c': {k: float(v) for k, v in caps.items()}}

# 8. Plazas
tp = None
for l in leer('2026_XII_ComparativodePlazas_2025-2026.txt'):
    if 'TOTALES' in l: tp = l

# Categorías de personal: (2025, 2026)
cat = ['Elección popular', 'Base', 'Confianza', 'Confianza II', 'Maestros', 'Policía', 'Tiempo y obra determinada', 'Total']
tk = tp.split('TOTALES')[1].replace(',', '').split(); plazas = []
for c in cat:  # 2025, 2026 y diferencia ("-" es cero y "- 42" es negativo)
    a, b, x = tk.pop(0), tk.pop(0), tk.pop(0); a, b = int(a), int(b)
    if x == '-' and b < a: tk.pop(0)
    plazas.append([c, a, b])
exige(sum(p[2] for p in plazas[:-1]) == plazas[-1][2] and sum(p[1] for p in plazas[:-1]) == plazas[-1][1], 'suma de plazas')

# 9. Obras (transcritas a mano de un PDF escaneado) contra el presupuesto de su unidad
obras = list(csv.DictReader(open(R/'public/datos/obras-2026.csv', encoding='utf-8')))
for k in {(o['unidad'], o['partida']) for o in obras}:
    exige(sum(D(o['monto']) for o in obras if (o['unidad'], o['partida']) == k) == sum(x[4] for x in todo if x[0]['id'] == '06' and x[1]['id'] == k[0] and x[2] == k[1]), f'obras {k}')
contratos = list(csv.DictReader(open(R/'public/datos/contratos-plurianuales.csv', encoding='utf-8')))
conceptos = {}
for f in ('2025', '2026'):
    for l in leer(f+'_LDPEGP_PPE_PorObjetodelGasto_CapituloyConcepto.txt'):
        if m := re.match(r'^ *([1-9][1-9])000 +(\S.*?) +'+AMT, l): conceptos[m[1]] = m[2][:1].upper() + m[2][1:]

used = sorted({x[2] for x in todo} | set(g25))
out = {'total': float(gran),
 'ramos': [{'id': r['id'], 'n': r['n'], 'u': [{'id': u['id'], 'n': u['n'], 'o': u['o'], 'p': [[c, p, float(v)] for c, p, v in u['p']]} for u in r['u'].values()]} for r in ramos.values()],
 'partidas': {c: {'n': re.sub(r'\s+', ' ', (g26.get(c) or g25[c])[0]), 'd': defs.get(c, ''), 'a': float(g25[c][1]) if c in g25 else 0} for c in used},
 'programas': prog, 'historia': hist, 'conceptos': conceptos, 'plazas': plazas, 'obras': [{**o, 'monto': float(o['monto'])} for o in obras], 'contratos': contratos}
(R/'public/datos').mkdir(exist_ok=True)
(R/'public/datos/presupuesto.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
with open(R/'public/datos/presupuesto-tijuana-2026.csv', 'w', newline='', encoding='utf-8-sig') as h:
    w = csv.writer(h); w.writerow('ramo dependencia unidad unidad_nombre_oficial programa programa_nombre funcion capitulo partida partida_nombre monto_2026'.split())
    for r, u, c, p, v in todo: w.writerow([r['id'], r['n'], u['id'], u['o'], p, prog[p]['n'], prog[p]['f'], c[0]+'0000', c, g26[c][0], v])
def tabla(f, cab, filas):
    with open(R/'public/datos'/f, 'w', newline='', encoding='utf-8-sig') as h: w = csv.writer(h); w.writerow(cab); w.writerows(filas)
CAPS = ['Servicios personales','Materiales y suministros','Servicios generales','Transferencias, subsidios y ayudas','Bienes muebles, inmuebles e intangibles','Inversión pública','Inversiones financieras y provisiones','Participaciones y aportaciones','Deuda pública']
tabla('historico-por-capitulo.csv', ['anio', 'capitulo', 'nombre', 'monto'], [[a, f'{c}0000', CAPS[c-1], f"{h['c'].get(str(c), 0):.2f}"] for a, h in hist.items() for c in range(1, 10)])
tabla('partidas-2025-2026.csv', ['partida', 'nombre', 'monto_2025', 'monto_2026', 'definicion'], [[c, out['partidas'][c]['n'], g25[c][1] if c in g25 else 0, g26[c][1] if c in g26 else 0, defs.get(c, '')] for c in used])
print(f"OK: {n} renglones, {sum(len(r['u']) for r in ramos.values())} unidades, {len(g26)} partidas, total {gran}; sin definición: {[c for c in g26 if c not in defs]}")

# Texto inicial del HTML: así las cifras se leen sin JavaScript y las encuentran los buscadores
def pone(s, marca, h):
    exige(f'<!--{marca}-->' in s, 'marca ' + marca); return re.sub(f'<!--{marca}-->.*?<!--/{marca}-->', lambda _: f'<!--{marca}-->{h}<!--/{marca}-->', s, flags=re.S)
CIEN = [('1', 'Personal'), ('3', 'Servicios y rentas'), ('4', 'Subsidios y apoyos'), ('2', 'Materiales y combustible'), ('6', 'Obra pública'), ('5', 'Equipo y mobiliario'), ('789', 'Lo demás')]
fila = lambda n, v: f'<li><span class="fila"><span>{html.escape(n)}</span><span></span><span class="num">${v / 1000000:,.1f} mdp</span><span class="num pct">{v / gran * 100:.1f}%</span></span></li>'
pag = R/'public/index.html'; s = pag.read_text(encoding='utf-8')
s = pone(s, 'cien', ''.join(f'<p>{n}: ${sum(x[4] for x in todo if x[2][0] in k) / 1000000:,.1f} mdp</p>' for k, n in CIEN))
por_ramo = sorted(((r['n'], sum(x[4] for x in todo if x[0] is r)) for r in ramos.values()), key=lambda t: -t[1])
s = pone(s, 'filas', ''.join(fila(*t) for t in por_ramo))
pag.write_text(s, encoding='utf-8')
