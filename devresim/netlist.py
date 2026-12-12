"""SPICE benzeri netlist okuyucu."""
import math
import re
from dataclasses import dataclass

# SPICE kuralı: büyük/küçük harf fark etmez, "m" mili, "meg" megadır.
CARPANLAR = {"meg": 1e6, "f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6,
             "m": 1e-3, "k": 1e3, "g": 1e9, "t": 1e12}
SAYI = re.compile(r"^([+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?)(meg|[fpnumkgt])?(?:hz|ohm|f|h|v|a)?$", re.I)
TURLER = "RCLVI"


@dataclass(frozen=True)
class Eleman:
    ad: str
    arti: str
    eksi: str
    deger: float

    @property
    def tur(self):
        return self.ad[0].upper()


def sayiya_cevir(metin):
    """'4.7k', '100n', '1meg' gibi değerleri sayıya çevirir."""
    eslesme = SAYI.match(metin.strip())
    if not eslesme:
        raise ValueError(f"Geçersiz değer: {metin!r}")
    taban, ek = eslesme.groups()
    deger = float(taban) * CARPANLAR.get((ek or "").lower(), 1.0)
    if not math.isfinite(deger):
        raise ValueError(f"Geçersiz değer: {metin!r}")
    return deger


def oku(metin):
    """Netlist metnini eleman listesine çevirir. '*' ile başlayan satır yorumdur."""
    elemanlar, adlar = [], set()
    for no, satir in enumerate(metin.splitlines(), 1):
        satir = satir.split(";")[0].strip()
        if not satir or satir.startswith("*"):
            continue
        parcalar = satir.split()
        if len(parcalar) != 4:
            raise ValueError(f"Satır {no}: 'AD düğüm+ düğüm- değer' bekleniyor")
        ad, arti, eksi, ham = parcalar
        if ad[0].upper() not in TURLER:
            raise ValueError(f"Satır {no}: desteklenmeyen eleman {ad!r}")
        if ad.upper() in adlar:
            raise ValueError(f"Satır {no}: {ad!r} iki kez tanımlanmış")
        deger = sayiya_cevir(ham)
        if ad[0].upper() in "RCL" and deger <= 0:
            raise ValueError(f"Satır {no}: {ad!r} değeri pozitif olmalı")
        adlar.add(ad.upper())
        elemanlar.append(Eleman(ad, arti, eksi, deger))
    if not elemanlar:
        raise ValueError("Netlist boş")
    return elemanlar
