#!/usr/bin/env python3
"""Lee los textos de fuentes/ (PDF oficiales pasados por `pdftotext -layout`) y los CSV transcritos de PDF escaneados,
genera los demás datos de public/datos/ y escribe las cifras en las páginas. No abre los PDF.
Se detiene si alguna suma no coincide al centavo con los totales impresos en los documentos."""
import csv, html, json, re, sys, unicodedata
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

# Inflación: cada proyecto se aprueba a fines del año anterior, así que se lleva de los precios de ese diciembre a los del diciembre más reciente
inpc = {int(x['anio']): x for x in csv.DictReader(open(R/'fuentes/inpc_diciembre.csv', encoding='utf-8'))}
for a, x in inpc.items():
    if a - 1 in inpc: exige(round((D(x['inpc_diciembre']) / D(inpc[a-1]['inpc_diciembre']) - 1) * 100, 2) == D(x['inflacion_anual']), f'INPC {a}')
base_inpc = max(inpc); factor = {a: float(D(inpc[base_inpc]['inpc_diciembre']) / D(inpc[a-1]['inpc_diciembre'])) for a in hist}
exige(factor[2026] == 1, 'INPC base')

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

# 9. Obras (transcritas con Claude de un PDF escaneado) contra el presupuesto de su unidad
obras = list(csv.DictReader(open(R/'public/datos/obras-2026.csv', encoding='utf-8')))
for k in {(o['unidad'], o['partida']) for o in obras}:
    exige(sum(D(o['monto']) for o in obras if (o['unidad'], o['partida']) == k) == sum(x[4] for x in todo if x[0]['id'] == '06' and x[1]['id'] == k[0] and x[2] == k[1]), f'obras {k}')
contratos = list(csv.DictReader(open(R/'public/datos/contratos-plurianuales.csv', encoding='utf-8')))

# 10. Contratos (transcritos aparte) contra el PDF: cada bloque del documento debe tener el mismo monto, proveedor y vigencia
plano = lambda t: ''.join(x for x in unicodedata.normalize('NFD', t.upper()) if not unicodedata.combining(x))
palabras = lambda t: set(re.findall(r'[A-Z]{4,}', plano(t)))
bloques = {num(m[1]): b for b in re.split(r'\n\s*\n\s*\n', '\n'.join(leer('2026_XIV_C-PLURIANUALES2026.txt'))) if (m := re.search(r'\$ +'+AMT, b))}
exige(len(contratos) == len(bloques) and {D(c['monto_iva_incluido']) for c in contratos} == set(bloques), 'montos de contratos')
for c in contratos:
    b = bloques[D(c['monto_iva_incluido'])]; faltan = palabras(c['proveedor']) - palabras(b)
    exige(not faltan, f"proveedor {c['proveedor']}: {faltan}")
    fechas = [f'{f[8:]}/SEPT/{f[:4]}' for f in (c['inicio'], c['fin'])]  # Los seis van de septiembre a septiembre
    exige(all(f[5:7] == '09' for f in (c['inicio'], c['fin'])) and all(f in b.replace('/ ', '/') for f in fechas), f"vigencia {c['proveedor']}")

# 11. Lo que aprobó Cabildo (Acta 32) y el presupuesto 2025 modificado, según la Tesorería
acta = ' '.join(' '.join(leer('2026_Acta32_Cabildo_pagina31.txt')).split())
exige(f'${gran:,.2f}' in acta and f'los {len({x[3] for x in todo})} Programas' in acta and f'total de {plazas[-1][2]:,} empleados' in acta and 'UNANIMIDAD' in acta, 'Acta 32')
comparativo = re.search(r'Total General: +'+AMT+' +'+AMT+' +'+AMT+' +'+AMT, '\n'.join(leer('2026_VIII-IX_ComparativoPresupuesto_ultima_pagina.txt')))
exige(comparativo and num(comparativo[4]) == gran, 'comparativo 2025-2026')

# 11b. Cifras sueltas que citan las páginas: deben estar en el texto de su documento
def cita(archivo, *textos):
    t = ' '.join(' '.join(leer(archivo + '.txt')).split()).replace('’', ',')
    for x in textos: exige(x in t, f'{archivo}: {x}')
    return num(textos[0])
CITAS = {k: cita(*v) for k, v in {
 'camaras': ('2025_Acta13_Cabildo_pagina139', '3,276,451,807.20', '6,366', '180 meses'), 'camaras31': ('2025_Acta31_Cabildo_pagina3', '3,276,451,807.20', '6,366', '180 meses'),
 'obra_plurianual': ('2025_Acta13_Cabildo_pagina105', '2,014,468,341.00'), 'credito': ('2026_Acta54_Cabildo_pagina18', '200,000,000.00'), 'ingresos27': ('2026_Acta54_Cabildo_pagina58', '13,458,338,341.00'),
 'por_pagar': ('2025_NotasEstadosFinancieros_pagina22', '2,966,792,359.00'), 'proveedores': ('2025_NotasEstadosFinancieros_pagina22', '1,181,536,058.00'),
 'guia25': ('2025_LDF_GuiaDeCumplimiento_pagina1', '12,559,643,783.35')}.items()}
exige(CITAS['camaras'] == CITAS['camaras31'], 'videovigilancia, Actas 13 y 31')
exige('quinientos, tres' in ' '.join(leer('2026_Acta32_Cabildo_paginas37y38.txt')), 'Acta 32, páginas 37 y 38')

# 12. Gasto real, transcrito con Claude de la Cuenta Pública (PDF escaneados). Cada fila y cada columna se comprueba sola:
# aprobado + cambios = modificado, modificado - devengado = subejercicio, los conceptos suman el capítulo y los capítulos el total
def tabla_csv(f): return list(csv.DictReader(open(R/'public/datos'/f, encoding='utf-8-sig')))
COL = ['aprobado', 'ampliaciones_reducciones', 'modificado', 'devengado', 'pagado', 'subejercicio']; cent = D('0.05')
def fila_ok(x, q):
    a, c, m, d, _, s = v = [D(x[k]) for k in COL]
    exige(abs(a + c - m) <= cent and abs(m - d - s) <= cent, f'gasto real, fila {q}'); return v
real_anual = {}
for x in tabla_csv('gasto-real-2020-2025.csv'): real_anual.setdefault(int(x['anio']), {})[x['capitulo'][0]] = fila_ok(x, x['anio'] + ' ' + x['nombre'])
exige(sorted(real_anual) == list(range(2020, 2026)), 'años de gasto real')
for a, caps in real_anual.items():
    exige(len(caps) == 10, f'capítulos {a}'); t = caps['T']
    for i, k in enumerate(COL): exige(abs(sum(v[i] for c, v in caps.items() if c != 'T') - t[i]) <= cent, f'gasto real {a}, {k}')
    # Lo aprobado en la Cuenta Pública es el proyecto que ya leímos de otro PDF; difiere, si acaso, por centavos
    exige(all(abs(float(v[0]) - hist[a]['c'].get(c, 0)) < 1 for c, v in caps.items() if c != 'T'), f'aprobado {a} contra el proyecto')
real_concepto = [(x['concepto'][:2], x['nombre'], fila_ok(x, x['nombre'])) for x in tabla_csv('gasto-real-2025-por-concepto.csv')]
for c in '123456789':
    for i, k in enumerate(COL): exige(sum(v[i] for q, _, v in real_concepto if q[0] == c) == real_anual[2025][c][i], f'conceptos 2025, capítulo {c}, {k}')
for q, _, v in real_concepto: exige(abs(v[0] - sum(m for c, (_, m) in g25.items() if c[:2] == q)) < 1, f'concepto {q} contra el proyecto 2025')

# Segundo documento oficial, 2020 a 2024: el reporte de Disciplina Financiera parte cada capítulo en etiquetado y no etiquetado
cotejo = {(int(x['anio']), x['capitulo']): x for x in csv.DictReader(open(R/'fuentes/cotejo_DisciplinaFinanciera_2020-2024.csv'))}
for a in range(2020, 2025):
    for c, v in real_anual[a].items():
        if c == 'T': continue
        for i, k in ((0, 'aprobado'), (2, 'modificado'), (3, 'devengado'), (4, 'pagado')):
            otro = sum(D(cotejo[a, c][f'parte_{p}_{k}']) for p in (1, 2)) if (a, c) in cotejo else 0
            exige(abs(otro - v[i]) <= D('0.10'), f'cotejo de Disciplina Financiera {a}, capítulo {c}, {k}')

# Por dependencia, 2020 a 2025: cada fila cuadra y la suma es el total del año, que viene de otro documento
real_dep = {}
for x in tabla_csv('gasto-real-por-dependencia.csv'): real_dep.setdefault(int(x['anio']), {})[x['ramo']] = fila_ok(x, x['anio'] + ' ' + x['dependencia'])
nombre_dep = {x['ramo']: x['dependencia'] for x in tabla_csv('gasto-real-por-dependencia.csv')}
for a, deps in real_dep.items():
    for i, k in enumerate(COL): exige(sum(v[i] for v in deps.values()) == real_anual[a]['T'][i], f'dependencias {a}, {k}')
exige(sorted(real_dep) == sorted(real_anual), 'años por dependencia')
# 2020 y 2022, segundo documento oficial. En 2020 el original trae 54 renglones: se agrupan por el código que él mismo usa
for x in csv.DictReader(open(R/'fuentes/cotejo_dependencias_2020_2022.csv')):
    v = real_dep[int(x['anio'])][x['ramo']]; exige((D(x['aprobado']), D(x['devengado'])) == (v[0], v[3]), f"cotejo de dependencias {x['anio']}, {x['ramo']}")
