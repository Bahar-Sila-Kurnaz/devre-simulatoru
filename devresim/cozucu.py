"""Modifiye Düğüm Analizi (MNA) çözücüsü.

Bilinmeyenler: düğüm gerilimleri ve gerilim kaynağı / bobin akımları.
DC analizde kondansatör açık devre, bobin kısa devredir.
"""
import numpy as np

TOPRAK = "0"


def coz(elemanlar, omega):
    """Verilen açısal frekansta devreyi çözer. {düğüm: gerilim}, {eleman: akım} döndürür."""
    dugumler = sorted({d for e in elemanlar for d in (e.arti, e.eksi)} - {TOPRAK})
    if not any(TOPRAK in (e.arti, e.eksi) for e in elemanlar):
        raise ValueError("Devrede toprak (0) düğümü yok")
    kollar = [e for e in elemanlar if e.tur in "VL"]
    n = len(dugumler)
    boyut = n + len(kollar)
    A = np.zeros((boyut, boyut), dtype=complex)
    b = np.zeros(boyut, dtype=complex)
    indis = {d: i for i, d in enumerate(dugumler)}

    for e in elemanlar:
        i, j = indis.get(e.arti), indis.get(e.eksi)
        if e.tur in "RC":
            y = 1 / e.deger if e.tur == "R" else 1j * omega * e.deger
            if i is not None:
                A[i, i] += y
            if j is not None:
                A[j, j] += y
            if i is not None and j is not None:
                A[i, j] -= y
                A[j, i] -= y
        elif e.tur == "I":
            # Pozitif akım, kaynağın içinden artı uçtan eksi uca akar.
            if i is not None:
                b[i] -= e.deger
            if j is not None:
                b[j] += e.deger

    for k, e in enumerate(kollar):
        satir = n + k
        for dugum, isaret in ((e.arti, 1), (e.eksi, -1)):
            i = indis.get(dugum)
            if i is not None:
                A[i, satir] += isaret
                A[satir, i] += isaret
        if e.tur == "V":
            b[satir] = e.deger
        else:
            A[satir, satir] -= 1j * omega * e.deger

    if boyut and np.linalg.matrix_rank(A) < boyut:
        raise ValueError("Devre çözülemiyor: boşta düğüm veya gerilim kaynağı/bobin döngüsü var")
    x = np.linalg.solve(A, b)

    gerilimler = {TOPRAK: 0j, **{d: x[i] for d, i in indis.items()}}
    akimlar = {e.ad: x[n + k] for k, e in enumerate(kollar)}
    for e in elemanlar:
        fark = gerilimler[e.arti] - gerilimler[e.eksi]
        if e.tur == "R":
            akimlar[e.ad] = fark / e.deger
        elif e.tur == "C":
            akimlar[e.ad] = fark * 1j * omega * e.deger
        elif e.tur == "I":
            akimlar[e.ad] = complex(e.deger)
    return gerilimler, akimlar


def dc_analiz(elemanlar):
    gerilimler, akimlar = coz(elemanlar, 0.0)
    return ({d: float(v.real) for d, v in gerilimler.items()},
            {a: float(i.real) for a, i in akimlar.items()})


def ac_analiz(elemanlar, frekanslar, cikis):
    """Her frekansta çıkış düğümünün fazör gerilimini döndürür."""
    if cikis != TOPRAK and not any(cikis in (e.arti, e.eksi) for e in elemanlar):
        raise ValueError(f"Devrede {cikis!r} adlı düğüm yok")
    return np.array([coz(elemanlar, 2 * np.pi * f)[0][cikis] for f in frekanslar])
