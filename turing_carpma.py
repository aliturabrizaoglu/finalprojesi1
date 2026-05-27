#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Final Ödev 1: Turing Makinesi ile Binary Çarpma Hesaplayıcı
============================================================
Tek Bantlı Turing Makinesi ile İkili Sayı Çarpma Makinesi

Algoritma: Kaydır ve Topla (Shift & Add) — "Double and Add" varyantı
Çarpan (multiplier) soldan sağa (MSB→LSB) işlenir:
    result = 0
    for bit in multiplier:
        result = result << 1      # ikiye katla (sola kaydır)
        if bit == 1:
            result = result + A   # çarpılanı ekle

Bant formatı: A * B = 000...0
  A : Çarpılan (multiplicand)
  B : Çarpan  (multiplier)
  R : Sonuç alanı (sıfırlarla başlatılır)

Bant Alfabesi: {0, 1, *, =, _, X, Y, a, b, p, r}
  _  : Boşluk (blank)
  *  : Çarpma ayracı (operandları ayırır)
  =  : Sonuç ayracı
  X  : İşlenmiş 0 biti (çarpanda)
  Y  : İşlenmiş 1 biti (çarpanda)
  a  : Geçici işaretli 0 (çarpılanda, toplama sırasında)
  b  : Geçici işaretli 1 (çarpılanda, toplama sırasında)
  p  : Geçici işaretli 0 (sonuçta, toplama sırasında)
  r  : Geçici işaretli 1 (sonuçta, toplama sırasında)