suma20 = {}
for x in csv.DictReader(open(R/'fuentes/2020_dependencias_detalle.csv')):
    suma20[x['ramo']] = [a + b for a, b in zip(suma20.get(x['ramo'], [0] * 6), fila_ok(x, '2020 ' + x['nombre']))]
exige(all(suma20[r] == v for r, v in real_dep[2020].items()) and len(suma20) == len(real_dep[2020]), 'detalle de dependencias 2020')
# 2021, 2023 y 2024, segundo documento oficial: el listado por unidad (escaneado, leído por un programa de reconocimiento de texto) debe sumar las seis columnas de cada dependencia
suma_uni = {}
for x in csv.DictReader(open(R/'fuentes/cotejo_unidades_2021_2023_2024.csv', encoding='utf-8')):
    k = (int(x['anio']), x['ramo']); suma_uni[k] = [a + b for a, b in zip(suma_uni.get(k, [0] * 6), fila_ok(x, f"{x['anio']}, página {x['pagina']}, renglón {x['renglon']}"))]
for a in (2021, 2023, 2024): exige({r: v for (b, r), v in suma_uni.items() if b == a} == {**real_dep[a], 'T': real_anual[a]['T']}, f'listado por unidad {a}')
# 2025, segundo documento: el listado por unidad debe sumar lo aprobado y lo gastado de cada dependencia
real_uni = [(x['ramo'], x['unidad'], D(x['aprobado']), D(x['devengado'])) for x in tabla_csv('gasto-real-2025-por-unidad.csv')]
for r, v in real_dep[2025].items():
    exige(sum(u[2] for u in real_uni if u[0] == r) == v[0] and sum(u[3] for u in real_uni if u[0] == r) == v[3], f'unidades de {nombre_dep[r]}')

# 13. Ingresos. 2026: cada monto debe estar junto a su clave en la Ley de Ingresos. 2025: Cuenta Pública (escaneado), en pesos enteros
ley = [l for l in leer('2026_LeyDeIngresos_paginas9a13.txt') if l.strip()]; ing = tabla_csv('ingresos-2026.csv')
for x in ing:
    donde = [i for i, l in enumerate(ley) if re.match(rf'^ *{x["clave"]}(?: |$)', l)]
    exige(any(f"{int(x['estimado_2026']):,}" in ' '.join(ley[max(0, i-3):i+3]) for i in donde), f"ingreso {x['clave']} {x['nombre']}")
monto_ing = {x['clave']: int(x['estimado_2026']) for x in ing}
total_ing = int(re.search(r'TOTAL, DE INGRESOS +([\d,]+)', '\n'.join(ley))[1].replace(',', ''))
exige(abs(sum(v for k, v in monto_ing.items() if len(k) == 1) - total_ing) <= 2, 'total de la Ley de Ingresos')
for k in monto_ing:
    if len(k) == 1: exige(abs(sum(v for q, v in monto_ing.items() if len(q) == 2 and q[0] == k) - monto_ing[k]) <= 2, f'rubro de ingresos {k}')
# 13b. Ley de Ingresos 2027 (Periódico Oficial del 30 de diciembre de 2026): mismas comprobaciones que 2026
def paginas(n):  # {número de página impreso: texto en un solo renglón}
    return {int(re.search(r'Página +(\d+)', p)[1]): re.sub(r'\s+', ' ', p) for p in (F/n).read_text(encoding='utf-8').split('\f') if p.strip()}
ley27 = [l for l in leer('2027_LeyDeIngresos_paginas9a13.txt') if l.strip()]; ing27 = tabla_csv('ingresos-2027.csv')
for x in ing27:
    donde = [i for i, l in enumerate(ley27) if re.match(rf'^ *{x["clave"]}(?: |$)', l)]
    exige(any(f"{int(x['estimado_2027']):,}" in ' '.join(ley27[max(0, i-3):i+3]) for i in donde), f"ingreso 2027 {x['clave']} {x['nombre']}")
monto27 = {x['clave']: int(x['estimado_2027']) for x in ing27}
total27 = int(re.search(r'TOTAL, DE INGRESOS +([\d,]+)', '\n'.join(ley27))[1].replace(',', ''))
exige(abs(sum(v for k, v in monto27.items() if len(k) == 1) - total27) <= 2, 'total de la Ley de Ingresos 2027')
for k in monto27:
    if len(k) == 1: exige(abs(sum(v for q, v in monto27.items() if len(q) == 2 and q[0] == k) - monto27[k]) <= 2, f'rubro de ingresos 2027 {k}')
for k in ('12', '82'): exige(abs(sum(v for q, v in monto27.items() if len(q) == 4 and q[:2] == k) - monto27[k]) <= 2, f'tipo de ingresos 2027 {k}')
exige(total27 - sum(v for k, v in monto27.items() if len(k) == 1) == 1, 'diferencia de un peso que explica ingresos.html')
exige(total27 < CITAS['ingresos27'], 'la ley 2027 es menor que la iniciativa')

# 13c. Valor del suelo por zona, 2026 y 2027. El PDF parte los nombres largos en dos renglones y repite la clave 2042 en tres colonias
def zonas(n):
    o, act, lee = {}, None, False
    for p in (F/n).read_text(encoding='utf-8').split('\f'):
        if not p.strip(): continue
        pag = int(re.search(r'Página +(\d+)', p)[1])
        for l in p.splitlines():
            if 'TABLA DE VALORES UNITARIOS PARA' in l: lee, act = not o or 'PARA LAS' in l, None; continue  # Entre las zonas y las no urbanizadas vienen las calles, que no se leen
            if 'AJUSTE' in l: lee = False
            if not lee or not l.strip() or 'PERIÓDICO' in l or re.match(r'^\s*(\d{1,3}\s*$|ZONAS? |ZONA$|HOM|REFERENCIA|VALOR|M2)', l): continue
            if m := re.match(r'^\s*(\d{4}(?:-[NS])?|90\d)\s+(\S.*?)(?:\s+'+AMT+r')?\s*$', l):
                act = (m[1], sum(k[0] == m[1] for k in o)); o[act] = [re.sub(r'\s+', ' ', m[2]), m[3] and num(m[3]), pag]
            else:
                exige(act, f'{n}, página {pag}: {l.strip()}')
                if re.match(r'^\s*'+AMT+r'\s*$', l) and o[act][1] is None: o[act][1] = num(l.strip())
                else: o[act][0] += ' ' + l.strip()
    exige(all(v[1] for v in o.values()), n + ': zona sin valor'); return o
z26, z27 = zonas('2026_ValoresCatastrales_paginas322a347y391.txt'), zonas('2027_ValoresCatastrales_paginas333a356y397.txt')
exige(len(z26) == 939 and len(z27) == 941, 'número de zonas catastrales')  # Contadas también con un segundo lector de PDF
exige(all(z26[k][0] == z27[k][0] for k in z26 if k in z27) and {k[0] for k in z26 if k not in z27} == {'3065'}, 'zonas de 2026 y 2027')

# 13d. Tarifas 2027: cada una debe aparecer en su página, con su texto y su número de veces la UMA justo después
UMA = num(re.search(r'Diario +([\d.]+) pesos', '\n'.join(leer('2026_INEGI_UMA.txt')))[1])
sin_puntos = lambda t: re.sub(r'\s+', ' ', re.sub(r'(?:\. ?){2,}(?!\d)', ' ', t))
hoja = {k: sin_puntos(v) for k, v in paginas('2027_LeyDeIngresos_tarifas.txt').items()}; tarifas = tabla_csv('tarifas-2027.csv')
for x in tarifas:
    t = hoja[int(x['pagina'])]; valor = 'EXENTO' if x['veces_uma'] == '0' else x['veces_uma'] + ' VECES'
    exige(re.search(re.escape(x['texto_en_la_ley']) + r'[ .]*' + re.escape(valor), t), f"tarifa: {x['servicio']}, página {x['pagina']}")

# 13e. Reglas del predial: cada frase que resume la ficha debe estar en la página que cita
reglas = {**paginas('2027_LeyDeIngresos_paginas14a19.txt'), **paginas('2027_EstimulosFiscales_paginas430a435.txt'), **paginas('2027_LeyDeIngresos_tarifas.txt')}
for p, frases in {
 14: ['multiplicando los Valores Catastrales Unitarios de Terreno y Construcción'], 15: ['4.29 AL MILLAR', '100% (cien por ciento) del valor unitario de construcción'],
 16: ['deberá cubrir adicionalmente', 'Predios urbanos destinados al uso industrial 4.10 al millar', 'Predios baldíos 3.70 al millar', 'suburbanos 3.70 al millar'], 17: ['menor a 3.99 veces la unidad de medida', '01 de enero al 31 de marzo', 'causará recargos'],
 19: ['12% (doce por ciento) en el mes de enero', '10% (diez por ciento) en el mes de febrero', '5% (cinco por ciento) en el mes de marzo', 'exención de un 3% (tres por ciento) adicional', 'una sola exhibición'],
 430: ['construcciones verticales de 5 niveles o más, quienes podrán pagar con un 20% del valor de la construcción'],
 431: ['Ejercicio Fiscal del 2022', 'disminución del quince (15) por ciento'], 432: ['no podrá generar para los contribuyentes un pago del Impuesto Predial menor', 'no limita la aplicación', 'cincuenta por ciento (50%)', 'del mismo propietario y con una clave catastral'],
 433: ['veinticinco por ciento (25%)', 'ochenta por ciento(80%)', 'cincuenta y cinco por ciento (55%)', 'cuatro niveles e inferiores', 'de distintos propietarios y con más de una clave catastral', 'tasa del 2.46 al millar', 'tasa de 3.50 al millar'],
 434: ['una sola propiedad del contribuyente', 'edad igual o mayor a los sesenta años', '0.84 al millar', 'una sola casa habitación'],
 34: ['certificados médicos prenupciales ................... 2.00 VECES'], 40: ['Pensionados, jubilados, esposos, viudos e hijos de éstos, menores de edad, pagarán el 50% (cincuenta por ciento)', 'identificación o documento expedida por Institución Pública', 'personas migrantes, estarán exentos de pago, previa solicitud'], 195: ['Adultos mayores y personas con discapacidad', 'quedarán exentas de cubrir el monto para el trámite de certificado o constancia de residencia']}.items():
    for t in frases: exige(t in reglas[p], f'página {p} de la Ley de Ingresos 2027: {t}')
