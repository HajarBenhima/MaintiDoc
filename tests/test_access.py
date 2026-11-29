"""Droits d'accès (sans base de données ni LLM)."""
import pytest
from llama_index.core.vector_stores import FilterOperator

from maintidoc.access import (ADMIN, AccessError, can_read, catalogue, check_ids,
                              document_metadata, user_groups, users)
from maintidoc.retrieval.search import build_filters


def test_catalogue_documents_have_groups():
    for doc, entry in catalogue().items():
        assert entry.get("access_groups"), doc
        assert entry.get("equipment_type") and entry.get("version"), doc


def test_admin_always_added():
    meta = document_metadata("pentair_pompe_centrifuge_F00637")
    assert ADMIN in meta["access_groups"] and "maint_pompes" in meta["access_groups"]
    assert meta["equipment_type"] == "pompe_centrifuge"


def test_unknown_document_is_admin_only():
    meta = document_metadata("document_inconnu")
    assert meta["access_groups"] == [ADMIN]


def test_unknown_user_is_refused():
    with pytest.raises(AccessError):
        user_groups("intrus")


@pytest.mark.parametrize("user, doc, expected", [
    ("tech_pompes", "pentair_pompe_centrifuge_F00637", True),
    ("tech_pompes", "gardner_denver_compresseur_K75-100B", False),
    ("tech_pompes", "attention_is_all_you_need", False),
    ("tech_compresseurs", "gardner_denver_compresseur_K75-100B", True),
    ("tech_compresseurs", "pentair_pompe_centrifuge_F00637", False),
    ("responsable", "pentair_pompe_centrifuge_F00637", True),
    ("responsable", "gardner_denver_compresseur_K75-100B", True),
    ("responsable", "attention_is_all_you_need", False),
    ("chercheur", "attention_is_all_you_need", True),
    ("chercheur", "pentair_pompe_centrifuge_F00637", False),
    ("admin", "attention_is_all_you_need", True),
    ("admin", "gardner_denver_compresseur_K75-100B", True),
])
def test_access_matrix(user, doc, expected):
    assert can_read(user_groups(user), document_metadata(doc)["access_groups"]) is expected


def test_every_profile_has_groups():
    for user in users():
        assert user_groups(user)


@pytest.mark.parametrize("value", [
    "x') OR ('1'='1",          # injection SQL dans le filtre IN
    "a'; DROP TABLE data_maintidoc_text; --",
    "groupe avec espace",
    "",
])
def test_filter_values_are_validated(value):
    with pytest.raises(AccessError):
        check_ids([value], "valeur")
    with pytest.raises(AccessError):
        build_filters(doc_names=[value])
    with pytest.raises(AccessError):
        build_filters(groups=[value])


def test_group_filter_uses_any_operator():
    f = build_filters(type_="table", groups=["maint_pompes"])
    by_key = {x.key: x for x in f.filters}
    assert by_key["access_groups"].operator == FilterOperator.ANY
    assert by_key["access_groups"].value == ["maint_pompes"]
    assert build_filters() is None
