# Devre Simülatörü

SPICE benzeri netlist okuyup doğrusal devreleri **Modifiye Düğüm Analizi (MNA)** ile çözen küçük bir Python aracı.

![RLC bant geçiren filtrenin Bode grafiği](docs/bode_rlc.png)

## Özellikler

- R, L, C, bağımsız gerilim ve akım kaynakları
- DC çalışma noktası analizi
- AC frekans taraması ve Bode grafiği
- Mühendislik gösterimi (`4.7k`, `100n`, `1meg`)

## Kurulum

```bash
pip install -r requirements.txt
```

## Kullanım

```bash
python -m devresim ornekler/gerilim_bolucu.cir dc
python -m devresim ornekler/rlc_bant_geciren.cir ac --cikis cikis --bas 100 --son 100k
```

Netlist biçimi: `AD düğüm+ düğüm- değer`. Toprak düğümü `0`'dır.

## Yöntem

Her düğüm için Kirchhoff akım yasası yazılır; gerilim kaynağı ve bobin akımları ek bilinmeyen olarak eklenir.
Oluşan `A·x = b` sistemi her frekansta karmaşık sayılarla çözülür. DC analiz `ω = 0` durumudur.

## Testler

```bash
python -m pytest
```

Sonuçlar, gerilim bölücü, RC kesim frekansı ve RLC rezonansı gibi analitik çözümlerle karşılaştırılır.

## Sınırlamalar

Diyot, transistör gibi doğrusal olmayan elemanlar ve zaman domeni analizi henüz desteklenmiyor.