ing25 = {x['rubro']: [int(x[k]) for k in ('estimado', 'ampliaciones_reducciones', 'modificado', 'devengado', 'recaudado')] for x in tabla_csv('ingresos-2025.csv')}
for k, v in ing25.items(): exige(abs(v[0] + v[1] - v[2]) <= 2, f'ingresos 2025, {k}')
for i in range(5): exige(abs(sum(v[i] for k, v in ing25.items() if k != 'Total') - ing25['Total'][i]) <= 3, f'ingresos 2025, columna {i}')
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
def cambio(k): return (z27[k][1] / z26[k][1] - 1) * 100 if k in z26 else None
tabla('valores-catastrales-2026-2027.csv', ['zona', 'nombre', 'valor_m2_2026', 'valor_m2_2027', 'cambio_porcentual', 'pagina_2026', 'pagina_2027'],
 [[k[0], n, z26[k][1] if k in z26 else '', v, f'{cambio(k):.1f}' if k in z26 else '', z26[k][2] if k in z26 else '', p] for k, (n, v, p) in z27.items()])
tabla('partidas-2025-2026.csv', ['partida', 'nombre', 'monto_2025', 'monto_2026', 'definicion'], [[c, out['partidas'][c]['n'], g25[c][1] if c in g25 else 0, g26[c][1] if c in g26 else 0, defs.get(c, '')] for c in used])
print(f"OK: {n} renglones, {sum(len(r['u']) for r in ramos.values())} unidades, {len(g26)} partidas, total {gran}; sin definición: {[c for c in g26 if c not in defs]}")

# Las cifras se escriben en el HTML: así se leen sin JavaScript, cargan rápido y las encuentran los buscadores
from plantilla import pone
e = html.escape; M = 1000000
mdp = lambda v: f'${v / M:,.1f} millones' if abs(v) >= M else f'${v:,.0f}'
mill = lambda v: f'${float(v) / M:,.1f} millones'
# Una sola forma de comparar dos cifras en todo el sitio: la diferencia en palabras, una barra para la nueva y una marca para la anterior
def comparada(filas, antes, ahora, tope=None, clave=True):  # nombre, detalle, antes, ahora
    tope = tope or max(max(f[2], f[3]) for f in filas); ancho = lambda v: f'{max(v, 0) / tope * 100:.1f}%'
    def uno(n, d, a, b):
        dif = f'{mdp(abs(b - a))} {"más" if b > a else "menos"}' if b != a else 'Igual'
        return (f'<li><span>{n}{f"<small>{d}</small>" if d else ""}</span><strong class="num">{dif}</strong><span class="bala" aria-hidden="true"><i class="antes" style="width:{ancho(a)}"></i>{f'<i style="width:{ancho(b)}"></i>' if b else ""}</span>'
                f'<small class="cifras">{antes} {mdp(a).removesuffix(" millones") if min(a, b) >= M else mdp(a)}, {ahora.lower()} {mdp(b)}</small></li>')
    return (f'<p class="clave" aria-hidden="true"><span><i></i>{ahora}</span><span><i class="antes"></i>{antes}</span></p>' if clave else '') + '<ul class="comparada">' + ''.join(uno(*f) for f in filas) + '</ul>'
# Primero lo más grande; el resto queda a un toque, también sin JavaScript
def ver(texto, h): return f'<details class="ver"><summary>{texto}</summary>{h}</details>'
def tabla_ver(texto, cab, filas):
    n = lambda v: '–' if v is None else f'{v / M:,.1f}'.replace('-', '−')
    return ver(texto, f'<div class="scroll fija" tabindex="0" role="region" aria-label="{texto}"><table><caption>Millones de pesos</caption><thead><tr>' + ''.join(map(th, cab)) + '</tr></thead><tbody>'
        + ''.join(f'<tr><th scope="row">{f[0]}</th>' + ''.join(f'<td class="num">{n(v)}</td>' for v in f[1:]) + '</tr>' for f in filas) + '</tbody></table></div>')
th = lambda t, c='': f'<th scope="col"{c}>{t}</th>'
def pagina(p, **marcas):
    f = R/'public'/(p + '.html'); s = f.read_text(encoding='utf-8')
    for k, h in marcas.items(): s = pone(s, k, h)
    f.write_text(s, encoding='utf-8')
CORTO = {'1': 'Personal', '2': 'Materiales y combustible', '3': 'Servicios y rentas', '4': 'Subsidios y apoyos', '5': 'Equipo y mobiliario', '6': 'Obra pública', '7': 'Créditos y reservas', '8': 'Convenios', '9': 'Deuda'}

HABITANTES = 1922523  # Censo 2020, INEGI; también en public/assets/explorar.js
# Inicio: 100 pesos repartidos por el método de restos mayores
CIEN = [('1', 'Personal', 'Sueldos, aguinaldos, prestaciones y seguridad social de quienes trabajan en el municipio'),
 ('3', 'Servicios y rentas', 'Renta de vehículos y maquinaria, luz, mantenimiento, asesorías y difusión'),
 ('4', 'Subsidios y apoyos', 'Dinero que se transfiere a organismos, a la seguridad social y a personas'),
 ('2', 'Materiales y combustible', 'Gasolina, refacciones, asfalto, uniformes y papelería'),
 ('6', 'Obra pública', 'Calles, drenaje pluvial, edificios y espacios públicos'),
 ('5', 'Equipo y mobiliario', 'Compra de vehículos, cómputo, maquinaria y licencias'),
 ('789', 'Lo demás', 'Créditos y reservas, convenios y gastos de deuda')]
montos = [sum(x[4] for x in todo if x[2][0] in k) for k, _, _ in CIEN]
pesos = [int(m * 100 / gran) for m in montos]
for i in sorted(range(len(CIEN)), key=lambda i: pesos[i] - montos[i] * 100 / gran)[:100 - sum(pesos)]: pesos[i] += 1
exige(sum(pesos) == 100, 'reparto de 100 pesos')
cien = ''.join(f'<li><details name="cien" data-n="{n}" data-t="{t}"{" open" if i == 0 else ""}><summary><b class="num">${n}</b><span>{t}</span><span class="pista" aria-hidden="true"><i style="width:{n / pesos[0] * 100:.1f}%"></i></span><span class="num">${m / M:,.1f} millones</span></summary><p>{d}. <a href="/explorar#enque{"-" + k if len(k) == 1 else ""}">Ver a dónde va</a></p></details></li>' for i, ((k, t, d), m, n) in enumerate(zip(CIEN, montos, pesos)))
moneda = lambda i, on: f'<use href="#{"si" if on else "no"}" x="{i % 10 * 10}" y="{i // 10 * 10}"/>'
monedas = (f'<svg viewBox="0 0 100 100" role="img" aria-label="Cien monedas de un peso: {pesos[0]} resaltadas, las que pagan al personal del municipio"><defs><g id="si"><circle cx="5" cy="5" r="4.3" fill="var(--oro)"/><circle cx="5" cy="5" r="2.9" fill="var(--bg)"/></g>'
 '<g id="no"><circle cx="5" cy="5" r="4" fill="none" stroke="var(--borde)" stroke-width=".5"/><circle cx="5" cy="5" r="2.7" fill="none" stroke="var(--borde)" stroke-width=".3"/></g></defs>'
 + ''.join(moneda(i, i < pesos[0]) for i in range(100)) + f'</svg><figcaption>De cada 100 pesos, <strong>{pesos[0]}</strong> son para <strong>personal</strong>.</figcaption>')
reales = {a: h['t'] * factor[a] for a, h in hist.items()}; alza = lambda a, b: f'{(b / a - 1) * 100:.0f}%'
nominal, real = alza(hist[2020]['t'], hist[2026]['t']), alza(reales[2020], reales[2026])
sube25, inflacion = (hist[2026]['t'] / hist[2025]['t'] - 1) * 100, float(inpc[base_inpc]['inflacion_anual'])
exige(0 < sube25 < inflacion, 'la portada dice que el presupuesto sube menos que la inflación')
columnas = ''.join(f'<div><span class="num">{v / M:,.0f}</span><i style="height:calc((100% - 66px) * {v / max(reales.values()):.4f})"><b style="height:{hist[a]["t"] / v * 100:.1f}%"></b></i><small>{a}</small></div>' for a, v in reales.items())
pagina('index', cien=cien, monedas=monedas, columnas=columnas,
 cifra=f'<strong>${float(gran) / M:,.1f}</strong><span>millones de pesos planea gastar el municipio en 2026</span>',
 contexto=f'<li><b class="num">${float(gran) / HABITANTES:,.0f}</b><span>por habitante</span></li><li><b class="num">+{sube25:.1f}%</b><span>frente al proyecto de 2025. Los precios subieron {inflacion:.1f}% durante {base_inpc}.</span></li>',
 alzas=f'<li><b class="num">+{nominal}</b><span>en pesos de cada año</span></li><li><b class="num">+{real}</b><span>descontando la inflación</span></li>')

