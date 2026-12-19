#!/usr/bin/env python3
"""Baixa (com cache) as edições da Parte I do DOERJ das datas apontadas pela busca temática, para extração das matérias."""
import json, sys
sys.path.insert(0, "/home/user/tools")
import doerj
for line in open(sys.argv[1]):
    d = line.strip()
    if not d: continue
    try:
        m = doerj.fetch(d)
        print(d, len(m["editions"]), flush=True)
    except Exception as e:
        print(d, "ERRO", str(e)[:100], flush=True)
