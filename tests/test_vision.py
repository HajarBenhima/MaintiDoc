"""Contrôle de qualité des photos et demande de précision (sans VLM)."""
import numpy as np
import pytest
from PIL import Image, ImageFilter

from maintidoc.schemas import PhotoAnalysis
from maintidoc.vision import analyze
from maintidoc.vision.quality import measure, problems


def _save(tmp_path, img, name):
    p = tmp_path / name
    img.save(p)
    return str(p)


@pytest.fixture
def sharp(tmp_path):
    """Damier 640x480 : beaucoup de contours nets, luminosité moyenne."""
    yy, xx = np.mgrid[0:480, 0:640]
    a = (((xx // 20) + (yy // 20)) % 2 * 200 + 25).astype("uint8")
    return Image.fromarray(a).convert("RGB")


def test_photo_nette_acceptee(tmp_path, sharp):
    assert problems(measure(_save(tmp_path, sharp, "nette.png"))) == []


def test_photo_floue_sombre_petite(tmp_path, sharp):
    floue = sharp.filter(ImageFilter.GaussianBlur(15))
    sombre = sharp.point(lambda v: v // 12)
    petite = sharp.crop((0, 0, 150, 120))
    assert "la photo est floue" in problems(measure(_save(tmp_path, floue, "f.png")))
    assert "la photo est trop sombre" in problems(measure(_save(tmp_path, sombre, "s.png")))
    assert "la photo est trop petite" in problems(measure(_save(tmp_path, petite, "p.png")))


def test_photo_inexploitable_sans_appel_au_vlm(tmp_path, sharp, monkeypatch):
    class NoCall:
        def chat(self, **_):
            raise AssertionError("le VLM ne doit pas être appelé")
    monkeypatch.setattr(analyze, "_client", NoCall())
    a = analyze.analyze_photo(_save(tmp_path, sharp.filter(ImageFilter.GaussianBlur(15)), "f.png"))
    assert not a.usable and "floue" in a.problem
    assert "autre photo" in analyze.clarification(a)


def test_equipement_inconnu_inexploitable(tmp_path, sharp, monkeypatch):
    class FakeVLM:
        def chat(self, **_):
            return {"message": {"content": PhotoAnalysis(equipment_type="inconnu")
                                .model_dump_json(exclude={"quality"})}}
    monkeypatch.setattr(analyze, "_client", FakeVLM())
    a = analyze.analyze_photo(_save(tmp_path, sharp, "n.png"))
    assert not a.usable and a.problem


def test_schema_vlm_sans_mesures():
    s = PhotoAnalysis.vlm_schema()
    assert "quality" not in s["properties"] and "equipment_type" in s["required"]