# Fecha, documento y página junto a la cifra principal de cada sección. Cambia REVISADO solo después de abrir cada PDF y ver la cifra en esa página.
REVISADO = '28 de diciembre de 2026'
WEB = 'https://www.tijuana.gob.mx/'; EGR = WEB + 'Dependencias/Tesoreria/PresupuestoEgresos/'; CP = WEB + 'dependencias/tesoreria/cp/'
REVISADO27 = '31 de diciembre de 2026'  # Igual, para lo que sale de la Ley de Ingresos 2027
def prueba(*docs, que='esta cifra', ver='comprobarla', fecha=REVISADO):  # (nombre, dirección, páginas)
    l = [f'<a href="{u}#page={re.match(r"[0-9]+", g)[0]}">{n}</a>, página{"" if g.isdigit() else "s"} {g}' for n, u, g in docs]
    return f'<p class="prueba">Revisamos {que} el {fecha}. Puedes {ver} en {" y ".join(l)}.</p>'
LI26, LI27 = CP + '2026/LI-TJBC_E-2026.pdf', CP + '2027/LI-TJBC_E-2027.pdf'
UNIDAD = EGR + '2026/LDPEGP/PPE_PorUnidadEjecutorayPartida.pdf'; PLAZAS = EGR + '2026/XII/ComparativodePlazas_2025-2026.pdf'
for p, h in {
 'index': prueba(('el Acta 32 de Cabildo', WEB + 'dependencias/cabildo/documentos/ACTA_32_XXV_13%20de%20Noviembre%20de%202025.pdf', '31')),
 'explorar': prueba(('el presupuesto por unidad y partida', UNIDAD, '330'), que='el total', ver='comprobarlo'),
 'cambios': prueba(('el presupuesto de 2020', EGR + '2020/ClasificacionObjetoGastoCapituloConcepto.pdf', '1'), ('el de 2026', EGR + '2026/LDPEGP/PPE_PorObjetodelGasto_CapituloyConcepto.pdf', '2'), que='los totales de 2020 y 2026', ver='comprobarlos'),
 'gasto-real': prueba(('la Cuenta Pública 2025', CP + '2025/I/II.InformacionPresupuestaria/B1-EAE_ClasificacionPorObjetodelGasto.pdf', '3'), que='estas cifras', ver='comprobarlas'),
 'ingresos': prueba(('la Ley de Ingresos 2027', LI27, '13'), fecha=REVISADO27),
 'obras': prueba(('el programa anual de obra', EGR + '2026/XIII/ProgramaAnualdeObraPublica_2026.pdf', '2, 4, 5, 6 y 7'), que='la lista'),
 'personal': prueba(('el comparativo de plazas', PLAZAS, '1'), que='estas cifras', ver='comprobarlas')}.items(): pagina(p, prueba=h)
from plantilla import QUIENES
for p in ('quienes-somos', 'privacidad'): pagina(p, quienes=QUIENES)
pagina('index', revisado=f'<p class="prueba">Revisamos estas cifras el {REVISADO}. Cada una dice en qué documento y página puedes comprobarla.</p>')

# Explorador: dependencias, por si no hay JavaScript
def fila(n, v, base, mayor, sub=''): return f'<span>{e(n)}{sub}</span><span class="pista" aria-hidden="true"><i style="width:{v / mayor * 100:.1f}%"></i></span><span class="num">{mdp(v)}</span><span class="num pct">{f"{v / base * 100:.1f}%" if v / base >= .0005 else "&lt;0.1%"}</span>'
por_ramo = sorted(((r['n'], sum(x[4] for x in todo if x[0] is r)) for r in ramos.values()), key=lambda t: -t[1])
pagina('explorar', filas=''.join(f'<li><span class="fila">{fila(n, v, gran, por_ramo[0][1])}</span></li>' for n, v in por_ramo))

# Cambios
SERIES = ['1', '3', '4', '2', '6', '5', '9']
celda = lambda v: f'<td class="num" data-v="{v:.0f}">{v / M:,.1f}</td>'
historia = '<caption>Millones de pesos corrientes</caption><thead><tr>' + th('Año') + th('Total') + ''.join(th(CORTO[k]) for k in SERIES) + th(f'Total a precios de diciembre de {base_inpc}') + '</tr></thead><tbody>' + ''.join(f'<tr data-f="{factor[a]:.6f}"><th scope="row">{a}</th>{celda(h["t"])}' + ''.join(celda(h['c'].get(k, 0)) for k in SERIES) + celda(h['t'] * factor[a]) + '</tr>' for a, h in hist.items()) + '</tbody>'
comp = sorted(((CORTO[k], '', hist[2025]['c'].get(k, 0), hist[2026]['c'].get(k, 0)) for k in CORTO), key=lambda t: -t[3]); alto = max(comp, key=lambda t: t[3] - t[2])
def enlace(c, n): return f'<a href="/explorar#enque-{c[0]}-{c[:2]}-{c}">{e(re.sub(r"\s+", " ", n))}</a>' if c in g26 and g26[c][1] else e(re.sub(r'\s+', ' ', n))
dif = sorted(((enlace(c, (g26.get(c) or g25[c])[0]), '', g25[c][1] if c in g25 else D(0), g26[c][1] if c in g26 else D(0)) for c in used), key=lambda t: t[2] - t[3])
def extremos(filas, antes, ahora):  # las seis que más suben y las seis que más bajan, con la misma escala
    a, b = filas[:6], filas[:-7:-1]; tope = max(max(f[2], f[3]) for f in a + b)
    exige(all(f[3] > f[2] for f in a) and all(f[3] < f[2] for f in b), 'las que suben y las que bajan')
    return [comparada(x[:3], antes, ahora, tope) + ver('Ver tres más', comparada(x[3:], antes, ahora, tope, False)) for x in (a, b)]
barra = lambda v, m: f'<span class="pista" aria-hidden="true"><i style="width:{abs(v) / m * 100:.1f}%"></i></span>'
suben, bajan = extremos(dif, 'En 2025', 'En 2026')
pagina('cambios', alza=f'El presupuesto creció {nominal} desde 2020. Sin la inflación, {real}', historia=historia, comparacion=comparada(comp, 'En 2025', 'En 2026'), suben=suben, bajan=bajan,
 t_tipos=f'{alto[0]} es lo que más sube de 2025 a 2026: {mill(alto[3] - alto[2])}')

# Obras y contratos
def lugar(o): return {'Todas': 'Todas las delegaciones', '': 'Sin delegación indicada'}.get(o['delegacion'], o['delegacion'])
orden = sorted(obras, key=lambda o: -D(o['monto'])); tipos_obra = {}
for o in orden: tipos_obra.setdefault(o['tipo'], []).append(o)
suma_obra = lambda l: sum(D(o['monto']) for o in l)
cuantas = lambda t, l: f'{len(l)} {"estudio" if t.startswith("Estudios") else "obra"}{"" if len(l) == 1 else "s"}'
grupos = sorted(tipos_obra.items(), key=lambda t: -suma_obra(t[1]))
pagina('obras', obrasn=f"{len(obras)} obras y estudios, {mdp(suma_obra(obras))}.",
 obras=''.join(f'<li><details><summary><span>{e(t)}<small>{cuantas(t, l)}</small></span><span class="pista" aria-hidden="true"><i style="width:{suma_obra(l) / suma_obra(grupos[0][1]) * 100:.1f}%"></i></span><span class="num">{mdp(suma_obra(l))}</span></summary><ul class="lista">'
  + ''.join(f'<li data-d="{e(lugar(o))}" data-m="{o["monto"]}"><span>{e(o["obra"])}<small>{e(lugar(o))}</small></span><span class="num">{mdp(D(o["monto"]))}</span></li>' for o in l) + '</ul></details></li>' for t, l in grupos),
 contratos=''.join(f'<li><span>{e(c["concepto"])}<small>{e(c["proveedor"])}</small>{barra(D(c["monto_iva_incluido"]), max(D(x["monto_iva_incluido"]) for x in contratos))}</span><span class="num">{mdp(D(c["monto_iva_incluido"]))}</span></li>' for c in contratos))

# Personal
filas_plazas = ''.join(f'<tr{" class=total" if n == "Total" else ""}><th scope="row">{n}{"" if n == "Total" else barra(b, max(p[2] for p in plazas[:-1]))}</th><td class="num">{a:,}</td><td class="num">{b:,}</td><td class="num">{"+" if b > a else "−" if b < a else ""}{abs(b - a):,}</td></tr>' for n, a, b in plazas)
con = {}
for x in todo:
    if x[2][0] == '1': con[x[2][:2]] = con.get(x[2][:2], 0) + x[4]