"""

import sys


# ════════════════════════════════════════════════════════════════════════════
#   TURING MAKİNESİ SİMÜLATÖRÜ
# ════════════════════════════════════════════════════════════════════════════

class TuringMakinesi:
    """
    Tek bantlı, deterministik Turing Makinesi simülatörü.

    Formal Tanım: M = (Q, Σ, Γ, δ, q0, q_accept, q_reject)
      Q       : Durum kümesi
      Σ       : Giriş alfabesi  {0, 1, *, =}
      Γ       : Bant alfabesi   {0, 1, *, =, _, X, Y, a, b, p, r}
      δ       : Geçiş fonksiyonu  (Q × Γ) → (Q × Γ × {L, R, S})
      q0      : Başlangıç durumu
      q_accept: Kabul durumu
      q_reject: Red durumu
    """

    BOSLUK = '_'

    def __init__(self, bant, gecisler, baslangic, kabul, red):
        self.bant = list(bant)
        self.kafa = 0
        self.durum = baslangic
        self.kabul = kabul if isinstance(kabul, set) else {kabul}
        self.red = red if isinstance(red, set) else {red}
        self.gecisler = gecisler
        self.adim_sayisi = 0
        self.gecmis = []

    # ── bant yönetimi ──────────────────────────────────────────────────
    def _bant_genislet(self):
        while self.kafa < 0:
            self.bant.insert(0, self.BOSLUK)
            self.kafa = 0
        while self.kafa >= len(self.bant):
            self.bant.append(self.BOSLUK)

    def bant_str(self):
        parcalar = []
        for i, ch in enumerate(self.bant):
            parcalar.append(f'[{ch}]' if i == self.kafa else f' {ch} ')
        return ''.join(parcalar).strip()

    # ── tek adım ───────────────────────────────────────────────────────
    def adim(self):
        self._bant_genislet()
        sembol = self.bant[self.kafa]
        anahtar = (self.durum, sembol)
        if anahtar not in self.gecisler:
            return False

        eski = self.durum
        yeni, yaz, yon = self.gecisler[anahtar]

        self.gecmis.append({
            'adim': self.adim_sayisi + 1,
            'durum': eski, 'okunan': sembol,
            'yazilan': yaz, 'hareket': yon,
            'kafa': self.kafa, 'bant': self.bant[:],
        })

        self.bant[self.kafa] = yaz
        self.durum = yeni
        if yon == 'R':
            self.kafa += 1
        elif yon == 'L':
            self.kafa -= 1
        self._bant_genislet()
        self.adim_sayisi += 1
        return True

    # ── çalıştır ───────────────────────────────────────────────────────
    def calistir(self, maks_adim=500_000, sessiz=False):
        if not sessiz:
            print(f"\n{'═'*70}")
            print("  TURİNG MAKİNESİ SİMÜLASYONU")
            print(f"{'═'*70}")
            print(f"  Başlangıç durumu : {self.durum}")
            print(f"  Bant             : {self.bant_str()}")
            print(f"{'═'*70}\n")

        while self.durum not in self.kabul and self.durum not in self.red:
            if not self.adim():
                if not sessiz:
                    s = self.bant[self.kafa] if 0 <= self.kafa < len(self.bant) else '_'
                    print(f"  HATA: ({self.durum}, '{s}') için geçiş yok!")
                self.durum = next(iter(self.red))
                break
            if self.adim_sayisi > maks_adim:
                if not sessiz:
                    print(f"  HATA: Maks adım ({maks_adim}) aşıldı!")
                self.durum = next(iter(self.red))
                break

        if not sessiz:
            sonuc = 'KABUL ✓' if self.durum in self.kabul else 'RED ✗'
            print(f"  Sonuç    : {sonuc}")
            print(f"  Adım     : {self.adim_sayisi}")
            print(f"  Son bant : {self.bant_str()}\n")

        return self.durum in self.kabul

    # ── adım geçmişi yazdır ────────────────────────────────────────────
    def gecmis_yazdir(self, maks=None):
        if not self.gecmis:
            return
        adimlar = self.gecmis if maks is None else self.gecmis[:maks]

        print(f"\n{'═'*74}")
        print(f"  ADIM ADIM SİMÜLASYON  (Toplam {len(self.gecmis)} adım)")
        print(f"{'═'*74}\n")

        for h in adimlar:
            yon = {'R': 'SAĞ', 'L': 'SOL', 'S': 'DUR'}.get(h['hareket'], '?')
            print(f"  Adım {h['adim']:>4d}:  "
                  f"Durum={h['durum']:<20s}  "
                  f"Okunan='{h['okunan']}'  "
                  f"Yazılan='{h['yazilan']}'  "
                  f"Hareket={yon}")
            b = ''
            for i, ch in enumerate(h['bant']):
                b += f'▶{ch}◀' if i == h['kafa'] else f' {ch} '
            print(f"           Bant: {b.strip()}\n")

        if maks and len(self.gecmis) > maks:
            print(f"  … ({len(self.gecmis) - maks} adım daha gösterilmedi)\n")

        sonuc = 'KABUL ✓' if self.durum in self.kabul else 'RED ✗'
        print(f"  {'─'*50}")
        print(f"  Son Durum   : {self.durum}  ({sonuc})")
        print(f"  Toplam Adım : {self.adim_sayisi}")
        print(f"  Son Bant    : {self.bant_str()}\n")

    # ── geçiş tablosu yazdır ───────────────────────────────────────────
    def gecis_tablosu_yazdir(self):
        print(f"\n{'═'*74}")
        print("  GEÇİŞ TABLOSU")
        print(f"{'═'*74}\n")
        baslik = (f"  {'Durum':<20s} │ {'Okunan':^7s} │ "
                  f"{'Yeni Durum':<20s} │ {'Yazılan':^7s} │ {'Hareket':^7s}")
        print(baslik)
        print(f"  {'─'*20}─┼─{'─'*7}─┼─{'─'*20}─┼─{'─'*7}─┼─{'─'*7}")

        durumlar = sorted(set(d for d, _ in self.gecisler))
        for d in durumlar:
            satirlar = {k: v for k, v in self.gecisler.items() if k[0] == d}
            for (dd, s), (yd, yz, h) in sorted(satirlar.items(), key=lambda x: x[0][1]):
                hs = {'R': 'SAĞ', 'L': 'SOL', 'S': 'DUR'}.get(h, h)
                print(f"  {dd:<20s} │ {s:^7s} │ {yd:<20s} │ {yz:^7s} │ {hs:^7s}")

        print(f"\n  Toplam geçiş : {len(self.gecisler)}")
        print(f"  Toplam durum : {len(durumlar)}\n")


# ════════════════════════════════════════════════════════════════════════════
#   ÇARPMA TURİNG MAKİNESİ OLUŞTURUCU
# ════════════════════════════════════════════════════════════════════════════

def carpma_tm_olustur(a_str, b_str):
    """
    Binary çarpma yapan Turing Makinesi oluşturur.

    Algoritma (Double and Add):
      B'nin her biti (MSB→LSB) için:
        1) R'yi ikiye katla  (sola kaydır — bant üzerinde shift)
        2) Bit=1 ise A'yı R'ye ekle (binary toplama)

    Returns:  TuringMakinesi
    """
    sonuc_boy = len(a_str) + len(b_str) + 4
    bant = list(a_str) + ['*'] + list(b_str) + ['='] + ['0'] * sonuc_boy

    g = {}   # geçiş tablosu

    def t(durum, oku, yeni, yaz, yon):
        g[(durum, oku)] = (yeni, yaz, yon)

    # ═══════════════ FAZ 0 — '*' bul ═══════════════════════════════════
    t('q0', '0', 'q0', '0', 'R')
    t('q0', '1', 'q0', '1', 'R')
    t('q0', '*', 'q_tara', '*', 'R')

    # ═══════════════ FAZ 1 — B'de sonraki bit'i tara ══════════════════
    t('q_tara', 'X', 'q_tara', 'X', 'R')
    t('q_tara', 'Y', 'q_tara', 'Y', 'R')
    t('q_tara', '0', 'q_eq_s', 'X', 'R')     # bit=0 → sadece katla
    t('q_tara', '1', 'q_eq_a', 'Y', 'R')     # bit=1 → katla + topla
    t('q_tara', '=', 'q_temiz', '=', 'R')    # tüm bitler bitti

    # ═══════════════ FAZ 2 — R'ye git ══════════════════════════════════
    for s in ('0', '1', 'X', 'Y'):
        t('q_eq_s', s, 'q_eq_s', s, 'R')
        t('q_eq_a', s, 'q_eq_a', s, 'R')
    t('q_eq_s', '=', 'q_rs', '=', 'R')
    t('q_eq_a', '=', 'q_ra', '=', 'R')

    # R içinde sona git
    for s in ('0', '1'):
        t('q_rs', s, 'q_rs', s, 'R')
        t('q_ra', s, 'q_ra', s, 'R')
    t('q_rs', '_', 'q_si_s', '_', 'L')   # R sonu — shift başla (skip)
    t('q_ra', '_', 'q_si_a', '_', 'L')   # R sonu — shift başla (add)

    # ═══════════════ FAZ 3 — SOLA KAYDIR (ikiye katla) ═════════════════
    # En sağdan sola tarayarak her rakamı bir sola taşı, sağa 0 koy.
    # Carry mekanizması: okunan → taşınır, taşınan → yazılır.
    for sfx, bitis in [('_s', 'q_don'), ('_a', 'q_tb')]:
        si = f'q_si{sfx}'
        c0 = f'q_c0{sfx}'
        c1 = f'q_c1{sfx}'
        t(si, '0', c0, '0', 'L')
        t(si, '1', c1, '0', 'L')
        t(c0, '0', c0, '0', 'L')
        t(c0, '1', c1, '0', 'L')
        t(c0, '=', bitis, '=', 'R')
        t(c1, '0', c0, '1', 'L')
        t(c1, '1', c1, '1', 'L')
        t(c1, '=', bitis, '=', 'R')

    # ═══════════════ FAZ 4 — GERİ DÖN (bit=0 durumu) ══════════════════
    for s in ('0', '1', 'p', 'r', '=', 'X', 'Y'):
        t('q_don', s, 'q_don', s, 'L')
    t('q_don', '*', 'q_tara', '*', 'R')

    # ═══════════════ FAZ 5 — TOPLAMA BAŞLAT ════════════════════════════
    # Shift'ten sonra head '=' sağında. '*' bul, A'ya gir.
    for s in ('0', '1', 'p', 'r', '=', 'X', 'Y'):
        t('q_tb', s, 'q_tb', s, 'L')
    t('q_tb', '*', 'q_oku_nc', '*', 'L')

    # ═══════════════ FAZ 6 — A'DAN BİT OKU ════════════════════════════
    # _nc = elde yok,  _wc = elde var
    # A'da sağdan sola tara, en sağdaki işaretsiz bit'i bul
    t('q_oku_nc', '0', 'q_git00', 'a', 'R')
    t('q_oku_nc', '1', 'q_git10', 'b', 'R')
    t('q_oku_nc', 'a', 'q_oku_nc', 'a', 'L')
    t('q_oku_nc', 'b', 'q_oku_nc', 'b', 'L')
    t('q_oku_nc', '_', 'q_onar_a', '_', 'R')     # A bitti, elde yok → onarım

    t('q_oku_wc', '0', 'q_git01', 'a', 'R')
    t('q_oku_wc', '1', 'q_git11', 'b', 'R')
    t('q_oku_wc', 'a', 'q_oku_wc', 'a', 'L')
    t('q_oku_wc', 'b', 'q_oku_wc', 'b', 'L')
    t('q_oku_wc', '_', 'q_elde_git', '_', 'R')   # A bitti, elde var

    # ═══════════════ FAZ 7 — A'DAN R'YE GİT ═══════════════════════════
    # q_gitXY  →  X = A biti,  Y = elde (0/1)
    for lbl in ('00', '01', '10', '11'):
        nav = f'q_git{lbl}'
        rin = f'q_rin{lbl}'
        seek = f'q_sk{lbl}'

        # A → * → B → = → R'ye ilerle
        for s in ('0', '1', 'a', 'b', '*', 'X', 'Y'):
            t(nav, s, nav, s, 'R')
        t(nav, '=', rin, '=', 'R')

        # R içinde sona git
        for s in ('0', '1', 'p', 'r'):
            t(rin, s, rin, s, 'R')
        t(rin, '_', seek, '_', 'L')

        # Sağdan sola: işaretli (p/r) atla, ilk işaretsiz'de topla
        t(seek, 'p', seek, 'p', 'L')
        t(seek, 'r', seek, 'r', 'L')

    # ─── Toplama mantığı: R_digit + A_bit + elde ──────────────────────
    # q_sk00: A=0, elde=0  →  0+R
    t('q_sk00', '0', 'q_geri_nc', 'p', 'L')   # 0+0+0=0
    t('q_sk00', '1', 'q_geri_nc', 'r', 'L')   # 1+0+0=1

    # q_sk01: A=0, elde=1  →  1+R
    t('q_sk01', '0', 'q_geri_nc', 'r', 'L')   # 0+0+1=1
    t('q_sk01', '1', 'q_geri_wc', 'p', 'L')   # 1+0+1=10 → 0, elde

    # q_sk10: A=1, elde=0  →  1+R
    t('q_sk10', '0', 'q_geri_nc', 'r', 'L')   # 0+1+0=1
    t('q_sk10', '1', 'q_geri_wc', 'p', 'L')   # 1+1+0=10 → 0, elde

    # q_sk11: A=1, elde=1  →  1+1+R
    t('q_sk11', '0', 'q_geri_wc', 'p', 'L')   # 0+1+1=10 → 0, elde
    t('q_sk11', '1', 'q_geri_wc', 'r', 'L')   # 1+1+1=11 → 1, elde

    # ═══════════════ FAZ 8 — R'DEN A'YA GERİ DÖN ══════════════════════
    for s in ('0', '1', 'p', 'r', '=', 'X', 'Y'):
        t('q_geri_nc', s, 'q_geri_nc', s, 'L')
        t('q_geri_wc', s, 'q_geri_wc', s, 'L')
    t('q_geri_nc', '*', 'q_oku_nc', '*', 'L')
    t('q_geri_wc', '*', 'q_oku_wc', '*', 'L')

    # ═══════════════ FAZ 9 — ELDE YAYILIMI ═════════════════════════════
    # A bitti ama elde kaldı → R'ye git, elde'yi yay
    for s in ('0', '1', 'a', 'b', '*', 'X', 'Y'):
        t('q_elde_git', s, 'q_elde_git', s, 'R')
    t('q_elde_git', '=', 'q_elde_r', '=', 'R')

    for s in ('0', '1', 'p', 'r'):
        t('q_elde_r', s, 'q_elde_r', s, 'R')
    t('q_elde_r', '_', 'q_elde_sk', '_', 'L')

    t('q_elde_sk', 'p', 'q_elde_sk', 'p', 'L')
    t('q_elde_sk', 'r', 'q_elde_sk', 'r', 'L')
    t('q_elde_sk', '0', 'q_elde_bul', 'r', 'L')   # 0+1=1
    t('q_elde_sk', '1', 'q_elde_dev', 'p', 'L')   # 1+1=10 → 0, elde devam

    # Elde devam ediyor (işaretsiz bölgede)
    t('q_elde_dev', '0', 'q_elde_bul', '1', 'L')
    t('q_elde_dev', '1', 'q_elde_dev', '0', 'L')
    t('q_elde_dev', '=', 'q_red', '=', 'S')        # taşma (olmamalı)

    # elde bitti → sol sınıra git, onarım başlat
    for s in ('0', '1', 'p', 'r', '=', 'X', 'Y', 'a', 'b', '*'):
        t('q_elde_bul', s, 'q_elde_bul', s, 'L')
    t('q_elde_bul', '_', 'q_onar_a', '_', 'R')

    # ═══════════════ FAZ 10 — İŞARETLERİ ONAR ═════════════════════════
    # q_onar_a: A'daki işaretleri onar (a→0, b→1)
    # Head '_' (sol sınır) üzerinde, R ile sağa git
    t('q_onar_a', 'a', 'q_onar_a', '0', 'R')
    t('q_onar_a', 'b', 'q_onar_a', '1', 'R')
    t('q_onar_a', '0', 'q_onar_a', '0', 'R')
    t('q_onar_a', '1', 'q_onar_a', '1', 'R')
    t('q_onar_a', '*', 'q_onar_b', '*', 'R')

    # q_onar_b: B'yi geç (dokunma)
    for s in ('0', '1', 'X', 'Y'):
        t('q_onar_b', s, 'q_onar_b', s, 'R')
    t('q_onar_b', '=', 'q_onar_r', '=', 'R')

    # q_onar_r: R'deki işaretleri onar (p→0, r→1)
    t('q_onar_r', 'p', 'q_onar_r', '0', 'R')
    t('q_onar_r', 'r', 'q_onar_r', '1', 'R')
    t('q_onar_r', '0', 'q_onar_r', '0', 'R')
    t('q_onar_r', '1', 'q_onar_r', '1', 'R')
    t('q_onar_r', '_', 'q_don', '_', 'L')   # onarım bitti → geri dön

    # ═══════════════ FAZ 11 — TEMİZLİK VE KABUL ═══════════════════════
    # Tüm B bitleri işlendi. R'de sonuç var.
    for s in ('0', '1'):
        t('q_temiz', s, 'q_temiz', s, 'R')
    t('q_temiz', '_', 'q_kabul', '_', 'S')

    return TuringMakinesi(bant, g, 'q0', {'q_kabul'}, {'q_red'})


# ════════════════════════════════════════════════════════════════════════════
#   SONUÇ ÇIKARMA
# ════════════════════════════════════════════════════════════════════════════

def sonuc_cikar(bant):
    """Banttan sonuç binary string'ini çıkar."""
    bant_s = ''.join(bant)
    if '=' not in bant_s:
        return '0'
    esit_idx = bant_s.index('=')
    rakamlar = []
    for ch in bant[esit_idx + 1:]:
        if ch in ('0', '1'):
            rakamlar.append(ch)
        else:
            break
    sonuc = ''.join(rakamlar).lstrip('0') or '0'
    return sonuc


