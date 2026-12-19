#!/usr/bin/env python3
"""Seleção documentada dos atos do catálogo gov.br/compras (<=2023): inclusão (eixo, área) ou exclusão (justificativa)."""
import json, sys
L, E = "licitacao", "execucao"
INC = {
 # Portarias
 1:("C",E),56:("C",E),7:("C",E),49:("C",E),50:("C",E),48:("C;D",E),46:("C",E),
 3:("A",L),6:("A",L),58:("A",L),10:("A;E",L),12:("A;E",L),20:("A;E",L),21:("A;E",L),28:("A;E",L),38:("A",L),
 15:("A;E",L),22:("A;D",L),23:("B",L),30:("A",L),31:("A",L),33:("A",L),32:("A;E",L),34:("D",L),37:("D",L),
 51:("D",L),182:("D",L),188:("D",L),140:("D",L),130:("D",L),
 61:("A;B",L),63:("A;B",L),66:("A;B",L),67:("A;B",L),69:("A;B",L),72:("A;B",L),73:("A;B",L),
 71:("A;B",L),78:("A;B",L),74:("B",L),133:("A",L),121:("A",L),57:("A;E",L),
 85:("A;B",L),86:("A;B",L),119:("A;B",L),120:("A;B",L),132:("A;B",L),134:("A;B",L),157:("A;B",L),159:("A;B",L),
 173:("A;B",L),174:("A;B",L),59:("C",E),64:("C",E),65:("C",E),
 # Instruções normativas
 200:("D",L),201:("A",L),202:("C",E),203:("A",L),204:("A",L),205:("A",L),206:("A",L),207:("A",L),208:("A",L),
 209:("A",L),210:("A;E",L),211:("A",L),212:("C",E),213:("A",L),214:("A",L),215:("B;E",L),216:("A;E",L),
 217:("A",L),218:("A",L),219:("A",L),220:("A",L),221:("C",E),222:("B",L),223:("C",E),224:("D",L),225:("A;E",L),
 226:("A",L),227:("C",E),228:("A",L),229:("A",L),230:("D",L),231:("A;B",L),232:("A",L),233:("A;E",L),
 235:("A;E",L),236:("D",L),237:("A;D",L),238:("A;D",L),239:("A",L),240:("A",L),242:("A;B",L),243:("B",L),
 244:("A",L),246:("D",L),247:("A",L),249:("A;B",L),250:("C",E),251:("A",L),252:("A",L),253:("A",L),254:("A",L),
 255:("A;E",L),256:("A;C",L),257:("D",L),258:("A",L),266:("B",L),267:("A",L),268:("C",E),269:("B;E",L),
 270:("C",E),271:("D",L),272:("A",L),273:("A",L),274:("D",L),275:("A",L),276:("B",L),277:("A",L),278:("A",L),
 279:("A",L),280:("A;D",L),281:("A;B",L),282:("A;B",L),283:("A",L),284:("A",L),285:("A;B",L),286:("A;D",L),
 287:("A;B",L),288:("A;B",L),289:("A;D",L),290:("A;D",L),291:("A;D",L),292:("A",L),293:("A;B",L),294:("A;B",L),
 295:("A;D",L),296:("A",L),297:("D",L),298:("A;B",L),299:("A;B",L),300:("A;B",L),301:("A",L),302:("A;B",L),
 304:("C",E),307:("D",L),308:("D",L),312:("B",L),313:("A",L),314:("A",L),316:("A",L),317:("A",L),322:("D",L),
 # Orientações normativas e resolução
 29:("D",L),75:("C",E),76:("A",L),
 324:("A",L),325:("A;D",L),326:("A",L),327:("A",L),328:("A",L),329:("A",L),330:("A",L),331:("A;E",L),
}
OVR = {
 4:"Ato de designação de membros de colegiado (Comitê Gestor da Rede Nacional de Contratações Públicas), sem conteúdo normativo sobre contratações.",
 13:"Ato de designação de membros de colegiado (Comitê Gestor da Rede Nacional de Contratações Públicas), sem conteúdo normativo sobre contratações.",
 35:"Suspende a Portaria 555/2014 (centralização da compra de passagens aéreas): regime específico de passagens, fora do recorte material.",
 44:"Centralização da compra de passagens aéreas na Central de Compras: regime específico de passagens, fora do recorte material.",
 47:"Apenas revoga a Portaria MP 265/2001 (matéria não identificada no texto); sem conteúdo normativo próprio sobre o ciclo da despesa.",
 18:"Coleta seletiva/resíduos (Projeto Esplanada Sustentável): gestão ambiental sem regra de contratação.",
 198:"Número Único de Protocolo (NUP): gestão documental, fora do ciclo.",
 199:"Valores-limite para alienação de bens (Decreto 99.658/1990): gestão patrimonial, fora do ciclo.",
 260:"Apenas revoga a IN MARE 8/1996 (telefonia): sem conteúdo normativo sobre o ciclo da despesa.",
 262:"Racionalização do uso de material (gestão de almoxarifado/material, 1988), sem regra de contratação ou pagamento.",
 264:"Conceito de material permanente para fins patrimoniais (1983): gestão patrimonial.",
 265:"Versão comentada da IN SEGES/ME 73/2022 (material de orientação do portal, duplicata do ato já incorporado no item 213).",
}
def excl(i, x):
    if i in OVR: return OVR[i]
    t = (x["title"] + " " + (x.get("description") or "")).lower()
    if "valores limites" in t or "valores limite" in t:
        return "Valores-limite de serviços continuados para outras unidades da federação (sem aplicação ao RJ); somente os atos gerais e os relativos ao RJ foram incorporados."
    if "252" in t and "anexo" in t or i == 36:
        return "Portaria 252/2017 e alterações tratam da gratificação GSISTE (matéria de pessoal), não de contratações ou execução da despesa."
    if any(k in t for k in ["protocolo", "número único", "nup", "sei", "comunicações administrativas", "tramita", "unidades protocolizadoras"]):
        return "Gestão documental/protocolo, fora do ciclo contratação–execução–pagamento."
    if any(k in t for k in ["energia", "água", "papel", "reciclagem"]):
        return "Gestão de consumo/sustentabilidade sem regra de contratação ou execução da despesa."
    if any(k in t for k in ["veícul", "passage", "bagage", "bilhetes"]):
        return "Regime específico de veículos oficiais/passagens/bagagens, fora do recorte material do ciclo geral (objeto específico)."
    if any(k in t for k in ["designa", "membros", "pessoal", "regimento", "comitê gestor"]) and i not in INC:
        return "Ato de designação de pessoal ou de composição de colegiado, sem conteúdo normativo sobre contratações."
    if any(k in t for k in ["patrimon", "siads", "bens móveis", "alienação", "material permanente", "edifícios públicos"]):
        return "Gestão patrimonial/alienação ou normas técnicas de obras, fora do ciclo planejamento–contratação–pagamento."
    if any(k in t for k in ["dirigentes", "redimensionamento", "atos normativos e ordinatórios", "enquadramento"]):
        return "Organização administrativa interna/técnica legislativa, sem regra de contratação ou execução da despesa."
    if "revogad" in t and any(y in t for y in ["1994", "1995", "1996", "1997", "1999", "2001", "2007"]) :
        return "Ato revogado antes de 01/01/2009 (vigência sem interseção com o período)."
    return "Fora do recorte material (sem regra sobre planejamento, licitação, contrato, execução orçamentária/financeira, sistemas ou controle)."
if __name__ == "__main__":
    d = json.load(open(sys.argv[1]))
    out = []
    for i, x in enumerate(d):
        if i in INC:
            out.append({"idx": i, "decisao": "incluir", "eixo": INC[i][0], "area": INC[i][1], **{k: x[k] for k in ("section","url","title","year","file","sha256","accessed")}, "ementa": x.get("description")})
        else:
            out.append({"idx": i, "decisao": "excluir", "justificativa": excl(i, x), **{k: x[k] for k in ("section","url","title","year","accessed")}})
    json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
    import collections
    print(collections.Counter(o["decisao"] for o in out))
    for o in out:
        if o["decisao"] == "excluir" and "valores" not in o["justificativa"]:
            print(o["idx"], o["title"][:60], "|", o["justificativa"][:60])