con = sorted(con.items(), key=lambda t: -t[1])
pagina('personal', plazas='<thead><tr>' + th('Tipo de plaza') + th('2025') + th('2026') + th('Cambio') + f'</tr></thead><tbody>{filas_plazas}</tbody>',
 gasto=''.join(f'<li><a class="fila" href="/explorar#enque-1-{k}">{fila(conceptos[k], v, montos[0], con[0][1])}<span class="ir" aria-hidden="true">›</span></a></li>' for k, v in con))


# Gasto real e ingresos
r25 = real_anual[2025]; T25 = r25['T']
NUMERO = {2: 'Dos', 3: 'Tres', 4: 'Cuatro', 5: 'Cinco', 6: 'Seis'}
anual = [(str(a), '', c['T'][0], c['T'][3]) for a, c in sorted(real_anual.items(), reverse=True)]
seguidos = next((i for i, f in enumerate(anual) if f[3] <= f[2]), len(anual)); exige(seguidos >= 2, 'años seguidos con gasto mayor a lo aprobado')
deps25 = sorted(real_dep[2025].items(), key=lambda t: -t[1][3]); tipos25 = sorted(((c, v) for c, v in r25.items() if c != 'T'), key=lambda t: -t[1][3])
real = lambda n, v: (n, '', v[0], v[3]); reng = lambda n, v: (n, v[0], v[3], v[4], v[3] - v[0]); CAB = ('Aprobado', 'Gastado', 'Ya pagado', 'Diferencia')
umas, umenos = extremos(sorted(((e(u[1]), e(nombre_dep[u[0]]), u[2], u[3]) for u in real_uni), key=lambda f: f[2] - f[3]), 'Aprobado', 'Gastado')
mas, menos = extremos(sorted((real(e(n), v) for _, n, v in real_concepto), key=lambda f: f[2] - f[3]), 'Aprobado', 'Gastado')
anios = sorted(real_dep); por_dep = sorted(nombre_dep, key=lambda r: -real_dep[2025].get(r, [0] * 6)[3])
monto_dep = lambda r, a: real_dep[a][r][3] if r in real_dep[a] else None
def mini(r):
    v = [monto_dep(r, a) or 0 for a in anios]
    return (f'<li><span>{e(nombre_dep[r])}</span><span class="mini" aria-hidden="true">' + ''.join(f'<i style="height:{x / max(v) * 100:.1f}%"><b style="height:100%"></b></i>' for x in v)
            + f'</span><span class="extremos" aria-hidden="true"><small>{anios[0]}</small><small>{anios[-1]}</small></span><small>De {f"${v[0] / M:,.1f}"} a {mill(v[-1])}</small></li>')
pagina('gasto-real', titular=f'En 2025 se gastaron {mill(T25[3])}: {mill(T25[3] - T25[0])} más de lo aprobado',
 resumen=''.join(f'<li><b class="num">${v / M:,.1f}</b><span>{t}</span></li>' for v, t in ((T25[0], 'millones aprobados al inicio de 2025'), (T25[2], 'millones autorizados al cierre, después de los cambios del año'), (T25[3], 'millones gastados'), (T25[4], 'millones ya pagados al cierre'))),
 t_anual=f'{NUMERO[seguidos]} años seguidos se gastó más de lo aprobado',
 anual=comparada(anual, 'Aprobado', 'Gastado') + tabla_ver('Ver la tabla, con lo ya pagado', ('Año', *CAB), [reng(str(a), c['T']) for a, c in sorted(real_anual.items(), reverse=True)]),
 t_deps=f'Cuatro dependencias y fondos sumaron {sum(v[3] for _, v in deps25[:4]) / T25[3] * 100:.0f} de cada 100 pesos gastados en 2025',
 deps=comparada([real(e(nombre_dep[r]), v) for r, v in deps25[:8]], 'Aprobado', 'Gastado') + tabla_ver(f'Ver las {len(deps25)} en tabla, con lo ya pagado', ('Dependencia o fondo', *CAB), [reng(e(nombre_dep[r]), v) for r, v in deps25]),
 umas=umas, umenos=umenos, mas=mas, menos=menos,
 tres='<ul class="minis">' + ''.join(map(mini, por_dep[:8])) + '</ul>' + tabla_ver(f'Ver las {len(por_dep)}, año por año', ('Dependencia o fondo', *map(str, anios)), [(e(nombre_dep[r]), *(monto_dep(r, a) for a in anios)) for r in por_dep]),
 t_gasto=f'{CORTO[tipos25[0][0]]} fue el mayor gasto de 2025: {tipos25[0][1][3] / T25[3] * 100:.0f} de cada 100 pesos',
 tipos=comparada([real(CORTO[c], v) for c, v in tipos25], 'Aprobado', 'Gastado') + tabla_ver('Ver la tabla, con lo ya pagado', ('Tipo de gasto', *CAB), [reng(CORTO[c], v) for c, v in tipos25]))
pct = lambda v: f'{v:.1f}%' if v >= .05 else 'Menos de 0.1%'
FUENTES = [('81', 'Participaciones federales y estatales', 'La parte que le toca a Tijuana de los impuestos que cobran la Federación y el Estado'), ('1', 'Impuestos', f'Sobre todo el predial, {mill(monto27["1201"])}, y el de compra de inmuebles, {mill(monto27["1202"])}'),
 ('82', 'Fondos federales con destino fijo', f'FORTAMUN, {mill(monto27["8202"])}, y FISM, {mill(monto27["8201"])}'), ('4', 'Derechos', 'Cobros por servicios y permisos, como registro civil, bomberos o licencias'), ('6', 'Aprovechamientos', 'Principalmente multas'),
 ('7', 'Ingresos de los organismos paramunicipales', 'Lo que cobran por sus servicios DIF, IMDET, IMAC y otros'), ('84', 'Incentivos por colaboración fiscal', 'Por ayudar a cobrar impuestos y multas federales y estatales'), ('5', 'Productos', 'La ley no detalla qué agrupa'), ('83', 'Convenios', 'Convenio de administración del predial y fondo de la Zona Federal Marítimo Terrestre (ZOFEMAT)')]
for m, t in ((monto_ing, total_ing), (monto27, total27)): exige(abs(sum(m[k] for k, _, _ in FUENTES) - t) <= 3, 'fuentes de ingreso')
FUENTES.sort(key=lambda t: -monto27[t[0]]); fuera = sum(monto27[k] for k in ('81', '82', '83', '84'))
sube27 = sorted(((n, '', monto_ing[k], monto27[k]) for k, n, _ in FUENTES), key=lambda t: -abs(t[3] - t[2]))
pagina('ingresos', titular=f'Para 2027 el municipio espera recibir {mill(total27)}', origen=f'De cada 100 pesos, {fuera / total27 * 100:.0f} vienen de la Federación y el Estado.',
 fuentes=''.join(f'<li><span>{e(t)}<small>{e(d)}</small>{barra(monto27[k], monto27[FUENTES[0][0]])}</span><span class="num">{mdp(monto27[k])}<small>{pct(monto27[k] / total27 * 100)}</small></span></li>' for k, t, d in FUENTES),
 t_cambio=f'Son {mill(total27 - total_ing)} más que en 2026: {(total27 / total_ing - 1) * 100:.1f}%',
 cambio=comparada([('Total', '', total_ing, total27)] + sube27, 'En 2026', 'En 2027'),
 detalle=comparada([(n, '', monto_ing[k], monto27[k]) for k, n in (('1201', 'Predial'), ('1202', 'Impuesto por compra de inmuebles'), ('8202', 'FORTAMUN'), ('8201', 'FISM'))], 'En 2026', 'En 2027', clave=False),
 t_cobrado=f'En 2025 se recibieron {mill(abs(ing25["Total"][4] - ing25["Total"][0]))} {"menos" if ing25["Total"][4] < ing25["Total"][0] else "más"} de lo esperado',
 cobrado=comparada([(k, '', v[0], v[4]) for k, v in sorted(ing25.items(), key=lambda t: -t[1][4])], 'Esperado', 'Recibido'))

# Ficha de Bomberos: el programa 31 reúne tres unidades; una de ellas se llama “Dirección de Bomberos”
bom = [x for x in todo if x[3] == 31]; tb = sum(x[4] for x in bom); por_uni = {}
for x in bom: por_uni.setdefault(x[1]['id'], [x[1], D(0)])[1] += x[4]
exige(set(por_uni) == {'010', '011', '012'} and sum(x[4] for x in todo if x[1]['id'] in por_uni and x[0]['id'] == '05') == tb, 'unidades de Bomberos')
direccion = por_uni['010'][1]; uni_b = sorted(por_uni.values(), key=lambda t: -t[1])
def junta(k):
    o = {}
    for x in bom: o[k(x)] = o.get(k(x), D(0)) + x[4]
    return sorted(o.items(), key=lambda t: -t[1])