# ════════════════════════════════════════════════════════════════════════════
#   KULLANICI GİRİŞİ
# ════════════════════════════════════════════════════════════════════════════

def binary_dogrula(s, isim="Sayı"):
    """Binary string doğrulama. Sadece 0/1 içermeli, boş olmamalı."""
    if not s:
        print(f"  HATA: {isim} boş olamaz!")
        return False
    if not all(c in '01' for c in s):
        print(f"  HATA: {isim} sadece 0 ve 1 içermelidir! (Girilen: '{s}')")
        return False
    return True


def giris_al():
    """Kullanıcıdan iki binary sayı al."""
    print("\n" + "═" * 50)
    print("  TURİNG MAKİNESİ — BİNARY ÇARPMA HESAPLAYICI")
    print("═" * 50)

    while True:
        a = input("\n  Birinci sayı (binary) : ").strip()
        if binary_dogrula(a, "Birinci sayı"):
            break

    while True:
        b = input("  İkinci sayı  (binary) : ").strip()
        if binary_dogrula(b, "İkinci sayı"):
            break

    return a, b


# ════════════════════════════════════════════════════════════════════════════
#   TEK ÇARPMA ÇALIŞTIR
# ════════════════════════════════════════════════════════════════════════════

def carpma_calistir(a_str, b_str, detayli=True, maks_adim_goster=50):
    """Binary çarpma simülasyonu çalıştır ve sonuçları göster."""
    a_dec = int(a_str, 2)
    b_dec = int(b_str, 2)
    beklenen = a_dec * b_dec

    print(f"\n  Giriş: {a_str} × {b_str}")
    print(f"  Decimal: {a_dec} × {b_dec} = {beklenen}")
    print(f"  Bant formatı: {a_str}*{b_str}={'0' * (len(a_str) + len(b_str) + 4)}")

    tm = carpma_tm_olustur(a_str, b_str)
    basarili = tm.calistir(sessiz=not detayli)

    if detayli:
        tm.gecmis_yazdir(maks=maks_adim_goster)

    sonuc_bin = sonuc_cikar(tm.bant)
    sonuc_dec = int(sonuc_bin, 2) if sonuc_bin != '0' or beklenen == 0 else -1

    print(f"\n  {'─'*50}")
    print(f"  SONUÇ")
    print(f"  {'─'*50}")
    print(f"  Binary  : {sonuc_bin}")
    print(f"  Decimal : {sonuc_dec}")
    print(f"  Beklenen: {bin(beklenen)[2:]} ({beklenen})")

    dogru = (sonuc_dec == beklenen)
    print(f"  Doğrulama: {'✓ DOĞRU' if dogru else '✗ YANLIŞ'}")
    print(f"  Adım sayısı: {tm.adim_sayisi}")

    return tm, dogru


