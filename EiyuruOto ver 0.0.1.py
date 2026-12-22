import os, wave, struct, zipfile
import tkinter as tk
from tkinter import filedialog, messagebox

diller = {
    "EN": {"folder": "Select Folder", "zip": "Select ZIP (ini only)", "done_t": "Done", "done_m": "oto.ini saved ({} files)."},
    "TR": {"folder": "Klasör Seç", "zip": "ZIP Seç (sadece ini)", "done_t": "Tamamlandı", "done_m": "oto.ini kaydedildi ({} dosya)."},
    "JA": {"folder": "フォルダを選択", "zip": "ZIPを選択 (iniのみ)", "done_t": "完了", "done_m": "oto.iniを保存しました ({}個)。"},
    "AR": {"folder": "اختر مجلد", "zip": "اختر ZIP (ini فقط)", "done_t": "تم", "done_m": "تم حفظ oto.ini ({} ملف)."}
}
aktif_dil = "EN"

def dil_degistir(kod):
    global aktif_dil
    aktif_dil = kod
    btn_klasor.config(text=diller[kod]["folder"])
    btn_zip.config(text=diller[kod]["zip"])
    for k, b in dil_butonlari.items():
        b.config(bg="#db2777" if k == kod else "#27272a")

def pcm_analiz(sr, n, sw, ch, raw_data):
    if sw != 2 or n == 0:
        return 0.0, -100.0
    try:
        data = struct.unpack(f"<{n * ch}h", raw_data)[::ch]
        esik = max(abs(x) for x in data) * 0.04
        if esik > 0:
            aktif = [i for i, v in enumerate(data) if abs(v) > esik]
            if aktif:
                offset = max(0.0, (aktif[0] / sr) * 1000 - 15)
                cutoff = -max(10.0, ((len(data) - aktif[-1]) / sr) * 1000 - 15)
                return offset, cutoff
    except Exception:
        pass
    return 0.0, -100.0

def klasor_islem():
    yol = filedialog.askdirectory()
    if not yol: return
    
    toplam = 0
    for kok, _, dosyalar in os.walk(yol):
        wavlar = sorted([d for d in dosyalar if d.lower().endswith(".wav") and not d.startswith("._")])
        if not wavlar: continue
        
        satirlar = []
        for d in wavlar:
            alias = os.path.splitext(d)[0]
            offset, cutoff = 0.0, -100.0
            try:
                with wave.open(os.path.join(kok, d), 'rb') as wf:
                    offset, cutoff = pcm_analiz(wf.getframerate(), wf.getnframes(), wf.getsampwidth(), wf.getnchannels(), wf.readframes(wf.getnframes()))
            except Exception:
                pass
            satirlar.append(f"{d}={alias},{offset:.2f},110.00,{cutoff:.2f},45.00,15.00")
            toplam += 1

        with open(os.path.join(kok, "oto.ini"), "w", encoding="utf-8") as f:
            f.write("\n".join(satirlar) + "\n")

    messagebox.showinfo(diller[aktif_dil]["done_t"], diller[aktif_dil]["done_m"].format(toplam))

def zip_islem():
    zip_yol = filedialog.askopenfilename(filetypes=[("ZIP", "*.zip")])
    if not zip_yol: return
    
    satirlar = []
    toplam = 0
    with zipfile.ZipFile(zip_yol, 'r') as z:
        wav_yollari = sorted([f for f in z.namelist() if f.lower().endswith(".wav") and not os.path.basename(f).startswith("._")])
        for ic_yol in wav_yollari:
            dosya_adi = os.path.basename(ic_yol)
            alias = os.path.splitext(dosya_adi)[0]
            offset, cutoff = 0.0, -100.0
            try:
                with z.open(ic_yol) as zf:
                    with wave.open(zf, 'rb') as wf:
                        offset, cutoff = pcm_analiz(wf.getframerate(), wf.getnframes(), wf.getsampwidth(), wf.getnchannels(), wf.readframes(wf.getnframes()))
            except Exception:
                pass
            satirlar.append(f"{dosya_adi}={alias},{offset:.2f},110.00,{cutoff:.2f},45.00,15.00")
            toplam += 1

    if satirlar:
        hedef_ini = os.path.join(os.path.dirname(zip_yol), "oto.ini")
        with open(hedef_ini, "w", encoding="utf-8") as f:
            f.write("\n".join(satirlar) + "\n")

    messagebox.showinfo(diller[aktif_dil]["done_t"], diller[aktif_dil]["done_m"].format(toplam))

app = tk.Tk()
app.configure(bg="#111111")

ust_bar = tk.Frame(app, bg="#111111")
ust_bar.pack(pady=25)

dil_butonlari = {}
for kod in ["EN", "TR", "JA", "AR"]:
    b = tk.Button(
        ust_bar, text=kod, font=("sans-serif", 11, "bold"),
        bg="#db2777" if kod == "EN" else "#27272a", fg="white",
        activebackground="#f472b6", activeforeground="white",
        bd=0, padx=14, pady=6, command=lambda k=kod: dil_degistir(k)
    )
    b.pack(side="left", padx=5)
    dil_butonlari[kod] = b

orta_alan = tk.Frame(app, bg="#111111")
orta_alan.place(relx=0.5, rely=0.5, anchor="center")

btn_klasor = tk.Button(
    orta_alan, text=diller["EN"]["folder"], font=("sans-serif", 15, "bold"),
    bg="#ec4899", fg="white", activebackground="#db2777", activeforeground="white",
    bd=0, width=22, pady=15, command=klasor_islem
)
btn_klasor.pack(pady=10)

btn_zip = tk.Button(
    orta_alan, text=diller["EN"]["zip"], font=("sans-serif", 15, "bold"),
    bg="#f472b6", fg="white", activebackground="#db2777", activeforeground="white",
    bd=0, width=22, pady=15, command=zip_islem
)
btn_zip.pack(pady=10)

app.mainloop()
