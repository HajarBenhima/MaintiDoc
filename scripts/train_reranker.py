"""Fine-tuning du reranker (L2.4) sur le jeu de données MaintiDoc, sur CPU.

Le modèle de départ est le reranker d'origine (cross-encoder mMiniLM multilingue).
Chaque exemple donne une paire (question, positif) notée 1 et des paires
(question, négatif difficile) notées 0. Perte : entropie croisée binaire sur le score.
Les exemples marqués « mauvaise question » à la vérification sont exclus.

Suivi MLflow (dossier mlruns/) : paramètres, métriques de validation avant et après,
chemin du modèle. Interface : mlflow ui --backend-store-uri mlruns

Usage :
    python scripts/train_reranker.py                      # -> models/reranker-maintidoc-v1
    python scripts/train_reranker.py --epochs 2 --version v2
"""
import argparse
import json
import math
import random
import time

import mlflow
from sentence_transformers import CrossEncoder, InputExample
from torch.utils.data import DataLoader

from maintidoc.config import PROJECT_ROOT, RERANKER_MODEL

DIR = PROJECT_ROOT / "data" / "reranker"


def keep(it: dict) -> bool:
    """Décision humaine (verified) d'abord, sinon vérification automatique (check_dataset.py)."""
    if it.get("verified") is not None:
        return it["verified"]
    c = it.get("auto_check")
    return c is None or (c["question_ok"] and c["positive"])


def load(split: str) -> list[dict]:
    items = [json.loads(line) for line in (DIR / f"{split}.jsonl").open(encoding="utf-8")]
    return [it for it in items if keep(it) and it["negatives"]]


def rank_metrics(model: CrossEncoder, items: list[dict]) -> dict:
    """Reclasse {positif + négatifs} pour chaque question : MRR et précision au rang 1.
    Mesure rapide pendant l'entraînement ; l'évaluation complète (recherche entière) se fait
    avec scripts/eval_retrieval.py --dataset."""
    mrr = top1 = 0.0
    for it in items:
        cands = [it["positive_text"]] + [n["text"] for n in it["negatives"]]
        scores = model.predict([(it["question"], c) for c in cands], show_progress_bar=False)
        rank = 1 + sum(1 for s in scores[1:] if s > scores[0])
        mrr += 1 / rank
        top1 += rank == 1
    return {"mrr": mrr / len(items), "top1": top1 / len(items)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--max-length", type=int, default=384)
    ap.add_argument("--version", default="v1")
    args = ap.parse_args()
    random.seed(0)
    train, val = load("train"), load("val")
    pairs = []
    for it in train:
        pairs.append(InputExample(texts=[it["question"], it["positive_text"]], label=1.0))
        pairs += [InputExample(texts=[it["question"], n["text"]], label=0.0)
                  for n in it["negatives"]]
    random.shuffle(pairs)
    out = PROJECT_ROOT / "models" / f"reranker-maintidoc-{args.version}"
    print(f"train : {len(train)} questions, {len(pairs)} paires · val : {len(val)} questions")

    mlflow.set_tracking_uri(f"file:{PROJECT_ROOT / 'mlruns'}")
    mlflow.set_experiment("maintidoc-reranker")
    with mlflow.start_run(run_name=f"reranker-{args.version}"):
        mlflow.log_params({**vars(args), "base_model": RERANKER_MODEL,
                           "train_questions": len(train), "train_pairs": len(pairs),
                           "val_questions": len(val)})
        model = CrossEncoder(RERANKER_MODEL, num_labels=1, device="cpu",
                             max_length=args.max_length)
        before = rank_metrics(model, val)
        mlflow.log_metrics({f"val_{k}_avant": v for k, v in before.items()})
        print("val avant :", before, flush=True)
        loader = DataLoader(pairs, shuffle=True, batch_size=args.batch)
        t0 = time.perf_counter()
        model.fit(train_dataloader=loader, epochs=args.epochs, optimizer_params={"lr": args.lr},
                  warmup_steps=math.ceil(0.1 * len(loader) * args.epochs),
                  show_progress_bar=True)
        minutes = (time.perf_counter() - t0) / 60
        after = rank_metrics(model, val)
        mlflow.log_metrics({**{f"val_{k}_apres": v for k, v in after.items()},
                            "train_minutes": minutes})
        print("val après :", after, f"({minutes:.0f} min)", flush=True)
        model.save(str(out))
        (out / "maintidoc_training.json").write_text(json.dumps(
            {**vars(args), "base_model": RERANKER_MODEL, "val_before": before,
             "val_after": after, "train_questions": len(train), "train_pairs": len(pairs)},
            indent=2, ensure_ascii=False), encoding="utf-8")
        mlflow.log_param("model_path", str(out.relative_to(PROJECT_ROOT)))
    print("Modèle :", out)


if __name__ == "__main__":
    main()
