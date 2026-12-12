"""Komut satırı arayüzü."""
import argparse
from pathlib import Path

import numpy as np

from .cozucu import ac_analiz, dc_analiz
from .netlist import oku, sayiya_cevir


def bode_ciz(f, h, dosya):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (ust, alt) = plt.subplots(2, 1, sharex=True, figsize=(8, 6))
    ust.semilogx(f, 20 * np.log10(np.maximum(np.abs(h), 1e-12)))
    ust.set_ylabel("Genlik (dBV)")
    alt.semilogx(f, np.degrees(np.angle(h)))
    alt.set_ylabel("Faz (derece)")
    alt.set_xlabel("Frekans (Hz)")
    for eksen in (ust, alt):
        eksen.grid(True, which="both", alpha=0.3)
    fig.tight_layout()
    fig.savefig(dosya, dpi=120)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(prog="devresim", description="Doğrusal devre simülatörü")
    p.add_argument("netlist", type=Path)
    alt = p.add_subparsers(dest="analiz", required=True)
    alt.add_parser("dc", help="DC çalışma noktası")
    ac = alt.add_parser("ac", help="Frekans cevabı (Bode)")
    ac.add_argument("--cikis", required=True, help="çıkış düğümü")
    ac.add_argument("--bas", default="10", help="başlangıç frekansı (Hz)")
    ac.add_argument("--son", default="100k", help="bitiş frekansı (Hz)")
    ac.add_argument("--grafik", default="bode.png")
    a = p.parse_args()

    try:
        devre = oku(a.netlist.read_text(encoding="utf-8"))
        if a.analiz == "dc":
            v, i = dc_analiz(devre)
            for d, x in v.items():
                print(f"V({d}) = {x:.6g} V")
            for ad, x in i.items():
                print(f"I({ad}) = {x:.6g} A")
        else:
            bas, son = sayiya_cevir(a.bas), sayiya_cevir(a.son)
            if not 0 < bas < son:
                raise ValueError("0 < başlangıç < bitiş olmalı")
            f = np.logspace(np.log10(bas), np.log10(son), 400)
            bode_ciz(f, ac_analiz(devre, f, a.cikis), a.grafik)
            print(f"Grafik kaydedildi: {a.grafik}")
    except (OSError, ValueError) as hata:
        p.exit(1, f"Hata: {hata}\n")


if __name__ == "__main__":
    main()
