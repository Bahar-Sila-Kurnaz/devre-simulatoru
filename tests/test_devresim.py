import numpy as np
import pytest

from devresim import ac_analiz, dc_analiz, oku, sayiya_cevir


def test_degerler():
    assert sayiya_cevir("4.7k") == pytest.approx(4700)
    assert sayiya_cevir("1meg") == pytest.approx(1e6)
    assert sayiya_cevir("5m") == pytest.approx(5e-3)
    assert sayiya_cevir("100nF") == pytest.approx(1e-7)


def test_gerilim_bolucu():
    v, i = dc_analiz(oku("V1 g 0 12\nR1 g c 10k\nR2 c 0 4.7k"))
    assert v["c"] == pytest.approx(12 * 4.7 / 14.7)
    assert i["V1"] == pytest.approx(-12 / 14700)


def test_akim_kaynagi():
    v, _ = dc_analiz(oku("I1 0 a 2m\nR1 a 0 1k"))
    assert v["a"] == pytest.approx(2.0)


def test_dc_bobin_kisa_devre():
    v, i = dc_analiz(oku("V1 g 0 5\nR1 g a 1k\nL1 a 0 10m"))
    assert v["a"] == pytest.approx(0)
    assert i["L1"] == pytest.approx(5e-3)


def test_rc_kesim_frekansi():
    devre = oku("V1 g 0 1\nR1 g c 1k\nC1 c 0 100n")
    fc = 1 / (2 * np.pi * 1e3 * 100e-9)
    h = ac_analiz(devre, [fc], "c")[0]
    assert abs(h) == pytest.approx(1 / np.sqrt(2))
    assert np.degrees(np.angle(h)) == pytest.approx(-45)


def test_rlc_rezonans():
    devre = oku("V1 g 0 1\nL1 g a 10m\nC1 a c 100n\nR1 c 0 100")
    f0 = 1 / (2 * np.pi * np.sqrt(10e-3 * 100e-9))
    assert abs(ac_analiz(devre, [f0], "c")[0]) == pytest.approx(1)


@pytest.mark.parametrize("metin", ["", "X1 a 0 1", "R1 a 0 -5", "R1 a 0 abc",
                                   "R1 a 0 1\nr1 a 0 1"])
def test_hatali_netlist(metin):
    with pytest.raises(ValueError):
        oku(metin)


@pytest.mark.parametrize("metin", ["R1 a b 1k", "V1 a 0 1\nV2 a 0 2", "V1 a 0 1\nC1 a b 1n"])
def test_cozulemeyen_devre(metin):
    with pytest.raises(ValueError):
        dc_analiz(oku(metin))
