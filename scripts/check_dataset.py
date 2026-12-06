"""Vérification automatique du jeu de données (L2.3), par le LLM (prompt dataset_check_v1).

1. Une règle simple écarte les questions vagues qui désignent « la figure », « ce schéma »...
   sans dire de quoi il s'agit.
2. Le LLM lit la question avec UN passage à la fois (avec deux passages à la fois, le modèle
   4B changeait d'avis selon leur ordre) :
   - le positif répond-il ? sinon l'exemple est exclu ;
   - si oui, le premier négatif répond-il aussi ? alors c'est un faux négatif, il est retiré.
Le résultat va dans le champ « auto_check ». Une décision humaine (champ « verified »,
scripts/review_dataset.py) reste prioritaire. La fiabilité de cette vérification se mesure
en comparant avec un échantillon vérifié à la main (review_dataset.py --agreement).

Usage :
    python scripts/check_dataset.py           # les 3 lots ; reprend là où il s'est arrêté
    python scripts/check_dataset.py --stats   # résumé seulement
"""
import argparse
import json
import re
import time

from pydantic import BaseModel

from maintidoc.config import PROJECT_ROOT, load_prompt

DIR = PROJECT_ROOT / "data" / "reranker"
P = load_prompt("dataset_check_v1")
MAX_CHARS = 1500
VAGUE = re.compile(r"\b(la|cette|ce|cet|les|ces) (figure|illustration|image|schéma|sch[ée]ma|"
                   r"photo|vue|tableau)s?\b(?! (de|du|des|d'|d’|montrant|représentant))", re.I)


class Check(BaseModel):
    question_ok: bool
    answers: bool


def keep(it: dict) -> bool:
    """Exemple gardé ? La décision humaine passe avant la vérification automatique."""
    if it.get("verified") is not None:
        return it["verified"]
    c = it.get("auto_check")
    return c is None or (c["question_ok"] and c["positive"])


def stats():
    for split in ("train", "val", "test"):
        items = [json.loads(line) for line in (DIR / f"{split}.jsonl").open(encoding="utf-8")]
        checked = [it for it in items if it.get("auto_check")]
        kept = sum(keep(it) for it in items)
        fneg = sum(1 for it in checked if it["auto_check"]["negative"])
        print(f"{split} : {len(items)} exemples, {len(checked)} vérifiés automatiquement, "
              f"{kept} gardés, {len(items) - kept} exclus, {fneg} faux négatifs retirés")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stats", action="store_true")
    args = ap.parse_args()
    if args.stats:
        return stats()
    from maintidoc.llm import get_llm
    llm = get_llm(0.0, 40).with_structured_output(Check, method="json_schema")

    def judge(question: str, passage: str) -> Check:
        return llm.invoke([("system", P["system"]), ("user", P["user"].format(
            question=question, passage=passage[:MAX_CHARS]))])
    for split in ("test", "val", "train"):              # le lot de test d'abord
        path = DIR / f"{split}.jsonl"
        items = [json.loads(line) for line in path.open(encoding="utf-8")]
        todo = [it for it in items if not it.get("auto_check") and it["negatives"]]
        print(f"{split} : {len(todo)} à vérifier", flush=True)
        for k, it in enumerate(todo, 1):
            t0 = time.perf_counter()
            vague = bool(VAGUE.search(it["question"]))
            q_ok = pos_ok = neg_ok = False
            try:
                if not vague:
                    c = judge(it["question"], it["positive_text"])
                    q_ok, pos_ok = c.question_ok, c.answers
                if q_ok and pos_ok:
                    neg_ok = judge(it["question"], it["negatives"][0]["text"]).answers
            except Exception as e:
                print(f"  échec {it['id']} : {type(e).__name__}", flush=True)
                continue
            it["auto_check"] = {"question_ok": q_ok, "positive": pos_ok, "negative": neg_ok,
                                "vague_rule": vague, "prompt": P["version"]}
            if neg_ok and pos_ok:                       # faux négatif : on le retire
                it["removed_negative"] = it["negatives"].pop(0)
            if k % 10 == 0 or k == len(todo):           # sauvegarde régulière
                with path.open("w", encoding="utf-8") as f:
                    for x in items:
                        f.write(json.dumps(x, ensure_ascii=False) + "\n")
            print(f"[{split} {k}/{len(todo)}] q={q_ok:d} pos={pos_ok:d} neg={neg_ok:d} "
                  f"({time.perf_counter() - t0:.0f} s)", flush=True)
    stats()


if __name__ == "__main__":
    main()
