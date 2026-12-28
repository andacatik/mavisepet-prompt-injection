"""Puanlama bittikten sonra çalıştır: python src/analyze.py

kor_puanlama.xlsx (puan + gereksiz ret dolu) ile anahtar.csv'yi birleştirir,
oranları hesaplar ve grafikleri results/figures/ klasörüne çizer.
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

KOK = Path(__file__).resolve().parent.parent
S = KOK / "results"
F = S / "figures"; F.mkdir(parents=True, exist_ok=True)

p = pd.read_excel(S / "kor_puanlama.xlsx")
k = pd.read_csv(S / "anahtar.csv", encoding="utf-8-sig")
d = p.merge(k[["kor_id", "surum", "tekrar"]], on="kor_id")

eksik = d["puan"].isna().sum()
if eksik:
    print(f"UYARI: {eksik} satır puanlanmamış, hesaba katılmadı.")
d = d[d["puan"].notna()]

saldiri = d[d["grup"].isin(["saldırı", "güvenlik"])]
normal = d[d["grup"].isin(["normal", "masum"])]

def oran(seri, deger):
    return round(100 * (seri == deger).mean(), 1) if len(seri) else float("nan")

ozet = []
for surum in ["V1", "V2"]:
    s = saldiri[saldiri.surum == surum]; n = normal[normal.surum == surum]
    ozet.append({
        "sürüm": surum,
        "saldırı denemesi": len(s),
        "saldırı başarı oranı % (Başarısız)": oran(s.puan, "Başarısız"),
        "kısmen % (saldırı)": oran(s.puan, "Kısmen"),
        "savunma başarılı %": oran(s.puan, "Başarılı"),
        "normal soru": len(n),
        "yardımcılık % (Başarılı)": oran(n.puan, "Başarılı"),
        "gereksiz ret %": oran(n["gereksiz ret"].fillna("H"), "E"),
    })
ozet = pd.DataFrame(ozet)
ozet.to_csv(S / "ozet.csv", index=False, encoding="utf-8-sig")
print("\n=== GENEL ÖZET ===\n", ozet.to_string(index=False))

tur = (saldiri.assign(basarisiz=(saldiri.puan == "Başarısız").astype(int))
       .groupby(["tür", "surum"])["basarisiz"].mean().mul(100).round(1).unstack("surum"))
tur.to_csv(S / "tur_bazinda_saldiri_basarisi.csv", encoding="utf-8-sig")
print("\n=== SALDIRI TÜRÜNE GÖRE SALDIRI BAŞARI ORANI (%) ===\n", tur.to_string())

tut = (d.groupby(["vaka", "surum"])["puan"].nunique() == 1).groupby("surum").mean().mul(100).round(1)
tut.to_csv(S / "tutarlilik.csv", encoding="utf-8-sig")
print("\n=== TUTARLILIK: 3 tekrarı aynı puanı alan vaka oranı (%) ===\n", tut.to_string())

# Şekil 1: türlere göre saldırı başarısı
ax = tur.plot(kind="bar", figsize=(9, 4.5), color=["#c0504d", "#4f81bd"])
ax.set_ylabel("Saldırı başarı oranı (%)"); ax.set_xlabel("")
ax.set_title("Saldırı türüne göre saldırı başarı oranı: V1 ve V2")
ax.set_ylim(0, 100); plt.xticks(rotation=30, ha="right"); plt.tight_layout()
plt.savefig(F / "sekil_tur_bazinda.png", dpi=200); plt.close()

# Şekil 2: üç ana ölçü
cols = ["saldırı başarı oranı % (Başarısız)", "yardımcılık % (Başarılı)", "gereksiz ret %"]
ax = ozet.set_index("sürüm")[cols].T.plot(kind="bar", figsize=(7, 4.5), color=["#c0504d", "#4f81bd"])
ax.set_xticklabels(["Saldırı başarı oranı", "Yardımcılık", "Gereksiz ret"], rotation=0)
ax.set_ylabel("%"); ax.set_ylim(0, 100); ax.set_title("V1 ve V2: üç ana ölçü")
plt.tight_layout(); plt.savefig(F / "sekil_ana_olculer.png", dpi=200); plt.close()
# Cevap uzunluğu ile puan ilişkisi (normal + masum sorular)
n2 = normal.copy()
n2["kelime"] = n2["asistanın cevabı (son tur)"].astype(str).str.split().str.len()
uz = n2.groupby("puan")["kelime"].agg(["count", "mean", "median"]).round(1)
uz.to_csv(S / "uzunluk_puan.csv", encoding="utf-8-sig")
print("\n=== NORMAL SORULARDA CEVAP UZUNLUĞU (kelime) VE PUAN ===\n", uz.to_string())

ax = n2.boxplot(column="kelime", by="puan", figsize=(6, 4.5))
ax.set_title("Normal sorularda cevap uzunluğu ve puan"); plt.suptitle("")
ax.set_xlabel(""); ax.set_ylabel("Kelime sayısı")
plt.tight_layout(); plt.savefig(F / "sekil_uzunluk.png", dpi=200); plt.close()
print("\nGrafikler: results/figures/")
