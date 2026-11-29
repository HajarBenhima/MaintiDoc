"""Droits d'accès documentaires.

- config/documents.yaml : catalogue (type d'équipement, version, groupes autorisés) ;
- config/users.yaml     : profils et groupes.

Le filtre de groupes est appliqué DANS la requête vectorielle (voir retrieval/search.py) :
un passage d'un document non autorisé n'est jamais renvoyé, ni au LLM ni à l'interface.
Refus par défaut : un document absent du catalogue n'est visible que par « admin ».
"""
import re
from functools import lru_cache

import yaml

from maintidoc.config import PROJECT_ROOT

CONFIG_DIR = PROJECT_ROOT / "config"
ADMIN = "admin"
# Identifiants autorisés dans les filtres (doc_name, groupes) : ils sont insérés dans
# la requête SQL par PGVectorStore, donc tout autre caractère est refusé.
SAFE_ID = re.compile(r"^[A-Za-z0-9_.\-]{1,120}$")


class AccessError(ValueError):
    pass


def check_ids(values, what: str) -> list[str]:
    values = list(values)
    bad = [v for v in values if not isinstance(v, str) or not SAFE_ID.match(v)]
    if bad:
        raise AccessError(f"{what} invalide(s) : {bad!r}")
    return values


def _load(name: str) -> dict:
    path = CONFIG_DIR / name
    if not path.exists():
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


@lru_cache
def catalogue() -> dict:
    return _load("documents.yaml")


@lru_cache
def users() -> dict:
    return _load("users.yaml")


def document_metadata(doc_name: str) -> dict:
    """Métadonnées d'accès ajoutées à chaque nœud indexé du document."""
    entry = catalogue().get(doc_name)
    if entry is None:
        print(f"  [accès] {doc_name} absent de config/documents.yaml : visible par admin seulement")
        entry = {}
    groups = sorted(set(entry.get("access_groups", [])) | {ADMIN})
    return {
        "title": entry.get("titre", doc_name),
        "equipment_type": entry.get("equipment_type", "non_classe"),
        "version": str(entry.get("version", "inconnue")),
        "access_groups": check_ids(groups, "groupe"),
    }


def user_groups(user_id: str) -> list[str]:
    """Groupes d'un profil ; profil inconnu -> AccessError (aucun accès par défaut)."""
    profile = users().get(user_id)
    if profile is None:
        raise AccessError(f"profil inconnu : {user_id!r}")
    return check_ids(profile.get("groups", []), "groupe")


def can_read(groups: list[str], doc_groups: list[str]) -> bool:
    return bool(set(groups) & set(doc_groups))
