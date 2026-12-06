"""Jeu de données du reranker (L2.3) : (question, passage positif, passages négatifs difficiles).

Étapes :
1. generate : pour chaque passage indexé (texte, tableau, description de figure), le LLM
   écrit 4 questions auxquelles ce passage répond (prompt dataset_questions_v1).
   Reprise possible : les passages déjà traités sont sautés.
2. mine : pour chaque question, BGE-M3 cherche dans le même document. Les passages bien
   classés qui ne sont PAS le positif (et pas sur la même page, pour limiter les faux
   négatifs) deviennent les négatifs difficiles. Découpage train / val / test par page :
   toutes les questions d'une même page vont dans le même lot (pas de fuite).
3. La vérification humaine se fait ensuite avec scripts/review_dataset.py.

Usage :
    python scripts/build_reranker_dataset.py generate     # long (LLM), lancer la nuit
    python scripts/build_reranker_dataset.py mine
Sorties : data/reranker/questions.jsonl, puis train.jsonl, val.jsonl, test.jsonl.
Non versionnées (elles contiennent le texte des manuels).
"""
import argparse
import hashlib
import json
import re
import time

from pydantic import BaseModel, Field
from sqlalchemy import text

from maintidoc.access import catalogue
from maintidoc.config import PROJECT_ROOT, TEXT_TABLE, load_prompt

OUT = PROJECT_ROOT / "data" / "reranker"
QUESTIONS = OUT / "questions.jsonl"
MIN_CHARS = 150          # en dessous, le passage n'a pas assez de contenu
N_NEGATIVES = 3
P = load_prompt("dataset_questions_v1")
# questions rejetées : elles citent un numéro (figure 2-9, page 14) ou « ce passage »
BAD_QUESTION = re.compile(r"\b(figures?|fig\.|tableaux?|tables?|pages?|sections?)\s*\d|"
                          r"\b(ce|du|le) (passage|texte|extrait)\b", re.I)


class Questions(BaseModel):
    questions: list[str] = Field(default_factory=list, description="4 questions en français")


def passages() -> list[dict]:
    from maintidoc.retrieval.stores import _engine
    sql = text(f"SELECT text, metadata_ FROM data_{TEXT_TABLE} WHERE length(text) >= :n "
               "ORDER BY metadata_->>'doc_name', (metadata_->>'page')::int, metadata_->>'element_id'")
    with _engine().connect() as conn:
        rows = conn.execute(sql, {"n": MIN_CHARS}).all()
    return [{"text": t, "doc_name": m["doc_name"], "element_id": m["element_id"],
             "page": int(m.get("page") or 0), "type": m.get("type", "text")} for t, m in rows]


def generate():
    from maintidoc.llm import get_llm
    OUT.mkdir(parents=True, exist_ok=True)
    done = set()
    if QUESTIONS.exists():
        done = {(r["doc_name"], r["element_id"]) for r in map(json.loads, QUESTIONS.open())}
    todo = [p for p in passages() if (p["doc_name"], p["element_id"]) not in done]
    titles = {d: v.get("titre", d) for d, v in catalogue().items()}
    llm = get_llm(0.3, 300).with_structured_output(Questions, method="json_schema")
    print(f"{len(done)} passages déjà traités, {len(todo)} à faire", flush=True)
    for i, p in enumerate(todo, 1):
        t0 = time.perf_counter()
        msgs = [("system", P["system"]),
                ("user", P["user"].format(title=titles.get(p["doc_name"], p["doc_name"]),
                                          type=p["type"], page=p["page"], text=p["text"][:2500]))]
        try:
            qs = [q.strip() for q in llm.invoke(msgs).questions
                  if len(q.strip()) > 10 and not BAD_QUESTION.search(q)][:4]
        except Exception as e:                       # JSON invalide : on note et on continue
            print(f"  échec {p['element_id']} : {type(e).__name__}", flush=True)
            qs = []
        with QUESTIONS.open("a", encoding="utf-8") as f:   # écrit au fur et à mesure
            f.write(json.dumps({**{k: p[k] for k in ("doc_name", "element_id", "page", "type")},
                                "questions": qs, "prompt": P["version"]},
                               ensure_ascii=False) + "\n")
        print(f"[{i}/{len(todo)}] {p['doc_name'][:12]} {p['element_id']} : {len(qs)} questions "
              f"({time.perf_counter() - t0:.0f} s)", flush=True)


def split_of(doc: str, page: int) -> str:
    h = int(hashlib.md5(f"{doc}:{page}".encode()).hexdigest(), 16) % 100
    return "train" if h < 70 else "val" if h < 85 else "test"


def mine():
    from maintidoc.retrieval.hybrid import _text_candidates
    by_id = {(p["doc_name"], p["element_id"]): p for p in passages()}
    rows = [r for r in map(json.loads, QUESTIONS.open()) if r["questions"]]
    out = {"train": [], "val": [], "test": []}
    n = 0
    for r in rows:
        pos = by_id.get((r["doc_name"], r["element_id"]))
        if not pos:
            continue
        for j, q in enumerate(r["questions"]):
            found = _text_candidates(q, 15, None, [r["doc_name"]], None)
            negs = []
            for c in found:
                m = c.node.metadata
                if m["element_id"] == pos["element_id"] or int(m.get("page") or 0) == pos["page"]:
                    continue
                negs.append({"id": m["element_id"], "page": int(m.get("page") or 0),
                             "text": c.node.get_content()})
                if len(negs) == N_NEGATIVES:
                    break
            rank = next((i + 1 for i, c in enumerate(found)
                         if c.node.metadata["element_id"] == pos["element_id"]), None)
            split = split_of(r["doc_name"], pos["page"])
            out[split].append({
                "id": f"{r['doc_name'][:4]}-{pos['element_id']}-{j}", "question": q,
                "doc_name": r["doc_name"], "positive_id": pos["element_id"],
                "positive_page": pos["page"], "positive_type": pos["type"],
                "positive_text": pos["text"], "negatives": negs,
                "bge_rank": rank,                    # rang du positif avec BGE-M3 seul
                "split": split, "verified": None})
            n += 1
        print(f"\r{n} questions", end="", flush=True)
    for split, items in out.items():
        with (OUT / f"{split}.jsonl").open("w", encoding="utf-8") as f:
            for it in items:
                f.write(json.dumps(it, ensure_ascii=False) + "\n")
    print("\n" + " · ".join(f"{s} : {len(v)}" for s, v in out.items()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["generate", "mine"])
    {"generate": generate, "mine": mine}[ap.parse_args().step]()