cap_b, par_b = junta(lambda x: x[2][0]), junta(lambda x: x[2])
renglon = next(l for l in leer('2026_XII_ComparativodePlazas_2025-2026.txt') if 'DIRECCIÓN DE BOMBEROS' in l)
pb25, pb26 = (int(x) for x in re.findall(r'\d+', renglon)[-3:-1]); exige(pb26 - pb25 == int(re.findall(r'\d+', renglon)[-1]), 'plazas de Bomberos')
cobro = next(int(m[1].replace(',', '')) for l in ley if (m := re.search(r'4322 DIRECCIÓN DE BOMBEROS +([\d,]+)', l)))
real_b = [(u[1], u[2], u[3]) for u in real_uni if 'Bomberos' in u[1]]; exige(len(real_b) == 3, 'Bomberos en la Cuenta Pública')
ab, gb = sum(u[1] for u in real_b), sum(u[2] for u in real_b); exige(g26[par_b[0][0]][0] == 'Otras prestaciones', 'partida más grande de Bomberos')
pagina('dependencias/bomberos/index', titular=f'Los Bomberos de Tijuana tienen {mill(tb)} para 2026',
 resumen='Es lo planeado para todo el año, no lo ya gastado. Incluye a las tres oficinas que forman Bomberos.', prueba=prueba(('el presupuesto por unidad y partida', UNIDAD, '55, 56 y 57'), que='estas cifras', ver='comprobarlas'),
 datos=''.join(f'<li><b class="num">{a}</b><span>{b}</span></li>' for a, b in ((f'${float(tb) / HABITANTES:,.0f}', 'por habitante en 2026'), (f'${tb / gran * 100:.1f}', 'de cada 100 pesos del presupuesto municipal'), (f'{pb26:,}', f'plazas, {pb26 - pb25} más que en 2025'))),
 porque=f'Si buscas “bomberos” en el presupuesto, verás {mill(tb)} y también {mill(direccion)}. La primera es el programa completo. La segunda es solo una de sus oficinas, la Dirección de Bomberos. Casi todo el dinero está en otra: la Subdirección Técnica y Operativa.',
 unidades=''.join(f'<li><a class="fila" href="/explorar#quien-05-05_{u["id"]}">{fila(u["n"], v, tb, uni_b[0][1])}<span class="ir" aria-hidden="true">›</span></a></li>' for u, v in uni_b),
 nosumes=f'Los {mill(direccion)} de la Dirección ya están dentro de los {mill(tb)}.',
 t_enque=f'{cap_b[0][1] / tb * 100:.0f} de cada 100 pesos son para el personal', tipos=''.join(f'<li><span class="fila">{fila(CORTO[k], v, tb, cap_b[0][1])}</span></li>' for k, v in cap_b),
 partidas=''.join(f'<li><span>{enlace(c, g26[c][0])}{barra(v, par_b[0][1])}</span><span class="num">{mdp(v)}</span></li>' for c, v in par_b[:8]),
 opaca='El presupuesto no detalla qué agrupa “Otras prestaciones”, la partida más grande.',
 t_real=f'En 2025 se gastaron {mill(gb)}: {mill(abs(gb - ab))} {"menos" if gb < ab else "más"} de lo aprobado',
 real=comparada([('Todo Bomberos', '', ab, gb)] + sorted(((e(n), '', a, g) for n, a, g in real_b), key=lambda t: -t[3]), 'Aprobado', 'Gastado'),
 cobros=f'Para 2026, la Ley de Ingresos espera recibir {mill(cobro)} por derechos que se pagan a la Dirección de Bomberos. Es dinero que entra al municipio. Los documentos que revisamos no dicen que se destine a Bomberos, así que no lo sumes a su presupuesto.')

# Fichas por tema: cada una responde una pregunta que las secciones no contestan
def suma_por(clave, l):
    o = {}
    for x in l: o[clave(x)] = o.get(clave(x), D(0)) + x[4]
    return sorted(o.items(), key=lambda t: -t[1])
nom_ramo = lambda r: e(ramos[r]['n']); fichas = lambda *l: ''.join(f'<li><b class="num">{a}</b><span>{b}</span></li>' for a, b in l)
renglones = lambda l, base: ''.join(f'<li><span class="fila">{fila(a, v, base, l[0][1])}</span></li>' for a, v in l)
ligas = lambda l, base: ''.join(f'<li><a class="fila" href="/explorar#{h}">{fila(a, v, base, l[0][2])}<span class="ir" aria-hidden="true">›</span></a></li>' for h, a, v in l)
def primeras(l, k, base, que): return '<ul class="filas">' + ligas(l[:k], base) + '</ul>' + ver(f'Ver {que}', '<ul class="filas">' + ''.join(f'<li><a class="fila" href="/explorar#{h}">{fila(a, v, base, l[0][2])}<span class="ir" aria-hidden="true">›</span></a></li>' for h, a, v in l[k:]) + '</ul>')
gasto_dep = [(f'quien-{r}', ramos[r]['n'], v) for r, v in suma_por(lambda x: x[0]['id'], todo)]
ADMVA = EGR + '2026/LDPEGP/PPE_ClasificacionAdministrativa.pdf'; OBJETO = EGR + '2026/LDPEGP/PPE_PorObjetodelGasto_CapituloyConcepto.pdf'; PARTIDAS = EGR + '2026/LDPEGP/PPE_PorPartidasGlobales.pdf'; ANUAL = EGR + '2026/XIII/ProgramaAnualdeObraPublica_2026.pdf'
ACTA32 = WEB + 'dependencias/cabildo/documentos/ACTA_32_XXV_13%20de%20Noviembre%20de%202025.pdf'

# Presupuesto 2026: de cuánto es, quién lo aprobó y con qué otras cifras se confunde
pagina('temas/presupuesto-2026/index', titular=f'El presupuesto de Tijuana para 2026 es de {mill(gran)}', prueba=prueba(('el Acta 32 de Cabildo', ACTA32, '31')),
 datos=fichas((f'${float(gran) / HABITANTES:,.0f}', 'por habitante en todo el año'), (f'${float(gran) / 365 / M:,.1f}', 'millones de pesos por día, en promedio'), (f'+{sube25:.1f}%', 'frente al proyecto de 2025')),
 parecidas=''.join(f'<li><span>{t}<small>{d}</small></span><span class="num">{mill(v)}</span></li>' for t, d, v in (
  ('Presupuesto de egresos 2026', 'Lo que se planea gastar. Es la cifra de esta página.', gran), ('Ley de Ingresos 2026', f'Lo que se espera recibir. Es {mill(total_ing - int(gran))} más que lo planeado para gastar, y los documentos que revisamos no explican la diferencia.', total_ing),
  ('Presupuesto de egresos 2025', 'Lo que se aprobó para el año anterior.', T25[0]), ('Gasto real de 2025', 'Lo que se gastó al cierre de ese año, según la Cuenta Pública.', T25[3]), ('Ley de Ingresos 2027', 'Lo que se espera recibir el año siguiente. No es el presupuesto de egresos 2027.', total27))),
 t_quien=f'Tres dependencias tienen {sum(v for _, _, v in gasto_dep[:3]) / gran * 100:.0f} de cada 100 pesos', quien=primeras(gasto_dep, 6, gran, f'las otras {len(gasto_dep) - 6}'))

# Combustible: partida 26101
gas = [x for x in todo if x[2] == '26101']; tg = sum(x[4] for x in gas); tg25 = g25['26101'][1]; exige(tg == g26['26101'][1] and tg > tg25, 'combustible')
gas_dep = [(f'quien-{r}', ramos[r]['n'], v) for r, v in suma_por(lambda x: x[0]['id'], gas)]
gas_uni = suma_por(lambda x: (x[0]['id'], x[1]['id']), gas); r26 = next(v for q, _, v in real_concepto if q == '26'); c26 = sum(x[4] for x in todo if x[2][:2] == '26')
exige(r26[3] > r26[0] and r26[3] > c26, 'combustibles y lubricantes 2025'); seg_gas = sum(x[4] for x in gas if x[0]['id'] in ('05', '32')); patio = gas_uni[0]
exige(ramos[patio[0][0]]['u'][patio[0][1]]['o'].endswith('DIRECCIÓN DE SERVICIOS PÚBLICOS'), 'unidad con más combustible')
pagina('temas/combustible/index', titular=f'Para combustible hay {mill(tg)} en 2026', prueba=prueba(('el presupuesto por partida', PARTIDAS, '2')),
 datos=fichas((f'${float(tg) / HABITANTES:,.0f}', 'por habitante en 2026'), (f'${tg / gran * 100:.1f}', 'de cada 100 pesos del presupuesto municipal'), (f'+{(tg / tg25 - 1) * 100:.1f}%', f'frente al proyecto de 2025, que tenía {mill(tg25)}')),
 t_quien=f'{(gas_dep[0][2] + seg_gas) / tg * 100:.0f} de cada 100 pesos son para servicios urbanos y seguridad',
 r_quien=f'La {e(gas_dep[0][1])} tiene {mill(gas_dep[0][2])}. Casi todo, {mill(patio[1])}, está en la oficina administrativa de Servicios Públicos. Seguridad tiene {mill(seg_gas)}: una parte en su secretaría, que incluye a <a href="/dependencias/bomberos/">Bomberos</a>, y otra en el fondo federal FORTAMUN.',
 quien=primeras(gas_dep, 6, tg, f'las otras {len(gas_dep) - 6}'),
 t_real=f'En 2025, en combustible y lubricantes se gastaron {mill(r26[3] - r26[0])} más de lo aprobado', r_real=f'La Cuenta Pública no separa el combustible: lo suma con lubricantes y aditivos. Se aprobaron {mill(r26[0])} y se gastaron {mill(r26[3])}. Para 2026, esa misma suma es de {mill(c26)}, {mill(r26[3] - c26)} menos de lo que se gastó en 2025.',
 real=comparada([('Combustibles, lubricantes y aditivos, 2025', '', r26[0], r26[3])], 'Aprobado', 'Gastado'),
 parecidas=''.join(f'<li><span>{t}<small>{d}</small></span><span class="num">{mill(v)}</span></li>' for t, d, v in (('Combustibles', 'La partida 26101. Es la cifra de esta página.', tg), ('Combustibles, lubricantes y aditivos', 'Suma el combustible con aceites, grasas y anticongelantes.', c26), ('Materiales y suministros', 'Todo el capítulo 2000: también papelería, uniformes, asfalto y refacciones.', montos[3]))))
