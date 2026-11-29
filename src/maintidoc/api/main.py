"""API FastAPI minimale (sera étendue aux étapes 3 et 4).

Lancement : uvicorn maintidoc.api.main:app --reload

Droits d'accès : chaque requête indique un profil (config/users.yaml). En V1 le profil
est déclaratif ; l'authentification (jeton, SSO) est prévue à l'étape 4.
"""
import shutil
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from pydantic import BaseModel

from maintidoc.access import ADMIN, AccessError, user_groups
from maintidoc.config import PDF_DIR

app = FastAPI(title="MaintiDoc API", version="0.2.0")


class AskRequest(BaseModel):
    question: str
    user: str
    thread_id: str = "default"
    agentic: bool = True
    doc_names: list[str] | None = None


def _groups(user: str) -> list[str]:
    try:
        return user_groups(user)
    except AccessError as e:
        raise HTTPException(status_code=403, detail=str(e))


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/documents")
def documents(user: str):
    from maintidoc.retrieval.stores import list_documents
    return list_documents(_groups(user))


@app.post("/ingest")
def ingest_pdf(file: UploadFile, user: str, with_captions: bool = True):
    if ADMIN not in _groups(user):
        raise HTTPException(status_code=403, detail="indexation réservée au groupe admin")
    from maintidoc.ingestion.run import ingest
    dest = PDF_DIR / Path(file.filename).name      # pas de chemin fourni par le client
    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)
    return ingest(str(dest), with_captions=with_captions)


@app.post("/ask")
def ask(req: AskRequest):
    groups = _groups(req.user)
    try:
        if req.agentic:
            from maintidoc.agent.agent import ask as agent_ask
            # mémoire de conversation cloisonnée par profil
            return agent_ask(req.question, thread_id=f"{req.user}:{req.thread_id}",
                             doc_names=req.doc_names, groups=groups)
        from maintidoc.rag.pipeline import answer
        return answer(req.question, doc_names=req.doc_names, groups=groups)
    except AccessError as e:
        raise HTTPException(status_code=400, detail=str(e))
