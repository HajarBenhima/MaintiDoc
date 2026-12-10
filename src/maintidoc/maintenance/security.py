"""Jetons signés (HMAC-SHA256) pour le serveur MCP de maintenance.

1. Jeton d'identité : « user_id.signature ». Le client l'envoie à chaque appel ; le serveur
   vérifie la signature et retrouve lui-même les groupes de l'utilisateur. Il ne croit donc
   pas un user_id ou des groupes envoyés par le client (ou inventés par le LLM).
2. Jeton d'approbation : signature de « user_id + empreinte du contenu exact du ticket ».
   Il n'est créé que dans le code qui traite le clic « Approuver » d'un humain. Le LLM ne
   voit jamais le secret. Si le ticket change (titre, description, priorité...), l'empreinte
   change et l'ancien jeton ne vaut plus rien : une nouvelle approbation est nécessaire.
3. Le jeton d'approbation sert aussi de clé d'idempotence : un même ticket approuvé ne peut
   être créé qu'une fois.
"""
import hashlib
import hmac
import json

from maintidoc.config import MAINTIDOC_SECRET


class SecurityError(Exception):
    pass


def _secret() -> bytes:
    if len(MAINTIDOC_SECRET) < 32:
        raise SecurityError("MAINTIDOC_SECRET absent ou trop court (voir .env.example)")
    return MAINTIDOC_SECRET.encode()


def _sign(message: str) -> str:
    return hmac.new(_secret(), message.encode(), hashlib.sha256).hexdigest()


def identity_token(user_id: str) -> str:
    return f"{user_id}.{_sign('identity:' + user_id)}"


def verify_identity(token: str) -> str:
    """Renvoie le user_id si la signature est valide, sinon SecurityError."""
    user_id, _, sig = (token or "").rpartition(".")
    if not user_id or not hmac.compare_digest(sig, _sign("identity:" + user_id)):
        raise SecurityError("jeton d'identité invalide")
    return user_id


def content_hash(equipment_id: str, title: str, description: str, priority: str) -> str:
    """Empreinte du contenu exact d'un ticket."""
    payload = json.dumps([equipment_id, title, description, priority], ensure_ascii=False)
    return hashlib.sha256(payload.encode()).hexdigest()


def approval_token(user_id: str, equipment_id: str, title: str, description: str,
                   priority: str) -> str:
    """À appeler seulement après une approbation humaine explicite."""
    return _sign(f"approve:{user_id}:{content_hash(equipment_id, title, description, priority)}")


def verify_approval(token: str, user_id: str, equipment_id: str, title: str,
                    description: str, priority: str) -> bool:
    expected = approval_token(user_id, equipment_id, title, description, priority)
    return hmac.compare_digest(token or "", expected)