exige(CIEN[3][0] == '2', 'capítulo de materiales')

# Obra pública: cuánto del capítulo 6000 explica la lista de obras
obra6 = [x for x in todo if x[2][0] == '6']; t6 = sum(x[4] for x in obra6); lista6 = sum(D(o['monto']) for o in obras if o['partida'][0] == '6'); fism = sum(x[4] for x in obra6 if x[0]['id'] == '33'); dele = sum(x[4] for x in obra6 if x[0]['id'] == '12')
resto6 = t6 - lista6 - fism - dele; estudios3 = suma_obra(obras) - lista6; exige(resto6 > 0 and {x[0]['id'] for x in obra6} == {'06', '12', '33'}, 'obra pública')
en_lista = {(o['unidad'], o['partida']) for o in obras}; fuera6 = suma_por(lambda x: x[1]['id'], [x for x in obra6 if x[0]['id'] == '06' and (x[1]['id'], x[2]) not in en_lista]); exige(sum(v for _, v in fuera6) == resto6, 'obra sin lista')
por_del = {}
for o in obras: por_del.setdefault(lugar(o), []).append(o)
por_del = sorted(por_del.items(), key=lambda t: -suma_obra(t[1])); sin_del = suma_obra(dict(por_del)['Sin delegación indicada']); c6 = r25['6']
pagina('temas/obra-publica/index', titular=f'De {mill(t6)} para obra pública, la lista de obras explica {mill(lista6)}', prueba=prueba(('el presupuesto por tipo de gasto', OBJETO, '1'), ('el programa anual de obra', ANUAL, '2, 4, 5, 6 y 7'), que='estas cifras', ver='comprobarlas'),
 datos=fichas((f'${float(t6) / HABITANTES:,.0f}', 'por habitante en 2026'), (f'${t6 / gran * 100:.1f}', 'de cada 100 pesos del presupuesto municipal'), (f'${lista6 / t6 * 100:.0f}', 'de cada 100 pesos de obra pública están en la lista')),
 partes=renglones(sorted((('En la lista de obras', lista6), ('Fondo federal FISM, sin lista', fism), ('Otras oficinas de Desarrollo Territorial, sin lista', resto6), ('Delegaciones, sin lista', dele)), key=lambda t: -t[1]), t6),
 r_partes=f'El presupuesto da el total de cada oficina, pero solo algunas presentan una lista de obras. De los {mill(resto6)} de otras oficinas, {mill(fuera6[0][1])} son del departamento que rehabilita y da mantenimiento a las vialidades. Que no haya lista no significa que no se harán obras: significa que estos documentos no dicen cuáles.',
 r_estudios=f'La lista completa suma {mill(suma_obra(obras))} porque incluye {mill(estudios3)} de estudios que el presupuesto cuenta como servicios, no como obra.',
 t_del=f'{mill(sin_del)} de la lista no dicen en qué delegación se usarán', delegaciones=''.join(f'<li><span>{e(n)}<small>{len(l)} {"obra o estudio" if len(l) == 1 else "obras o estudios"}</small>{barra(suma_obra(l), suma_obra(por_del[0][1]))}</span><span class="num">{mdp(suma_obra(l))}</span></li>' for n, l in por_del),
 t_real=f'En 2025 se gastaron {mill(c6[3])}: {mill(abs(c6[3] - c6[0]))} {"más" if c6[3] > c6[0] else "menos"} de lo aprobado', real=comparada([('Obra pública, 2025', '', c6[0], c6[3])], 'Aprobado', 'Gastado'))

# Personal por dependencia: el comparativo de plazas trae una oficina por renglón y el ramo que le toca en 2026
plazas_dep = {}
for l in leer('2026_XII_ComparativodePlazas_2025-2026.txt'):
    if 'TOTALES' in l or not (m := re.search(r'([\d,]+|-) +([\d,]+|-) +(- *\d+|\d+|-)\s*$', l)): continue
    a, b, x = (0 if t == '-' else int(re.sub(r'[ ,]', '', t)) for t in m.groups()); exige(b - a == x, 'plazas: ' + l[:80])
    r = re.match(r' *(\d\d)(?: +(\d\d))? ', l); r = r[2] or r[1]; plazas_dep[r] = plazas_dep.get(r, 0) + b
exige(sum(plazas_dep.values()) == plazas[-1][2] and set(plazas_dep) <= set(ramos), 'plazas por dependencia')
pd = sorted(plazas_dep.items(), key=lambda t: -t[1]); N = plazas[-1][2]; per = [x for x in todo if x[2][0] == '1']; tp1 = sum(x[4] for x in per); per_dep = [(f'quien-{r}', ramos[r]['n'], v) for r, v in suma_por(lambda x: x[0]['id'], per)]
fila_p = lambda r, v: f'<li><span class="fila"><span>{nom_ramo(r)}</span><span class="pista" aria-hidden="true"><i style="width:{v / pd[0][1] * 100:.1f}%"></i></span><span class="num">{v:,} plazas</span><span class="num pct">{f"{v / N * 100:.1f}%" if v / N >= .0005 else "&lt;0.1%"}</span></span></li>'
seg_per = sum(x[4] for x in per if x[0]['id'] in ('05', '32')); ss = {c: sum(x[4] for x in per if x[2] == c) for c in ('14101', '14102')}; exige(pd[0][0] == '05' and per_dep[0][0] == 'quien-24' and {(x[0]['id'], x[1]['id']) for x in per if x[2] in ss} == {('24', '030')}, 'servicio médico y pensiones en Oficialía Mayor')
pagina('temas/personal-por-dependencia/index', titular=f'Seguridad tiene {pd[0][1]:,} de las {N:,} plazas del municipio', prueba=prueba(('el comparativo de plazas', PLAZAS, '1'), que='estas cifras', ver='comprobarlas'),
 datos=fichas((f'{pd[0][1] / N * 100:.0f}', 'de cada 100 plazas están en Seguridad'), (f'{plazas[5][2]:,}', 'plazas son de policía'), (f'{N / HABITANTES * 1000:.1f}', 'plazas municipales por cada 1,000 habitantes')),
 plazas='<ul class="filas">' + ''.join(fila_p(*x) for x in pd[:6]) + '</ul>' + ver(f'Ver las otras {len(pd) - 6}', '<ul class="filas">' + ''.join(fila_p(*x) for x in pd[6:]) + '</ul>'),
 t_pago=f'Seguridad suma {mill(seg_per)} de los {mill(tp1)} para personal', r_pago=f'En la lista aparece en dos renglones: la Secretaría de Seguridad y el fondo federal FORTAMUN. La Secretaría de Finanzas sale primero porque ahí está Oficialía Mayor, que concentra las aportaciones para servicio médico, {mill(ss["14101"])}, y para el fondo de pensiones, {mill(ss["14102"])}. Ninguna otra oficina tiene dinero en esas dos partidas.',
 pago=primeras(per_dep, 6, tp1, f'las otras {len(per_dep) - 6}'))

# Predial 2027, valores del suelo y tarifas: cada regla y cada precio enlaza a su página del Periódico Oficial
ref = lambda *p, doc=LI27: ' y '.join(f'<a href="{doc}#page={x}">página {x}</a>' for x in p)
Ref = lambda *p, doc=LI27: ref(*p, doc=doc).replace('página', 'Página', 1)  # Al inicio de una frase
lista = lambda l: ''.join(f'<li><span>{a}<small>{b}</small></span><span class="num">{c}</span></li>' for a, b, c in l)
pesos_uma = lambda v: f'${(D(v) * UMA).quantize(D("0.01")):,}'
pagina('temas/predial-2027/index', prueba=prueba(('la Ley de Ingresos 2027', LI27, '14 a 19'), ('el decreto de estímulos fiscales', LI27, '431 a 435'), que='estas reglas', ver='comprobarlas', fecha=REVISADO27),
 fechas=lista((('Si pagas en enero', f'En un solo pago. {Ref(19)}', '12% menos'), ('Si pagas en febrero', f'En un solo pago. {Ref(19)}', '10% menos'), ('Si pagas en marzo', f'En un solo pago. {Ref(19)}', '5% menos'), ('Si pagas por internet', f'En el portal del municipio, además de cualquier otro descuento. {Ref(19)}', '3% menos'))),
 tasas=lista((('Casa habitación', f'Una sola propiedad por persona. {Ref(433, 434)}', '2.46'), ('Casa de personas de 60 años o más, jubiladas, pensionadas o con discapacidad', f'Una sola casa por persona. {Ref(434)}', '0.84'), ('Casa habitación multifamiliar', f'Una sola propiedad por persona. {Ref(433, 434)}', '3.50'), ('Las demás propiedades', f'Es la tasa general. {Ref(15)}', '4.29'))),
 extra=f'La ley agrega un cobro para los predios urbanos destinados al uso industrial, de 4.10 al millar, y para los baldíos, rústicos y suburbanos, de 3.70 al millar ({ref(16)}). Los baldíos que se usan como estacionamiento de un comercio no lo pagan, si una inspección lo confirma.',
 minimo=f'El predial no puede ser menor a 3.99 veces la UMA ({ref(17)}). Con la UMA de 2026, {pesos_uma("1")} diarios según el <a href="https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/uma/uma2026.pdf">INEGI</a>, son {pesos_uma("3.99")}. El INEGI actualiza la UMA cada año.')