# ════════════════════════════════════════════════════════════════════════════
#   TEST ÖRNEKLERİ
# ════════════════════════════════════════════════════════════════════════════

def testleri_calistir():
    """En az 5 farklı test örneği çalıştır."""
    testler = [
        ("11",   "10",   "Test 1: 3 × 2 = 6"),
        ("101",  "11",   "Test 2: 5 × 3 = 15"),
        ("1",    "1",    "Test 3: 1 × 1 = 1"),
        ("100",  "10",   "Test 4: 4 × 2 = 8"),
        ("111",  "101",  "Test 5: 7 × 5 = 35"),
        ("110",  "110",  "Test 6: 6 × 6 = 36"),
        ("1010", "11",   "Test 7: 10 × 3 = 30"),
        ("0",    "101",  "Test 8: 0 × 5 = 0"),
    ]

    print("\n" + "═" * 70)
    print("  TEST SONUÇLARI")
    print("═" * 70)

    basarili = 0
    basarisiz = 0

    for a, b, aciklama in testler:
        a_dec = int(a, 2)
        b_dec = int(b, 2)
        beklenen = a_dec * b_dec

        tm = carpma_tm_olustur(a, b)
        tm.calistir(sessiz=True)
        sonuc_bin = sonuc_cikar(tm.bant)
        sonuc_dec = int(sonuc_bin, 2)

        dogru = (sonuc_dec == beklenen)
        durum = "✓" if dogru else "✗"

        print(f"  {durum}  {aciklama:<30s}  "
              f"Sonuç: {sonuc_bin:<10s} ({sonuc_dec})  "
              f"Adım: {tm.adim_sayisi}")

        if dogru:
            basarili += 1
        else:
            basarisiz += 1
            print(f"     HATA! Beklenen: {bin(beklenen)[2:]} ({beklenen})")

    print(f"\n  {'─'*50}")
    print(f"  Başarılı: {basarili}/{basarili + basarisiz}")
    if basarisiz == 0:
        print("  Tüm testler geçti! ✓")
    else:
        print(f"  {basarisiz} test başarısız! ✗")
    print()

    return basarisiz == 0


