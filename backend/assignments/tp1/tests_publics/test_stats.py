import pytest
from stats import filtrer_valides, mediane, mention, moyenne


def test_moyenne_simple():
    assert moyenne([10, 14, 16]) == pytest.approx(40 / 3)


def test_mediane_impaire_et_paire():
    assert mediane([15, 5, 10]) == 10
    assert mediane([10, 20, 14, 16]) == 15


def test_filtrer_valides():
    assert filtrer_valides([-5, 0, 12, 20, 22]) == [0, 12, 20]


def test_mentions():
    assert mention(17) == "Très bien"
    assert mention(14.5) == "Bien"
    assert mention(12) == "Assez bien"
    assert mention(10) == "Passable"
    assert mention(8) == "Ajourné"
