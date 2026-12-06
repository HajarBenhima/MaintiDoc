"""Vérification humaine du jeu de données (L2.3), dans le terminal.

Pour chaque exemple : la question, le passage positif, puis le premier négatif.
Touches :
  o  la question est bonne et le positif y répond (et le négatif n'y répond pas)
  n  mauvaise question (le positif n'y répond pas, question vague ou absurde) -> exclue
  f  le négatif répond AUSSI à la question (faux négatif) -> ce négatif est retiré
  s  passer (décider plus tard)
  q  quitter (tout est déjà enregistré)

Usage :
    python scripts/review_dataset.py --agreement      # 30 exemples du lot de test, puis
                                                      # accord avec la vérification automatique
    python scripts/review_dataset.py                  # tout le lot de test
    python scripts/review_dataset.py --split train --n 100   # échantillon du lot train
Les décisions sont écrites dans le fichier du lot (champs « verified » et « human »).
Le verdict automatique n'est pas affiché pendant la vérification (pour ne pas l'influencer).
"""
import argparse
import json
import random
import textwrap

from maintidoc.config import PROJECT_ROOT

DIR = PROJECT_ROOT / "data" / "reranker"


def show(title: str, txt: str, n: int):
    txt = " ".join(txt.split())
    print(f"\n\033[1m{title}\033[0m")
    print(textwrap.fill(txt[:n] + (" […]" if len(txt) > n else ""), 100,
                        initial_indent="  ", subsequent_indent="  "))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="test", choices=["train", "val", "test"])
    ap.add_argument("--n", type=int, default=0, help="taille de l'échantillon (0 = tout)")
    ap.add_argument("--agreement", action="store_true",
                    help="30 exemples vérifiés automatiquement, puis taux d'accord")
    args = ap.parse_args()
    if args.agreement:
        args.n = args.n or 30
    path = DIR / f"{args.split}.jsonl"
    items = [json.loads(line) for line in path.open(encoding="utf-8")]
    todo = [i for i, it in enumerate(items) if it.get("verified") is None
            and (it.get("auto_check") or not args.agreement)]
    random.Random(0).shuffle(todo)
    if args.n:
        done = sum(1 for it in items if it.get("human"))
        todo = todo[:max(0, args.n - done)]

    def save():
        with path.open("w", encoding="utf-8") as f:
            for it in items:
                f.write(json.dumps(it, ensure_ascii=False) + "\n")

    for k, i in enumerate(todo, 1):
        it = items[i]
        print("\n" + "=" * 100)
        print(f"[{k}/{len(todo)}] {it['doc_name']} · page {it['positive_page']} · "
              f"{it['positive_type']}")
        print(f"\n\033[1;34mQUESTION : {it['question']}\033[0m")
        show("PASSAGE POSITIF (doit répondre)", it["positive_text"], 900)
        # le négatif jugé par la vérification automatique (même s'il a été retiré depuis)
        neg = it.get("removed_negative") or (it["negatives"] or [None])[0]
        if neg:
            show(f"NÉGATIF (ne doit pas répondre) · page {neg['page']}", neg["text"], 450)
        while True:
            key = input("\n[o] bon  [n] mauvaise question  [f] faux négatif  [s] passer  "
                        "[q] quitter > ").strip().lower()
            if key in ("o", "n", "f", "s", "q"):
                break
        if key == "q":
            break
        if key == "s":
            continue
        it["human"] = key
        it["verified"] = key != "n"
        if key == "f" and not it.get("removed_negative"):
            it["removed_negative"] = it["negatives"].pop(0)
        save()
    total = len(items)
    ok = sum(1 for it in items if it.get("verified") is True)
    bad = sum(1 for it in items if it.get("verified") is False)
    print(f"\n{args.split} : {ok} validés, {bad} exclus, {total - ok - bad} non vérifiés "
          f"sur {total}.")
    agreement(items)


def agreement(items: list[dict]):
    """Accord entre la vérification humaine et la vérification automatique."""
    both = [it for it in items if it.get("human") and it.get("auto_check")]
    if not both:
        return
    c = lambda it: it["auto_check"]
    keep_ok = sum((it["human"] != "n") == (c(it)["question_ok"] and c(it)["positive"])
                  for it in both)
    judged = [it for it in both if it["human"] != "n" and c(it)["positive"]]
    neg_ok = sum((it["human"] == "f") == c(it)["negative"] for it in judged)
    print(f"Accord humain / automatique sur {len(both)} exemples :")
    print(f"  garder ou exclure l'exemple : {keep_ok}/{len(both)} ({keep_ok / len(both):.0%})")
    if judged:
        print(f"  faux négatif ou non : {neg_ok}/{len(judged)} ({neg_ok / len(judged):.0%})")


if __name__ == "__main__":
    main()