def nombre_zona(s):
    def uno(i, w):
        a = re.sub(r'^\W+|\W+$', '', w)
        if re.fullmatch(r'[IVX]+|(?:[A-ZÑ]\.)+[A-ZÑ]?|LC|UABC|INFONAVIT|[A-Z]-?\d+|[A-Z]', a) and not (a == 'Y' or a == 'A'): return w
        if a.lower() in MINUS and i: return w.lower()
        return re.sub(r'[^\W\d_]+', lambda m: m[0] if m[0].islower() else m[0][:1] + m[0][1:].lower(), w) if not re.match(r'\W*\d', w) else w.lower()
    return ' '.join(uno(i, w) for i, w in enumerate(s.split()))
comunes = [k for k in z27 if k in z26]; fuertes = sorted((k for k in comunes if cambio(k) > 5), key=lambda k: -cambio(k)); parejas = len(comunes) - len(fuertes)
exige(all(3.4 < cambio(k) < 4.6 for k in comunes if k not in fuertes) and len(fuertes) == 12 and len(z27) - len(comunes) == 3, 'cambios en los valores del suelo')
pesos2 = lambda v: f'${v:,.0f}'
exige(all(v[1] == int(v[1]) for v in [*z26.values(), *z27.values()]), 'valores del suelo con centavos')
def fila_z(k):
    n, v, p = z27[k]; a = z26.get(k); hoja_z = lambda doc, x, año: f'<small><a href="{doc}#page={x}" aria-label="Página {x} del documento de {año}">pág. {x}</a></small>'
    return f'<tr><th scope="row">{e(nombre_zona(n))}<small>Zona {k[0]}</small></th><td class="num">{pesos2(a[1]) + hoja_z(LI26, a[2], 2026) if a else "–"}</td><td class="num">{pesos2(v)}{hoja_z(LI27, p, 2027)}</td><td class="num">{f"+{cambio(k):.1f}%" if a else "Nueva"}</td></tr>'
pagina('temas/valores-catastrales/index', titular=f'{parejas} de {len(z27)} zonas suben cerca de 4% en 2027', prueba=prueba(('la tabla de valores 2026', LI26, '322 a 347 y 391'), ('la de 2027', LI27, '333 a 356 y 397'), que='estos valores', ver='comprobarlos', fecha=REVISADO27),
 datos=fichas((f'{len(z27)}', 'zonas con valor para 2027'), (f'{len(fuertes)}', f'zonas suben más: entre {cambio(fuertes[-1]):.0f}% y {cambio(fuertes[0]):.0f}%'), ('0', 'zonas bajan de valor')),
 fuertes=comparada([(e(nombre_zona(z27[k][0])), f'Sube {cambio(k):.1f}%. Zona {k[0]}. {Ref(z26[k][2], doc=LI26)} de 2026 y {ref(z27[k][2])} de 2027', z26[k][1], z27[k][1]) for k in fuertes], 'En 2026', 'En 2027'),
 nuevas=f'Tres claves no tienen valor de 2026 para comparar: {", ".join(e(nombre_zona(z27[k][0])) + " (" + k[0] + ")" for k in z27 if k not in z26)}. En 2026, Madero era una sola zona, la 3065, con un valor de {pesos2(z26[("3065", 0)][1])} ({ref(z26[("3065", 0)][2], doc=LI26)}). En 2027 se divide en dos.',
 tabla='<thead><tr>' + th('Colonia o zona') + th('2026') + th('2027') + th('Cambio') + '</tr></thead><tbody id="zonas">' + ''.join(fila_z(k) for k in sorted(z27, key=lambda k: unicodedata.normalize('NFD', z27[k][0]))) + '</tbody>')
exige(min(map(cambio, comunes)) > 0, 'ninguna zona baja')
temas_t = {}
for x in tarifas: temas_t.setdefault(x['tema'], []).append(x)
pagina('temas/tarifas-2027/index', prueba=prueba(('la Ley de Ingresos 2027', LI27, '33 a 39, 64 a 69, 82, 84, 193 y 314'), que='estas tarifas', ver='comprobarlas', fecha=REVISADO27),
 uma=f'La ley fija los precios en veces la UMA, una medida oficial que el INEGI actualiza cada año. Los pesos que mostramos usan la de 2026: {pesos_uma("1")} diarios, vigente desde el 1 de febrero de 2026 (<a href="https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/uma/uma2026.pdf">comunicado del INEGI, página 1</a>). Cuando cambie la UMA, cambiarán los pesos.',
 tarifas=''.join(f'<h3 class="sub">{e(t)}</h3><ul class="lista">' + ''.join(f'<li><span>{e(x["servicio"])}<small>{e(x["nota"]) + ". " if x["nota"] else ""}{Ref(x["pagina"])}</small></span><span class="num">' + ('Sin costo' if x['veces_uma'] == '0' else f'{pesos_uma(x["veces_uma"])}<small>{x["veces_uma"]} veces la UMA</small>') + '</span></li>' for x in l) + '</ul>' for t, l in temas_t.items()),
 exentos=f'<li>En el registro civil, las personas pensionadas o jubiladas, sus esposos, viudos e hijos, y los menores de edad pagan la mitad por documentos a su nombre. Deben comprobarlo con una identificación o un documento de una institución pública ({ref(40)}).</li><li>También en el registro civil, no pagan las personas adultas mayores, con discapacidad, migrantes, indígenas, de escasos recursos o en situación de calle, ni las madres solteras. Deben solicitarlo y cumplir los requisitos ({ref(40, 41)}).</li><li>La constancia de residencia no tiene costo para personas adultas mayores o con discapacidad que lo acrediten ({ref(195)}).</li>')

# Cifras redactadas a mano en las páginas: si los datos cambian y el texto no, se detiene
suma = lambda f: sum(x[4] for x in todo if f(x))
seg = suma(lambda x: x[0]['id'] in ('05', '32')); mayor_partida = max({x[2] for x in todo}, key=lambda c: g26[c][1])
exige(g26[mayor_partida][0] == 'Otras prestaciones', 'partida más grande')
exige({x[2] for x in todo if x[2][0] == '9'} == {'94101'}, 'deuda: solo gastos asociados')
a_mano = {
 'index': [mill(seg), f'{seg / gran * 100:.1f}% del total', mill(suma(lambda x: x[0]['id'] in ('32', '33'))), mill(suma(lambda x: x[2][:2] == '32')), mill(sum(v for c, (_, v) in g25.items() if c[:2] == '32')),
  mill(g26[mayor_partida][1]), mill(suma(lambda x: x[0]['id'] == '16')), f"{len(ramos['16']['u'])} organismos", mill(suma(lambda x: x[2][0] == '9')), mill(hist[2024]['c']['9']),
  mill(hist[2025]['t']), mill(T25[3]), f'${gran:,.0f}', f'{HABITANTES:,}', f'{len(obras)} obras y estudios, y {len(contratos)} contratos', f'{plazas[-1][2]:,} plazas', mill(total27)],
 'explorar': [f'{n:,} renglones de {sum(len(r["u"]) for r in ramos.values())} unidades'],
 'obras': [f'{len(obras)} obras y estudios', mill(suma(lambda x: x[0]['id'] == '33')), mill(sum(D(c['monto_iva_incluido']) for c in contratos)), mdp(CITAS['camaras']), mdp(CITAS['obra_plurianual'])],
 'personal': [mill(suma(lambda x: x[2] == '47101')), f'{plazas[-1][2]:,} plazas para 2026, {plazas[-1][2] - plazas[-1][1]} más que en 2025', mill(montos[0]), f'{pesos[0]} de cada 100'],
 'gasto-real': [mill(CITAS['por_pagar']), mill(CITAS['proveedores']), mill(CITAS['guia25']), mill(real_dep[2025]['32'][3]), mill(next(u[3] for u in real_uni if 'para seguridad pública' in u[1])), mill(real_dep[2025]['05'][3]), mill(real_dep[2024]['03'][3]), mill(T25[3] - T25[4]), mill(real_anual[2024]['9'][3]), mill(real_anual[2024]['T'][3] - real_anual[2024]['9'][3])],
 'ingresos': [mill(monto_ing['82']), mill(suma(lambda x: x[0]['id'] in ('32', '33'))), mill(monto27['7']), mill(CITAS['ingresos27']), mill(CITAS['ingresos27'] - total27)],
 'como-funciona': [f"{sum(1 for _ in open(R/'fuentes/cotejo_unidades_2021_2023_2024.csv')) - 4:,} renglones", mill(CITAS['guia25']), mill(T25[3] - CITAS['guia25']), mill(T25[3]), f'{n:,} renglones', f'{plazas[-1][2]:,} plazas'], 'datos': [f'{n:,} renglones']}
for p, textos in a_mano.items():
    # Las marcas generadas se quitan: solo interesa lo que alguien escribió
    s = re.sub(r'<!--([\w-]+)-->.*?<!--/\1-->', '', (R/'public'/(p + '.html')).read_text(encoding='utf-8'), flags=re.S)
    for t in textos: exige(t in s, f'{p}.html debería decir “{t}”')
print(f'OK: {len(contratos)} contratos, Acta 32 y {sum(map(len, a_mano.values()))} cifras escritas a mano')
