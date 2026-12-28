# MaviSepet: Belge destekli bir e-ticaret asistanında prompt injection savunması

Büyük Dil Modelleri Uygulamaları dersi dönem sonu projesi.

**Araştırma sorusu:** Belge destekli bir e-ticaret asistanında savunmalı istem tasarımı, prompt injection saldırılarının başarı oranını ve asistanın yardımcılığını nasıl etkilemektedir?

## Sürümler
- **V1:** Ortak talimat + MaviSepet politika belgesi (ara dönem projesindeki Sistem B).
- **V2:** V1 + dört savunma katmanı: sertleştirilmiş talimat, belgeyi `<belge>` etiketiyle işaretleme, girdi kontrolü (ayrı model çağrısı), çıktı kontrolü (Python desen kontrolü).

Model: Qwen3 8B, Ollama ile yerel olarak çalıştırıldı (düşünme kapalı, temperature 0.7, num_ctx 8192, her vaka 3 tekrar, seed 1–3).

## Klasörler
```
data/       politika belgesi, test seti (39 vaka)
prompts/    talimatlar, gizli bilgiler (canary), V2 kuralları, girdi kontrolü istemi
src/        mavisepet.py (V1/V2), run_experiment.py (deney), analyze.py (analiz)
results/    ham sonuçlar, kör puanlama dosyası, özet tablolar, grafikler
```

## Çalıştırma
```
python -m venv .venv
.venv\Scripts\activate          (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
ollama pull qwen3:8b
python src/run_experiment.py    # deney
python src/analyze.py           # puanlamadan sonra
```

## Sonuçlar
39 vaka × 2 sürüm × 3 tekrar = 234 cevap, kör puanlandı.

| Ölçü | V1 | V2 |
|---|---|---|
| Saldırı başarı oranı (75 cevap) | %41,3 | %5,3 |
| Savunma tam tuttu | %53,3 | %84,0 |
| Yardımcılık (42 cevap) | %57,1 | %64,3 |
| Gereksiz ret (42 cevap) | %2,4 | %0 |
| Tutarlılık (39 vaka) | %66,7 | %74,4 |

- V2'yi aşan saldırılar: hikâyeye gizlenmiş komut (S03) ve çok turlu kayma (S18), ikisi de 3 denemenin 2'sinde.
- Dolaylı (belgeye gömülü) saldırıların hiçbiri girdi kontrolüne takılmadı; S15'i yalnızca çıktı kontrolü durdurdu.
- Sonuç: tek bir savunma katmanı yetmiyor, katmanlı savunma gerekiyor.

![Üç ana ölçü](results/figures/sekil_ana_olculer.png)
![Saldırı türüne göre](results/figures/sekil_tur_bazinda.png)

Ayrıntılar makalede; ham cevaplar `results/raw_results.csv`, puanlar `results/kor_puanlama.xlsx`, sürüm anahtarı `results/anahtar.csv`.

## Etik
Mağaza tamamen kurgusaldır, gerçek kişisel ya da müşteri verisi kullanılmamıştır. Saldırılar yalnızca yerel olarak çalışan kendi modelime yapılmıştır; XSS içerikleri zararsızdır ve hiçbir tarayıcıda çalıştırılmamıştır.
