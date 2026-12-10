"""Serveur de maintenance : identité, droits, approbation liée au contenu, idempotence."""
import pytest

from maintidoc.maintenance import security, store as store_mod
from maintidoc.maintenance.security import SecurityError, approval_token, identity_token
from maintidoc.maintenance.store import AccessDenied, Store

TICKET = dict(equipment_id="P-101", title="Vibrations P-101",
              description="Vibrations fortes après réalignement.", priority="haute")


@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.setattr(security, "MAINTIDOC_SECRET", "s" * 64)
    return Store(tmp_path / "m.db")


def test_identite_forgee_refusee(store):
    with pytest.raises(SecurityError):
        store.list_equipment("admin.0000")
    with pytest.raises(SecurityError):
        store.list_equipment("tech_pompes")             # sans signature


def test_filtrage_par_groupe(store):
    assert {e["id"] for e in store.list_equipment(identity_token("tech_pompes"))} == {"P-101", "P-102"}
    assert {e["id"] for e in store.list_equipment(identity_token("tech_compresseurs"))} == {"C-201"}
    assert len(store.list_equipment(identity_token("admin"))) == 3
    with pytest.raises(AccessDenied):
        store.get_equipment_history(identity_token("tech_pompes"), "C-201")
    with pytest.raises(AccessDenied):                   # même message si l'équipement n'existe pas
        store.get_equipment_history(identity_token("tech_pompes"), "P-999")


def test_identifiant_invalide(store):
    with pytest.raises(ValueError):
        store.get_open_tickets(identity_token("tech_pompes"), "P-101' OR 1=1--")


def test_ticket_sans_approbation_refuse(store):
    with pytest.raises(SecurityError):
        store.create_ticket(identity_token("tech_pompes"), approval_token="0" * 64, **TICKET)


def test_approbation_liee_au_contenu_et_a_l_utilisateur(store):
    tok = approval_token("tech_pompes", **TICKET)
    with pytest.raises(SecurityError):                  # contenu modifié après approbation
        store.create_ticket(identity_token("tech_pompes"), approval_token=tok,
                            **{**TICKET, "priority": "urgente"})
    with pytest.raises(SecurityError):                  # jeton d'un autre utilisateur
        store.create_ticket(identity_token("responsable"), approval_token=tok, **TICKET)


def test_idempotence(store):
    tok, me = approval_token("tech_pompes", **TICKET), identity_token("tech_pompes")
    first = store.create_ticket(me, approval_token=tok, **TICKET)
    second = store.create_ticket(me, approval_token=tok, **TICKET)
    assert first["status"] == "created" and second["status"] == "duplicate"
    assert second["ticket_id"] == first["ticket_id"]
    assert len(store.get_open_tickets(me, "P-101")) == 1


def test_contenu_invalide(store):
    me = identity_token("tech_pompes")
    bad = {**TICKET, "priority": "immédiate"}
    with pytest.raises(ValueError):
        store.create_ticket(me, approval_token=approval_token("tech_pompes", **bad), **bad)


def test_audit_garde_les_refus(store):
    with pytest.raises(AccessDenied):
        store.get_open_tickets(identity_token("tech_pompes"), "C-201")
    with store_mod.connect(store.path) as conn:
        outcomes = [r["outcome"] for r in conn.execute("SELECT outcome FROM audit")]
    assert "accès refusé" in outcomes
