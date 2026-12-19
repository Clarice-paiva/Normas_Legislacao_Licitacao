"""Extrai número, data e ementa das resoluções e portarias da PGE-RJ baixadas do portal (minutas-padrão)."""
import json, re, subprocess, collections, sys
cat = json.load(open(sys.argv[1]))
MES = {'JANEIRO': 1, 'FEVEREIRO': 2, 'MARÇO': 3, 'MARCO': 3, 'ABRIL': 4, 'MAIO': 5, 'JUNHO': 6, 'JULHO': 7, 'AGOSTO': 8, 'SETEMBRO': 9, 'OUTUBRO': 10, 'NOVEMBRO': 11, 'DEZEMBRO': 12}
HDR = re.compile(r'((RESOLU[ÇC][ÃA]O(?: CONJUNTA)?|PORTARIA)\s+[A-Z/\-0-9 ]{0,30}?N[º°o\.]*\s*([\d\.]+)\s*(?:[/\-]\s*\d{4})?[,\s]*(?:DE\s+)?(\d{1,2})[º°]?\s+DE\s+([A-ZÇ]+)\s+DE\s+(\d{4}))', re.I)
out = []
for c in cat:
    if c['ext'] != 'pdf':
        continue
    t = subprocess.run(['pdftotext', '-l', '2', c['path'], '-'], capture_output=True).stdout.decode('utf-8', 'replace')
    f = re.sub(r'\s+', ' ', t)
    r = {'path': c['path'], 'sha': c['sha'], 'chars': len(f.strip())}
    # número pelo nome do arquivo, quando houver; o cabeçalho procurado no texto deve ter esse número
    # (o primeiro "Resolução ... nº" do texto pode ser uma citação, p. ex. em considerandos)
    b = c['path'].split('/')[-1]
    nb = re.search(r'(?i)RES[^\d]{0,20}?(\d\.?\s?\d{3})(?!\d)', b) or re.search(r'(?i)Portaria[^0-9]*?(\d{1,3})(?!\d)', b)
    m = None
    for mm in HDR.finditer(f):
        if MES.get(mm.group(5).upper()) and (not nb or mm.group(3).replace('.', '') == re.sub(r'[\s.]', '', nb.group(1)).lstrip('0')):
            m = mm
            break
    if nb:
        r['num_arquivo'] = re.sub(r'[\s.]', '', nb.group(1)).lstrip('0')
    if m:
        r.update(hdr=m.group(1)[:140], tipo='Portaria' if m.group(2).upper().startswith('PORT') else 'Resolução', num=m.group(3).replace('.', '').strip('.'),
                 data=f"{int(m.group(4)):02d}/{MES[m.group(5).upper()]:02d}/{m.group(6)}", ano=m.group(6), ementa=f[m.end():m.end() + 500].strip(' .'), fonte_data='texto')
    if not r.get('num') and nb and not b.lower().startswith('portaria'):
        d = re.search(r'(\d{1,2})[._\- ]+(\d{1,2})[._\- ]+(\d{2,4})(?!\d)', b[nb.end():])
        if d:
            a = d.group(3) if len(d.group(3)) == 4 else ('20' + d.group(3) if int(d.group(3)) < 50 else '19' + d.group(3))
            r.update(tipo='Resolução', num=r['num_arquivo'], data=f"{int(d.group(1)):02d}/{int(d.group(2)):02d}/{a}", ano=a, ementa='', fonte_data='nome do arquivo')
    out.append(r)
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, indent=0)
print(len(out), 'com cabeçalho', sum(1 for r in out if r.get('num')), 'sem texto', sum(1 for r in out if r['chars'] < 50))
print(sorted(collections.Counter(r.get('ano', '?') for r in out).items()))
