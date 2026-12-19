#!/usr/bin/env python3
"""Localiza um decreto estadual nas edições do DOERJ e recorta as páginas do ato.

Uso: locate_decree.py NUMERO YYYYMMDD_inicio DIAS SAIDA.pdf
Procura o cabeçalho "DECRETO Nº <número>" nas edições da Parte I a partir da data,
pelo número de dias indicado; recorta da página do cabeçalho até a página com o
primeiro marcador "Id:" posterior (fim do ato no DOERJ). Imprime JSON com o resultado.
"""
import datetime, json, re, subprocess, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import doerj
from pypdf import PdfReader, PdfWriter


def pages_text(pdf):
    out = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True).stdout.decode("utf-8", "replace")
    return out.split("\f")


def find(num, start, days, out_pdf, kind="DECRETO", exigir_data=True, num_impresso=None):
    n = (num_impresso or num).replace(".", "")
    k = r"\s?".join(kind)
    numpat = re.escape(num_impresso) if num_impresso else (n[:-3] + r"\.?\s?" + n[-3:])
    pat = re.compile(r"\*?\s*" + k + r"\s+N[º°o\.\s]*\s*" + numpat + r"(?!\d)", re.I)
    d0 = datetime.date(int(start[:4]), int(start[4:6]), int(start[6:]))
    for k in range(days):
        d = (d0 + datetime.timedelta(days=k)).strftime("%Y%m%d")
        meta = doerj.fetch(d)
        for ed in meta["editions"]:
            if "pdf" not in ed:
                continue
            pg = pages_text(ed["pdf"])
            for i, t in enumerate(pg):
                m = pat.search(t)
                if not m:
                    continue
                # Ignora citações: o cabeçalho deve ser seguido de "DE <dia>" próximo
                tail = t[m.end():m.end() + 60]
                if exigir_data and not re.match(r"\s*,?\s*(?:DE\s+)?\d{1,2}\s+DE\s", tail, re.I) and not re.match(r"\s*,?\s*DE\s+\d", tail, re.I):
                    continue
                star = t[max(0, m.start() - 3):m.start() + 1].strip().startswith("*")
                # fim do ato: primeira ocorrência de "Id:" depois do cabeçalho
                end = None
                for j in range(i, min(i + 40, len(pg))):
                    seg = pg[j][m.end():] if j == i else pg[j]
                    if re.search(r"\bId:\s*\d+", seg):
                        end = j
                        break
                if end is None:
                    end = i
                r = PdfReader(ed["pdf"])
                w = PdfWriter()
                for j in range(i, end + 1):
                    w.add_page(r.pages[j])
                os.makedirs(os.path.dirname(out_pdf), exist_ok=True)
                with open(out_pdf, "wb") as f:
                    w.write(f)
                header = re.sub(r"\s+", " ", t[m.start():m.start() + 600])
                return {"numero": num, "data_edicao": d, "edicao": ed["name"], "edicao_url": ed["url"],
                        "lista_url": meta["list_url"], "pdf_edicao_sha256": ed["sha256"],
                        "paginas": f"{i + 1}-{end + 1}" if end > i else str(i + 1), "republicacao": star,
                        "saida": out_pdf, "cabecalho": header}
    return {"numero": num, "erro": f"não localizado de {start} em {days} dias"}


if __name__ == "__main__":
    print(json.dumps(find(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]), ensure_ascii=False))