# ════════════════════════════════════════════════════════════════════════════
#   GEÇİŞ TABLOSU RAPORU
# ════════════════════════════════════════════════════════════════════════════

def gecis_tablosu_goster():
    """Örnek bir TM oluşturup geçiş tablosunu göster."""
    tm = carpma_tm_olustur("11", "10")
    tm.gecis_tablosu_yazdir()
    return tm


# ════════════════════════════════════════════════════════════════════════════
#   ANA PROGRAM
# ════════════════════════════════════════════════════════════════════════════

def main():
    # Encoding ayarı (Windows uyumluluğu)
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    try:
        sys.stdin.reconfigure(encoding='utf-8')
    except Exception:
        pass

    print("\n" + "=" * 58)
    print("  TURING MAKINESI ILE BINARY CARPMA HESAPLAYICI")
    print("  Tek Bantli TM - Kaydir ve Topla (Shift & Add)")
    print("=" * 58)

    while True:
        print("\n  +----------------------------------+")
        print("  |  1. Carpma islemi yap            |")
        print("  |  2. Testleri calistir            |")
        print("  |  3. Gecis tablosunu goster       |")
        print("  |  4. Ornek: 11 x 10 (detayli)    |")
        print("  |  0. Cikis                        |")
        print("  +----------------------------------+")

        try:
            secim = input("\n  Seciminiz: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  Programdan cikiliyor...\n")
            break

        # Sadece ilk karaktere bak (encoding sorunlarına karşı toleranslı)
        if not secim:
            continue
        secim = secim[0]

        if secim == '1':
            a, b = giris_al()
            carpma_calistir(a, b, detayli=True, maks_adim_goster=100)

        elif secim == '2':
            testleri_calistir()

        elif secim == '3':
            gecis_tablosu_goster()

        elif secim == '4':
            print("\n  === ORNEK: 11 x 10  (3 x 2 = 6) ===")
            carpma_calistir("11", "10", detayli=True, maks_adim_goster=200)

        elif secim == '0':
            print("\n  Programdan cikiliyor...\n")
            break
        else:
            print(f"  Gecersiz secim! (Girilen: '{secim}')")


if __name__ == '__main__':
    main()

