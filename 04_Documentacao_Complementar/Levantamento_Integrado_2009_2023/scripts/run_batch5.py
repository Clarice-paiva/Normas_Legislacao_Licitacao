#!/usr/bin/env python3
"""Localiza atos infralegais estaduais (resoluções) no DOERJ. TSV: tipo<TAB>numero<TAB>ano<TAB>inicio<TAB>dias<TAB>nome_saida<TAB>descricao"""
import json, sys
sys.path.insert(0, "/home/user/tools")
from locate_decree import find
out = []
for line in open(sys.argv[1]):
    if not line.strip(): continue
    kind, num, ano, start, days, nome, desc = line.rstrip("\n").split("\t")
    r = find(num, start, int(days), f"/home/user/work/rj_pdfs/{nome}", kind=kind)
    r.update(descricao=desc, especie=kind, ano=ano)
    out.append(r)
    print(json.dumps(r, ensure_ascii=False)[:250], flush=True)
    json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
