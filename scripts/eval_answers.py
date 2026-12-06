"""Qualité des réponses finales selon le reranker (L2.5), sur le jeu de test L2.3.

Pour chaque question du test (exemples gardés après vérification), le RAG simple répond
deux fois : avec le reranker d'origine puis avec le reranker adapté. On mesure :
- réponse donnée : statut « answered » (et non « not_found ») ;
- bonne source citée : la réponse cite le passage positif (même élément) ;
- bonne page citée : elle cite au moins la bonne page du bon document ;
- latence moyenne.
Mesure automatique : elle ne juge pas l'exactitude de chaque phrase, mais une réponse qui
cite le bon passage s'appuie sur la bonne information.

Usage :
    python scripts/eval_answers.py --reranker models/reranker-maintidoc-v1 --n 40
"""
import argparse
import json
import random
import time
from datetime import datetime
from pathlib import Path

from maintidoc.config import PROJECT_ROOT, RERANKER_BASE


def keep(it: dict) -> bool:
    if it.get("verified") is not None:
        return it["verified"]
    c = it.get("auto_check")
    return c is None or (c["question_ok"] and c["positive"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default=str(PROJECT_ROOT / "data" / "reranker" / "test.jsonl"))
    ap.add_argument("--reranker", required=True, help="chemin du reranker adapté")
    ap.add_argument("--n", type=int, default=40, help="nombre de questions (tirées au hasard)")
    args = ap.parse_args()
    items = [json.loads(line) for line in open(args.dataset, encoding="utf-8")]
    items = [it for it in items if keep(it)]
    random.Random(0).shuffle(items)
    items = items[:args.n]

    from sentence_transformers import CrossEncoder
    from maintidoc.rag.pipeline import answer
    from maintidoc.retrieval import hybrid
    models = {"Reranker d'origine": CrossEncoder(RERANKER_BASE, device="cpu", max_length=512),
              "Reranker adapté": CrossEncoder(args.reranker, device="cpu", max_length=512)}
    rows, detail = [], []
    for name, model in models.items():
        hybrid.reranker = lambda m=model: m       # la recherche hybride utilise ce modèle
        stats = {"answered": 0, "elem": 0, "page": 0, "lat": 0.0}
        for k, it in enumerate(items, 1):
            t0 = time.perf_counter()
            r = answer(it["question"], doc_names=[it["doc_name"]])
            lat = time.perf_counter() - t0
            cites = r["structured"].get("citations", [])
            elem = any(c["element_id"] == it["positive_id"] for c in cites)
            page = any(c["document_id"] == it["doc_name"] and c["page"] == it["positive_page"]
                       for c in cites)
            stats["answered"] += r["status"] == "answered"
            stats["elem"] += elem
            stats["page"] += page
            stats["lat"] += lat
            detail.append(f"| {name} | {it['id']} | {it['question'][:70]} | {r['status']} | "
                          f"{'oui' if elem else 'non'} | {lat:.0f} s |")
            print(f"[{name} {k}/{len(items)}] {r['status']} bon passage={elem} ({lat:.0f} s)",
                  flush=True)
        n = len(items)
        rows.append(f"| {name} | {stats['answered'] / n:.0%} | {stats['elem'] / n:.0%} | "
                    f"{stats['page'] / n:.0%} | {stats['lat'] / n:.0f} s |")
    md = [f"# Qualité des réponses selon le reranker — {datetime.now():%Y-%m-%d %H:%M}", "",
          f"Jeu : {Path(args.dataset).resolve().relative_to(PROJECT_ROOT)} — {len(items)} "
          "questions tirées au hasard (graine 0), "
          f"RAG simple. Reranker d'origine : `{RERANKER_BASE}` ; adapté : `{args.reranker}`.", "",
          "| Reranker | Réponse donnée | Cite le bon passage | Cite la bonne page | Latence |",
          "|---|---|---|---|---|", *rows, "",
          "## Détail", "", "| Reranker | Id | Question | Statut | Bon passage | Latence |",
          "|---|---|---|---|---|---|", *detail]
    out = PROJECT_ROOT / "reports" / f"eval_reponses_{datetime.now():%Y%m%d_%H%M}.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(rows)); print("Rapport :", out)


if __name__ == "__main__":
    main()
