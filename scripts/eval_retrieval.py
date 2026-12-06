"""Évaluation de la recherche (sans LLM pour la réponse) : quelle configuration retrouve
les bons passages, et à quel rang ?

Usage :
    python scripts/eval_retrieval.py                       # questions de référence
    python scripts/eval_retrieval.py --dataset data/reranker/test.jsonl   # jeu de test L2.3

Pertinence :
- questions de référence : un passage est pertinent s'il vient de la bonne page du bon
  document (champ « source » du YAML, ex. « p.29 », « p.30-31 ») ;
- jeu de test : le passage positif annoté (element_id).
Métriques : Recall@5, MRR@10, nDCG@5. Écrit reports/eval_recherche_<date>.md.
"""
import argparse
import json
import math
import re
import time
from datetime import datetime
from pathlib import Path

import yaml

from maintidoc.config import PROJECT_ROOT

SETS = {  # fichier de questions -> document
    "tests/questions_reference.yaml": "attention_is_all_you_need",
    "tests/questions_pompe.yaml": "pentair_pompe_centrifuge_F00637",
    "tests/questions_compresseur.yaml": "gardner_denver_compresseur_K75-100B",
}


def keep(it: dict) -> bool:
    """Décision humaine (verified) d'abord, sinon vérification automatique (check_dataset.py)."""
    if it.get("verified") is not None:
        return it["verified"]
    c = it.get("auto_check")
    return c is None or (c["question_ok"] and c["positive"])


def pages(source: str) -> set[int]:
    out = set()
    for a, b in re.findall(r"p\.\s*(\d+)(?:\s*-\s*(\d+))?", source):
        out |= set(range(int(a), int(b or a) + 1))
    return out


def load_questions(dataset: str | None) -> list[dict]:
    """[{question, doc, relevant(meta) -> bool}]"""
    items = []
    if dataset:
        for line in Path(dataset).read_text(encoding="utf-8").splitlines():
            ex = json.loads(line)
            if not keep(ex):                         # exclu à la vérification (humaine ou auto)
                continue
            pos = ex["positive_id"]
            items.append({"id": ex.get("id", ""), "question": ex["question"], "doc": ex["doc_name"],
                          "is_rel": lambda m, pos=pos, d=ex["doc_name"]:
                              m.get("doc_name") == d and m.get("element_id") == pos})
        return items
    for f, doc in SETS.items():
        for q in yaml.safe_load((PROJECT_ROOT / f).read_text(encoding="utf-8")):
            pg = pages(str(q.get("source", "")))
            if pg:                                   # questions sans page (refus, hors sujet) ignorées
                items.append({"id": q["id"], "question": q["question"], "doc": doc,
                              "is_rel": lambda m, pg=pg, d=doc:
                                  m.get("doc_name") == d and int(m.get("page") or 0) in pg})
    return items


def metrics(rels: list[bool]) -> dict:
    r5 = 1.0 if any(rels[:5]) else 0.0
    mrr = next((1 / (i + 1) for i, r in enumerate(rels[:10]) if r), 0.0)
    dcg = sum(1 / math.log2(i + 2) for i, r in enumerate(rels[:5]) if r)
    ideal = sum(1 / math.log2(i + 2) for i in range(min(5, max(1, sum(rels)))))
    return {"recall@5": r5, "mrr@10": mrr, "ndcg@5": dcg / ideal if ideal else 0.0}


def configs(reranker_paths: list[str]):
    from sentence_transformers import CrossEncoder
    from maintidoc.config import RERANKER_BASE
    from maintidoc.retrieval.hybrid import hybrid_search
    from maintidoc.retrieval.search import search_text
    base = CrossEncoder(RERANKER_BASE, device="cpu", max_length=512)
    out = {
        "A. BGE-M3 seul (V1)": lambda q, d: search_text(q, k=10, doc_names=[d]),
        "B. Fusion RRF, sans reranker": lambda q, d: hybrid_search(q, k=10, doc_names=[d],
                                                                    use_reranker=False),
        "C. Fusion RRF + reranker d'origine": lambda q, d: hybrid_search(q, k=10, doc_names=[d],
                                                                          reranker_model=base),
    }
    for path in reranker_paths:                      # reranker(s) affiné(s), étape L2.4
        model = CrossEncoder(path, device="cpu", max_length=512)
        out[f"D. Fusion RRF + reranker adapté ({Path(path).name})"] = \
            lambda q, d, m=model: hybrid_search(q, k=10, doc_names=[d], reranker_model=m)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", help="jeu JSONL (question, positive_id, doc_name)")
    ap.add_argument("--reranker", nargs="*", default=[], help="chemin(s) de reranker affiné")
    args = ap.parse_args()
    items = load_questions(args.dataset)
    rows, detail = [], []
    for name, fn in configs(args.reranker).items():
        print(f"[{name}] {len(items)} questions", flush=True)
        agg = {"recall@5": 0.0, "mrr@10": 0.0, "ndcg@5": 0.0}
        t0 = time.perf_counter()
        for it in items:
            nodes = fn(it["question"], it["doc"])
            rels = [it["is_rel"](n.node.metadata) for n in nodes]
            m = metrics(rels)
            for k in agg:
                agg[k] += m[k]
            first = next((i + 1 for i, r in enumerate(rels) if r), None)
            detail.append(f"| {name[:2]} | {it['id']} | {it['question'][:60]} | {first or '—'} |")
        n = len(items)
        rows.append(f"| {name} | {agg['recall@5']/n:.3f} | {agg['mrr@10']/n:.3f} | "
                    f"{agg['ndcg@5']/n:.3f} | {(time.perf_counter()-t0)/n:.1f} s |")
    src = (str(Path(args.dataset).resolve().relative_to(PROJECT_ROOT)) if args.dataset else None) or "questions de référence (pertinent = bonne page du bon document)"
    md = [f"# Évaluation de la recherche — {datetime.now():%Y-%m-%d %H:%M}", "",
          f"Jeu : {src} — {len(items)} questions.", "",
          "| Configuration | Recall@5 | MRR@10 | nDCG@5 | Temps / question |",
          "|---|---|---|---|---|", *rows, "",
          "## Rang du premier passage pertinent", "",
          "| Config | Id | Question | Rang |", "|---|---|---|---|", *detail]
    out = PROJECT_ROOT / "reports" / f"eval_recherche_{datetime.now():%Y%m%d_%H%M}.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(rows)); print(f"Rapport : {out}")


if __name__ == "__main__":
    main()
