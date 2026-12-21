import pytest
from stats import moyenne


def test_moyenne_ignore_none():
    assert moyenne([10, None, 20]) == pytest.approx(15.0)


def test_moyenne_ignore_plusieurs_none():
    assert moyenne([None, 12, None, 18, None]) == pytest.approx(15.0)


def test_moyenne_que_des_none_leve_value_error():
    with pytest.raises(ValueError):
        moyenne([None, None])


def test_moyenne_liste_vide_leve_value_error():
    with pytest.raises(ValueError):
        moyenne([])
