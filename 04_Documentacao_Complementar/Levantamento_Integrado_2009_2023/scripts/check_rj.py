import json, re, sys, logging, warnings
logging.disable(logging.CRITICAL); warnings.filterwarnings("ignore")
import pypdf
exp = {}
for l in open('rj_reinc.tsv'):
    p=l.rstrip('\n').split('\t'); exp[p[0]]=p[3]
res = json.load(open('rj_reinc_result.json'))+json.load(open('rj_batch3_result.json'))+json.load(open('rj_pre2009_result.json'))
out={}
for r in res:
    if not r.get('saida'): continue
    t = " ".join(pg.extract_text() or "" for pg in pypdf.PdfReader(r['saida']).pages)
    t = re.sub(r"-\s*\n\s*", "", t); t=re.sub(r"\s+"," ",t)
    caps = re.findall(r"\b(?:DISPÕE|ESTABELECE|ALTERA|REGULAMENTA|INSTITUI|DISCIPLINA|AUTORIZA|OBRIGA|FIXA|APROVA)\b[A-ZÀ-Ú0-9 ,º°\-\.\/]{10,160}", t)
    out[r['numero']]=caps
    print(r['numero'], '|', exp.get(r['numero'],'')[:40], '||', ' / '.join(c[:80] for c in caps[:4]))
json.dump(out, open('rj_caps.json','w'), ensure_ascii=False)
