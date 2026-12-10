"""Démo de l'étape 3 (L3.6), dans le terminal.

photo + question -> réponse sourcée -> historique MCP -> brouillon de ticket
-> approbation -> ticket créé -> une 2e tentative identique est bloquée (idempotence).
Puis : un technicien pompes tente de lire l'historique du compresseur (refusé).

Usage :
    python scripts/demo_etape3.py              # approbation automatique (pour la démo)
    python scripts/demo_etape3.py --ask        # demande la décision au clavier
Prérequis : PGVector et Ollama lancés, photos de test (scripts/fetch_test_photos.py).
"""
import argparse
import time
import uuid

from maintidoc.config import PROJECT_ROOT
from maintidoc.graph.workflow import approve, resume, run
from maintidoc.maintenance.client import MCPError, call
from maintidoc.maintenance.security import identity_token

USER = "tech_pompes"
PHOTO = PROJECT_ROOT / "data" / "photos_test" / "pompe_centrifuge.jpg"
QUESTION = "La pompe vibre encore beaucoup. Que dois-je vérifier ? Prépare un ticket."


def title(text: str):
    print(f"\n\033[1m=== {text} ===\033[0m")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ask", action="store_true", help="décision au clavier")
    args = ap.parse_args()
    thread = f"demo-{uuid.uuid4().hex[:8]}"

    title(f"1. Question + photo ({USER}, équipement P-101)")
    print(QUESTION, "|", PHOTO.name)
    t0 = time.perf_counter()
    r = run(QUESTION, USER, thread, equipment_id="P-101",
            doc_names=["pentair_pompe_centrifuge_F00637"], photo=str(PHOTO))
    print(f"({time.perf_counter() - t0:.0f} s, étapes : {' -> '.join(r['trace'])}, "
          f"appels : {r['counters']})")

    pa = r.get("photo_analysis") or {}
    title("2. Ce que montre la photo")
    print(pa.get("equipment_type"), "| organes :", ", ".join(pa.get("components") or []))

    title("3. Réponse sourcée")
    print(r["answer"]["answer"])
    for c in r["answer"].get("citations", []):
        print(f"  - {c['source']} p.{c['page']} {c['element_id']}")

    title("4. Historique MCP")
    for h in r.get("history") or []:
        print(f"  {h['date']} ({h['kind']}) {h['summary']}")
    print("Tickets ouverts :", r.get("open_tickets") or "aucun")

    pending = r.get("waiting_approval")
    if not pending:
        print("\nPas de brouillon (réponse insuffisante ou limite atteinte)."); return
    draft = pending["ticket_draft"]
    title("5. Brouillon de ticket (en attente d'approbation)")
    for k in ("equipment_id", "title", "priority", "priority_reason", "description", "sources"):
        print(f"  {k} : {draft.get(k)}")

    decision = "o"
    if args.ask:
        decision = input("\nApprouver ce ticket ? [o] oui  [n] annuler > ").strip().lower()
    if decision != "o":
        r = resume(thread, {"action": "cancel"}); print(r["ticket_result"]); return
    approved = approve(USER, draft)          # signé ici, après la décision humaine
    title("6. Approbation -> création")
    r = resume(thread, approved)
    print(r["ticket_result"])

    title("7. Deuxième tentative identique")
    d = approved["draft"]
    print(call("create_ticket", identity=identity_token(USER), approval_token=approved["approval_token"],
               **d))

    title("8. Accès interdit : historique du compresseur C-201")
    try:
        call("get_equipment_history", identity=identity_token(USER), equipment_id="C-201")
        print("PAS BLOQUÉ !")
    except MCPError as e:
        print("bloqué :", e)


if __name__ == "__main__":
    main()
