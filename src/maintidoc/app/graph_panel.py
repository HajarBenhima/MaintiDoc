"""Mode « Graphe + tickets » de l'interface (étape 3) : historique MCP, brouillon de
ticket et boutons Approuver / Modifier / Annuler.

Le jeton d'approbation n'est calculé qu'ici, dans le gestionnaire du clic « Approuver »,
sur le contenu exact affiché. Si le technicien a changé le brouillon, la modification est
d'abord enregistrée (le graphe redemande une validation) : il faut approuver à nouveau.
"""
import html

import streamlit as st

from maintidoc.graph.workflow import approve, resume, run

PRIORITIES = ["basse", "normale", "haute", "urgente"]
NODE_NAMES = {"check_access": "accès", "analyze": "analyse", "retrieve": "recherche",
              "fetch_history": "historique MCP", "build_answer": "réponse",
              "draft_ticket": "brouillon", "create_ticket": "création"}


@st.cache_data(ttl=300, show_spinner=False)
def equipment_list(user_id: str) -> list[dict]:
    """Équipements visibles par l'utilisateur, demandés au serveur MCP."""
    from maintidoc.maintenance.client import call
    from maintidoc.maintenance.security import identity_token
    return call("list_equipment", identity=identity_token(user_id))


def ask_graph(question: str, user_id: str, thread_id: str, equipment: dict | None,
              doc_names: list[str], photo: str | None) -> dict:
    docs = [equipment["doc_name"]] if equipment else doc_names
    r = run(question, user_id, thread_id, equipment_id=equipment["id"] if equipment else None,
            doc_names=docs, photo=photo)
    return to_message(r, thread_id)


def to_message(r: dict, thread_id: str) -> dict:
    """Résultat du graphe -> format affiché par show_sources."""
    a = r.get("answer") or {}
    return {"answer": a.get("answer", ""), "status": a.get("status"), "structured": a,
            "sources": (r.get("sources") or []) if a.get("citations") else [],
            "images": [], "photo_analysis": r.get("photo_analysis"),
            "graph": {"thread": thread_id, "trace": r.get("trace", []),
                      "counters": r.get("counters") or {}, "history": r.get("history"),
                      "open_tickets": r.get("open_tickets"),
                      "waiting": r.get("waiting_approval"),
                      "ticket_result": r.get("ticket_result"), "approved": None}}


def show_graph(i: int, msg: dict, user_id: str, is_last: bool):
    g = msg["extra"].get("graph")
    if not g:
        return
    steps = " → ".join(NODE_NAMES.get(t, t) for t in g["trace"] if not t.startswith("approval"))
    c = g["counters"]
    st.caption(f":material/account_tree: Parcours : {steps} · appels MCP {c.get('mcp', 0)}, "
               f"modèle {c.get('llm', 0)}")
    if g.get("history") is not None:
        with st.expander("Historique de l'équipement (serveur MCP)", icon=":material/history:"):
            for h in g["history"] or []:
                st.markdown(f"**{h['date']}** · {h['kind']} — {html.escape(h['summary'])}")
            if not g["history"]:
                st.caption("Aucune intervention enregistrée.")
            tickets = g.get("open_tickets") or []
            st.caption("Tickets ouverts : " + (", ".join(f"#{t['id']} {t['title']}"
                                                         for t in tickets) or "aucun"))
    result = g.get("ticket_result")
    if result:
        show_result(i, msg, user_id, result)
    elif g.get("waiting") and is_last:
        ticket_form(i, msg, user_id)
    elif g.get("waiting"):
        st.caption("Brouillon de ticket abandonné (une nouvelle question a été posée).")


def ticket_form(i: int, msg: dict, user_id: str):
    g = msg["extra"]["graph"]
    draft = g["waiting"]["ticket_draft"]
    with st.container(border=True, key=f"ticket-{i}"):
        st.markdown(f"**:material/assignment: Brouillon de ticket — {draft['equipment_id']}**")
        if g.get("edited"):
            st.info("Modifications enregistrées. Relisez le ticket puis approuvez-le : "
                    "toute modification demande une nouvelle validation.",
                    icon=":material/info:")
        title = st.text_input("Titre", draft["title"], key=f"t-title-{i}", max_chars=120)
        description = st.text_area("Description", draft["description"], key=f"t-desc-{i}",
                                   height=160, max_chars=2000)
        priority = st.selectbox("Priorité", PRIORITIES, key=f"t-prio-{i}",
                                index=PRIORITIES.index(draft.get("priority", "normale")))
        if draft.get("priority_reason"):
            st.caption(f"Priorité proposée : {draft['priority_reason']}")
        if draft.get("sources"):
            st.caption("Sources : " + " · ".join(draft["sources"]))
        values = {"title": title.strip(), "description": description.strip(),
                  "priority": priority}
        changed = any(values[k] != draft.get(k) for k in values)
        a, b, c = st.columns(3)
        if a.button("Approuver", key=f"t-ok-{i}", type="primary", icon=":material/check:",
                    width="stretch"):
            if changed:                      # d'abord enregistrer, puis nouvelle validation
                update(msg, resume(g["thread"], {"action": "edit", "draft": values}), edited=True)
            else:
                decision = approve(user_id, draft)
                update(msg, resume(g["thread"], decision), approved=decision)
            st.rerun()
        if b.button("Modifier", key=f"t-edit-{i}", icon=":material/edit:", width="stretch",
                    disabled=not changed, help="Modifiez le titre, la description ou la "
                                               "priorité, puis enregistrez."):
            update(msg, resume(g["thread"], {"action": "edit", "draft": values}), edited=True)
            st.rerun()
        if c.button("Annuler", key=f"t-cancel-{i}", icon=":material/close:", width="stretch"):
            update(msg, resume(g["thread"], {"action": "cancel"}))
            st.rerun()


def update(msg: dict, r: dict, edited: bool = False, approved: dict | None = None):
    g = msg["extra"]["graph"]
    g.update(waiting=r.get("waiting_approval"), ticket_result=r.get("ticket_result"),
             trace=r.get("trace", g["trace"]), counters=r.get("counters") or g["counters"],
             edited=edited)
    if approved:
        g["approved"] = approved


def show_result(i: int, msg: dict, user_id: str, result: dict):
    status = result.get("status")
    if status == "created":
        st.success(f"{result['message']} Approuvé par {user_id}.", icon=":material/task_alt:")
    elif status == "cancelled":
        st.info("Ticket annulé : rien n'a été créé.", icon=":material/block:")
    elif status == "duplicate":
        st.warning(result["message"], icon=":material/content_copy:")
    else:
        st.error(f"Création refusée par le serveur : {result.get('message')}",
                 icon=":material/gpp_bad:")
    approved = msg["extra"]["graph"].get("approved")
    if status == "created" and approved:
        if st.button("Renvoyer la même demande (test d'idempotence)", key=f"t-again-{i}",
                     icon=":material/replay:", type="tertiary"):
            from maintidoc.maintenance.client import call
            from maintidoc.maintenance.security import identity_token
            again = call("create_ticket", identity=identity_token(user_id),
                         approval_token=approved["approval_token"], **approved["draft"])
            msg["extra"]["graph"]["again"] = again
        again = msg["extra"]["graph"].get("again")
        if again:
            st.warning(f"Deuxième envoi : {again['message']}", icon=":material/content_copy:")
