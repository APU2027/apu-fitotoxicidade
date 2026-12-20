"""Gera proposta informativa de 24 mensagens da biblioteca V3, sem assinatura.
Uso: python scripts/selecionar_biblioteca_v3.py --cultura soja --ciclo 0 --version 9
Saida exclusivamente stdout: nao edita arquivo de producao, nao assina e nao publica.
"""
import argparse
import hashlib
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parents[1] / "data" / "biblioteca_conhecimento_v3_595.json"
FIXED = ("F14", "V8-06", "V8-07", "V8-10", "V8-11", "V8-12", "V8-20", "V8-22")
CULTURAS = ("soja", "milho", "feijão", "aveia")

def compatible(r):
    if type(r.get("topic")) is not int or not 0 <= r["topic"] <= 5:
        return False
    for field, limit in (("source", 19), ("a", 26), ("b", 26)):
        val = r.get(field)
        if not isinstance(val, str) or not 0 < len(val) <= limit:
            return False
        if any(not 32 <= ord(ch) <= 126 or ch in "|<>" for ch in val):
            return False
    return True

def select(doc, culture, cycle, version):
    if culture not in CULTURAS or type(cycle) is not int or cycle < 0 or not 9 <= version <= 999999999:
        raise ValueError("cultura, ciclo ou versao invalida")
    rules = doc["regras"]
    if len(rules) != 595 or len({r["id"] for r in rules}) != 595 or not all(map(compatible, rules)):
        raise ValueError("biblioteca invalida")
    index = {r["id"]: r for r in rules}
    chosen = [index[i] for i in FIXED]
    seen = {r["id"] for r in chosen}
    bygroup = {}
    for r in rules:
        if r["id"] in seen or r.get("status") == "publicada_v8":
            continue
        flags = r.get("cultura", "").split("/")
        if culture not in flags and "geral" not in flags:
            continue
        group = r.get("grupo", r.get("assunto", r["id"]))
        bygroup.setdefault(group, []).append(r)
    def key(g):
        return hashlib.sha256(f"{culture}|{cycle}|{g}".encode()).digest()
    # Prioriza rotacao de grupos e nao apresenta duas mensagens do mesmo grupo
    # na primeira passagem. Seleciona ao menos uma nota de clima quando disponivel.
    items = []
    for group, rs in sorted(bygroup.items(), key=lambda kv: key(kv[0])):
        rs = sorted(rs, key=lambda r: r["id"])
        items.append(rs[cycle % len(rs)])
    weather = next((r for r in items if r["topic"] == 1), None)
    if weather:
        chosen.append(weather)
        items.remove(weather)
    specific = [r for r in items if culture in r.get("cultura", "").split("/")]
    if culture == "soja":
        # Alterna aproximadamente metade dos grupos especificos com o modulo
        # historico Doc13. Nao transforma seu conteudo em recomendacao de uso.
        doc13 = [r for r in specific if r["id"].startswith("DOC13-")]
        others = [r for r in specific if not r["id"].startswith("DOC13-")]
        merged = []
        for j in range(max(len(doc13), len(others))):
            if j < len(doc13): merged.append(doc13[j])
            if j < len(others): merged.append(others[j])
        specific = merged
    general = [r for r in items if r not in specific]
    # Distingue os lembretes especificos da cultura dos gerais.
    # Reserva espaco para ate quatro grupos gerais quando disponiveis.
    slots = 24 - len(chosen)
    n_general = min(4, len(general), slots)
    a = specific[:slots - n_general]
    b = general[:slots - len(a)]
    chosen.extend(a + b)
    if len(chosen) < 24:
        for row in items:
            if row not in chosen:
                chosen.append(row)
                if len(chosen) == 24:
                    break
    if len(chosen) != 24 or len({r["id"] for r in chosen}) != 24:
        raise ValueError("nao foi possivel selecionar 24 regras distintas")
    body = f"APUFIT1|{version}\n" + "".join(f"{r['topic']}|{r['source']}|{r['a']}|{r['b']}\n" for r in chosen)
    size = len(body.encode("ascii"))
    if size > 3072:
        raise ValueError("corpo excede firmware")
    return {
        "version":version, "cultura_selecionada":culture, "ciclo":cycle,
        "technical_review":{"status":"pending","note":"Proposta informativa para avaliacao; sem assinatura digital ou aprovacao tecnica; nao publicar automaticamente."},
        "validation":{"count":len(chosen),"body_bytes_ascii":size,"max_body_bytes":3072,"assinatura":"ausente"},
        "rules":[{k:r[k] for k in ("id","topic","source","a","b","reference","scope")} for r in chosen]
    }

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cultura", choices=CULTURAS, required=True)
    p.add_argument("--ciclo", type=int, default=0)
    p.add_argument("--version", type=int, required=True)
    args = p.parse_args()
    print(json.dumps(select(json.loads(BASE.read_text(encoding="utf-8")), args.cultura, args.ciclo, args.version), ensure_ascii=False, indent=2))
