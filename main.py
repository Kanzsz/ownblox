"""
KAMPUNG ANIME: PETUALANGAN - RPG 3D (ras, buah, gaya bertarung, senjata, 5 pulau)
Instalasi : py -m pip install pygame-ce paho-mqtt
Jalankan  : buka di IDLE lalu tekan F5
"""
import json
import math
import os
import random
import sys
from pathlib import Path

import pygame

W, H = 1280, 720
FOKUS = 760
FPS, JARAK_TANAH, JARAK_LIHAT, JARAK_MODEL = 60, 24, 46, 44     # diturunkan di HP

KULIT, RAMBUT, HITAM, PUTIH = (255, 214, 180), (50, 32, 24), (25, 25, 30), (250, 250, 250)
LANGIT_ATAS, LANGIT_BAWAH, KABUT, EMAS = (70, 150, 235), (190, 230, 255), (205, 230, 250), (255, 215, 110)
BUNGA = [(255, 255, 255), (255, 170, 200), (255, 230, 120), (190, 160, 255)]
CAHAYA_MATAHARI = (0.5, 0.8, 0.35)

# di versi .exe, simpanan ditaruh di sebelah aplikasi (bukan folder sementara)
SIMPAN = Path(sys.executable if getattr(sys, "frozen", False) else __file__).with_name("simpanan_petualangan.json")
ANDROID = "ANDROID_ARGUMENT" in os.environ
os.environ["SDL_TOUCH_MOUSE_EVENTS"] = "0"
if ANDROID:     # folder data aplikasi, tidak hilang saat APK diperbarui
    SIMPAN = Path(os.environ["ANDROID_PRIVATE"]) / "simpanan_petualangan.json"
RAS = {
    "Manusia": ("Serangan +10%. Bangkit: serangan x1.6", (245, 245, 252)),
    "Elf": ("Lari +15%, energi pulih cepat. Bangkit: jeda skill -60%", (200, 240, 210)),
    "Raksasa": ("HP +30%. Bangkit: damage diterima -60%", (255, 210, 160)),
    "Siluman": ("15% menghindar. Bangkit: menghindar 60%", (175, 165, 215)),
}
RAS_LIST = list(RAS)
# nama, warna, hp, serangan, exp, beli
ZONA = [
    {"nama": "Kampung Kotak", "lv": 1, "tanah": ((115, 200, 92), (150, 225, 110)), "jalan": (238, 208, 155),
     "pohon": [((60, 165, 85), (95, 195, 95)), ((255, 165, 200), (255, 205, 225))],
     "monster": [("Slime", (130, 215, 205), 50, 8, 25, 15), ("Jamur Galak", (230, 120, 160), 90, 12, 40, 25)],
     "bos": ("Raja Slime", (90, 200, 170), 600, 22, 600, 400)},
    {"nama": "Hutan Bayangan", "lv": 10, "tanah": ((60, 140, 100), (90, 170, 110)), "jalan": (150, 125, 95),
     "pohon": [((40, 110, 90), (60, 140, 110)), ((120, 80, 170), (160, 120, 210))],
     "monster": [("Serigala Gelap", (110, 110, 150), 300, 28, 90, 50), ("Laba-laba", (150, 90, 170), 450, 36, 130, 80)],
     "bos": ("Ratu Laba-laba", (200, 60, 170), 3000, 60, 2500, 1500)},
    {"nama": "Gurun Emas", "lv": 20, "tanah": ((230, 200, 120), (245, 220, 150)), "jalan": (205, 165, 95),
     "pohon": [((90, 170, 90), (120, 200, 100)), ((200, 150, 80), (230, 180, 100))],
     "monster": [("Kalajengking", (230, 170, 80), 1100, 62, 260, 150), ("Mumi", (225, 215, 175), 1700, 80, 380, 220)],
     "bos": ("Firaun", (240, 200, 60), 9000, 120, 7000, 4000)},
    {"nama": "Puncak Salju", "lv": 32, "tanah": ((235, 245, 255), (210, 230, 250)), "jalan": (190, 210, 235),
     "pohon": [((200, 230, 250), (235, 248, 255)), ((120, 180, 220), (170, 215, 240))],
     "monster": [("Yeti", (220, 240, 255), 4000, 130, 700, 400), ("Beruang Es", (160, 210, 240), 6000, 165, 950, 600)],
     "bos": ("Naga Es", (120, 200, 255), 30000, 240, 18000, 10000)},
    {"nama": "Pulau Langit", "lv": 45, "tanah": ((245, 245, 255), (255, 240, 215)), "jalan": (255, 230, 160),
     "pohon": [((255, 225, 120), (255, 245, 170)), ((190, 170, 255), (220, 205, 255))],
     "monster": [("Golem Awan", (230, 230, 245), 14000, 260, 2000, 1200), ("Elang Petir", (255, 235, 90), 20000, 330, 2800, 1800)],
     "bos": ("Dewa Petir", (255, 225, 60), 70000, 480, 60000, 50000)},
]
# nama, jenis, energi, jeda, pengali damage, param (kecepatan/radius/jarak), status, detik
SKILL = {
    "Api": [("Bola Api", "bola", 12, 0.8, 2.5, 16, "bakar", 3), ("Ledakan Api", "ledak", 25, 3, 4, 4.5, "bakar", 4),
            ("Naga Api", "bola", 40, 8, 9, 14, "bakar", 5)],
    "Es": [("Paku Es", "bola", 12, 0.8, 2.2, 18, "beku", 1), ("Tanah Beku", "ledak", 25, 4, 3.5, 5, "beku", 3),
           ("Gelombang Es", "kerucut", 40, 9, 8, 9, "beku", 3)],
    "Petir": [("Sambaran", "bola", 12, 0.7, 2.8, 26, "stun", 0.6), ("Badai Petir", "ledak", 30, 5, 5, 6, "stun", 2),
              ("Dewa Kilat", "ledak", 50, 14, 14, 9, "stun", 3)],
    "Gelap": [("Bola Gelap", "bola", 14, 1, 3, 16, "tarik", 0), ("Lubang Hitam", "ledak", 30, 6, 6, 7, "tarik", 0),
              ("Gerhana", "ledak", 60, 16, 16, 10, "tarik", 0)],
}
WARNA_BUAH = {"Api": (255, 120, 40), "Es": (150, 220, 255), "Petir": (255, 240, 80), "Gelap": (140, 70, 200)}
GAYA = {"Tinju": {"lv": 1, "harga": 0, "jeda": 0.3, "mult": 1.0, "range": 2.2, "dorong": 0.2},
        "Tendangan Naga": {"lv": 5, "harga": 1200, "jeda": 0.42, "mult": 1.5, "range": 2.8, "dorong": 1.0},
        "Pukulan Baja": {"lv": 20, "harga": 8000, "jeda": 0.75, "mult": 3.2, "range": 2.3, "dorong": 2.0}}
SENJATA = {"Pedang Kayu": {"lv": 1, "harga": 0, "atk": 8, "jeda": 0.45, "range": 2.6},
           "Katana": {"lv": 10, "harga": 1500, "atk": 35, "jeda": 0.35, "range": 3.0},
           "Tombak Naga": {"lv": 20, "harga": 9000, "atk": 110, "jeda": 0.5, "range": 4.2},
           "Pedang Kristal": {"lv": 35, "harga": 50000, "atk": 330, "jeda": 0.4, "range": 3.6}}
# skill gaya & senjata: format sama seperti SKILL
SKILL_GAYA = {
    "Tinju": [("Pukulan Beruntun", "kerucut", 10, 1.5, 2, 4, "stun", 0.4), ("Hentakan Bumi", "ledak", 20, 4, 3, 4, "stun", 1), ("Tinju Meteor", "bola", 35, 8, 6, 15, "stun", 1)],
    "Tendangan Naga": [("Sapuan Naga", "kerucut", 12, 1.5, 2, 5, "", 0), ("Pusaran Naga", "ledak", 24, 4, 3, 5, "bakar", 2), ("Raungan Naga", "bola", 40, 8, 6, 17, "bakar", 3)],
    "Pukulan Baja": [("Tinju Besi", "kerucut", 15, 2, 2.5, 4.5, "stun", 0.8), ("Gempa Baja", "ledak", 30, 5, 4, 6, "stun", 1.5), ("Meriam Baja", "bola", 45, 9, 7, 18, "stun", 2)],
}
SKILL_SENJATA = {
    "Pedang Kayu": [("Tebasan Angin", "bola", 10, 1.5, 2, 16, "", 0), ("Putaran Kayu", "ledak", 20, 4, 2.5, 4, "", 0), ("Belah Langit", "kerucut", 35, 8, 5, 7, "stun", 1)],
    "Katana": [("Tebasan Terbang", "bola", 12, 1.5, 2.2, 22, "", 0), ("Tarian Sakura", "ledak", 24, 4, 3, 5, "stun", 0.5), ("Seribu Sayatan", "kerucut", 40, 9, 6, 8, "stun", 1)],
    "Tombak Naga": [("Tusukan Naga", "bola", 14, 1.5, 2.5, 24, "bakar", 2), ("Badai Tombak", "ledak", 28, 5, 3.5, 6, "bakar", 2), ("Murka Naga", "kerucut", 45, 10, 7, 10, "bakar", 4)],
    "Pedang Kristal": [("Sinar Kristal", "bola", 16, 1.5, 3, 26, "beku", 1), ("Mekar Kristal", "ledak", 30, 5, 4, 6, "beku", 2), ("Kiamat Kristal", "ledak", 55, 12, 9, 9, "beku", 3)],
}
WARNA_ALAT = {"Tinju": (255, 190, 120), "Tendangan Naga": (255, 90, 70), "Pukulan Baja": (180, 190, 220),
              "Pedang Kayu": (170, 230, 140), "Katana": (255, 110, 180), "Tombak Naga": (255, 170, 40), "Pedang Kristal": (90, 230, 255)}
SLOT = ("gaya", "senjata", "buah")
NPC = {(3, 4): ("Pedagang Buah", (255, 170, 60)), (-3, 4): ("Pandai Besi", (150, 150, 165)),
       (3, -4): ("Guru Bela Diri", (220, 90, 90)), (-3, -4): ("Kapten Kapal", (60, 130, 200))}


def campur(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def kotak(x, y, z, w, h, d, warna):
    """Balok: (x, z) titik tengah, y tinggi alasnya."""
    return (x, y, z, w / 2, h, d / 2, warna)


def orang(baju, celana, ayun=0.0, pukul=False, rambut=RAMBUT, jubah=(120, 170, 240)):
    tangan = 0.5 if pukul else -ayun
    mata, kilau = (70, 130, 230), PUTIH
    return [
        kotak(-0.17, 0, ayun, 0.26, 0.7, 0.3, celana), kotak(0.17, 0, -ayun, 0.26, 0.7, 0.3, celana),
        kotak(-0.17, 0, ayun + 0.04, 0.3, 0.2, 0.36, (95, 65, 55)), kotak(0.17, 0, -ayun + 0.04, 0.3, 0.2, 0.36, (95, 65, 55)),
        kotak(0, 0.5, -0.3, 0.7, 1.0, 0.1, jubah),
        kotak(0, 0.7, 0, 0.7, 0.7, 0.4, baju), kotak(0, 0.78, 0, 0.74, 0.12, 0.44, EMAS),
        kotak(-0.5, 0.75, -ayun, 0.24, 0.68, 0.26, baju), kotak(0.5, 0.75, tangan, 0.24, 0.68, 0.26, baju),
        kotak(-0.5, 0.75, -ayun, 0.25, 0.2, 0.27, KULIT), kotak(0.5, 0.75, tangan, 0.25, 0.2, 0.27, KULIT),
        kotak(0, 1.4, 0, 0.95, 0.85, 0.8, KULIT),
        kotak(0, 2.15, -0.02, 1.05, 0.28, 0.95, rambut), kotak(0, 1.45, -0.4, 1.05, 0.8, 0.2, rambut),
        kotak(-0.5, 1.5, 0, 0.12, 0.7, 0.8, rambut), kotak(0.5, 1.5, 0, 0.12, 0.7, 0.8, rambut),
        kotak(0, 2.0, 0.4, 1.0, 0.2, 0.1, rambut), kotak(0, 1.2, -0.55, 0.22, 0.9, 0.22, rambut),
        kotak(-0.22, 1.66, 0.405, 0.2, 0.3, 0.03, mata), kotak(0.22, 1.66, 0.405, 0.2, 0.3, 0.03, mata),
        kotak(-0.22, 1.7, 0.42, 0.09, 0.18, 0.03, HITAM), kotak(0.22, 1.7, 0.42, 0.09, 0.18, 0.03, HITAM),
        kotak(-0.26, 1.82, 0.435, 0.07, 0.08, 0.03, kilau), kotak(0.18, 1.82, 0.435, 0.07, 0.08, 0.03, kilau),
        kotak(-0.36, 1.52, 0.405, 0.18, 0.08, 0.03, (255, 150, 160)), kotak(0.36, 1.52, 0.405, 0.18, 0.08, 0.03, (255, 150, 160)),
        kotak(0, 1.5, 0.405, 0.12, 0.05, 0.03, (190, 80, 90)),
    ]


def monster(warna, s, loncat):
    b = [kotak(0, loncat, 0, 1.1, 0.9, 1.0, warna)]
    for a in (-0.25, 0.25):
        b.append(kotak(a, loncat + 0.45, 0.52, 0.24, 0.24, 0.04, PUTIH))
        b.append(kotak(a, loncat + 0.47, 0.56, 0.1, 0.14, 0.04, HITAM))
        b.append(kotak(a * 1.4, loncat + 0.9, 0, 0.18, 0.3, 0.18, (245, 220, 150)))
    return [(x * s, y * s, z * s, w * s, h * s, d * s, c) for x, y, z, w, h, d, c in b]


def rumah(tembok, atap):
    return [kotak(0, 0, 0, 4, 2.6, 3.4, tembok), kotak(0, 2.6, 0, 4.6, 0.5, 4, atap),
            kotak(0, 3.1, 0, 3.2, 0.5, 2.8, atap), kotak(0, 0, 1.72, 0.9, 1.6, 0.08, (120, 75, 40)),
            kotak(-1.3, 1.1, 1.72, 0.8, 0.8, 0.08, (150, 215, 255)),
            kotak(1.3, 1.1, 1.72, 0.8, 0.8, 0.08, (150, 215, 255))]


def pohon(daun1, daun2):
    return [kotak(0, 0, 0, 0.5, 1.4, 0.5, (130, 85, 50)), kotak(0, 1.4, 0, 2.2, 1.2, 2.2, daun1),
            kotak(0, 2.6, 0, 1.5, 0.9, 1.5, daun2), kotak(0, 3.5, 0, 0.8, 0.4, 0.8, daun2)]


POHON_HIJAU = pohon((60, 165, 85), (95, 195, 95))
POHON_SAKURA = pohon((255, 165, 200), (255, 205, 225))

# sisi balok: (arah normal, 4 indeks titik)
SISI = [((0, 0, -1), (0, 1, 3, 2)), ((0, 0, 1), (4, 6, 7, 5)), ((-1, 0, 0), (0, 2, 6, 4)),
        ((1, 0, 0), (1, 5, 7, 3)), ((0, 1, 0), (2, 3, 7, 6))]
TERANG = [0.78, 0.92, 0.65, 0.82, 1.12]


class Megah:
    """Efek visual dan hotbar."""

    def pendar(self, x, y, warna, r):
        r = max(4, min(180, int(r) // 4 * 4))
        g = self.glow.get((warna, r))
        if g is None:
            g = self.glow[(warna, r)] = pygame.Surface((r * 2, r * 2))
            for i in range(r, 0, -max(1, r // 14)):
                k = (1 - i / r) ** 1.4
                pygame.draw.circle(g, campur((0, 0, 0), warna, k), (r, r), i)
        self.layar.blit(g, (x - r, y - r), special_flags=pygame.BLEND_RGB_ADD)

    def semburan(self, x, z, warna, n=20, kuat=6, y=1.0):
        for _ in range(n):
            a, v = random.uniform(0, math.tau), random.uniform(0.2, 1) * kuat
            t = random.uniform(0.3, 0.8)
            self.percik.append([x, y, z, math.cos(a) * v, random.uniform(0, kuat), math.sin(a) * v, t, t, warna, random.uniform(0.08, 0.2)])
        del self.percik[:-500]

    def fx(self, jenis, x, z, warna, r=3, T=0.5, tunda=0.0):
        self.efek.append({"jenis": jenis, "x": x, "z": z, "warna": warna, "r": r, "T": T, "t": T + tunda, "arah": self.arah})

    def efek_skill(self, jenis, warna, r, besar, buah):
        self.judul_t = 1.2
        self.getar = 0.5 if besar else 0.2
        if besar:
            self.kilat, self.warna_kilat = 0.35, warna
        self.semburan(self.x, self.z, warna, 60 if besar else 25, 9)
        if jenis == "bola":
            self.fx("cincin", self.x, self.z, warna, 2.5)
        elif jenis == "ledak":
            for i in range(3):
                self.fx("cincin", self.x, self.z, warna, r * (1 - i * 0.2), 0.6, i * 0.12)
            for i in range(8):
                a = i / 8 * math.tau
                self.fx("petir" if buah == "Petir" else "pilar", self.x + math.sin(a) * r * 0.7,
                        self.z + math.cos(a) * r * 0.7, warna, 1, 0.5, i * 0.03)
        else:
            for i in range(1, 6):
                for s in (-0.5, 0, 0.5):
                    a, d = self.arah + s, r * i / 5
                    self.fx("pilar", self.x + math.sin(a) * d, self.z + math.cos(a) * d, warna, 0.8, 0.35, i * 0.07)

    def gambar_efek(self, dt_waktu):
        L = self.layar
        for p in self.peluru:
            sx, sy, d = self.titik_layar(p["x"], 1.1, p["z"])
            if d > 1:
                r = (0.6 + p["r"]) * FOKUS / d
                self.pendar(sx, sy, p["warna"], r * 1.8)
                pygame.draw.circle(L, p["warna"], (sx, sy), max(3, r * 0.45))
                pygame.draw.circle(L, PUTIH, (sx, sy), max(2, r * 0.25))
        for e in self.efek:
            if e["t"] > e["T"]:
                continue
            maju = 1 - e["t"] / e["T"]
            x, z, w = e["x"], e["z"], e["warna"]
            tebal = max(1, int(10 * (1 - maju)))
            if e["jenis"] == "cincin":
                r = e["r"] * maju ** 0.5
                pts = [self.titik_layar(x + math.cos(a / 24 * math.tau) * r, 0.2, z + math.sin(a / 24 * math.tau) * r) for a in range(24)]
                if all(p[2] > 0.5 for p in pts):
                    xy = [p[:2] for p in pts]
                    pygame.draw.polygon(L, w, xy, tebal + 3)
                    pygame.draw.polygon(L, PUTIH, xy, max(1, tebal // 3))
            elif e["jenis"] == "tebas":
                def busur(rad):
                    return [self.titik_layar(x + math.sin(e["arah"] + b) * rad, 1.2 + b * 0.3, z + math.cos(e["arah"] + b) * rad)
                            for b in (-1.4 + i * 2.8 * min(1, maju * 2) / 10 for i in range(11))]
                luar, dalam = busur(e["r"]), busur(e["r"] * (0.55 + 0.4 * maju))
                if all(p[2] > 0.5 for p in luar + dalam):
                    pygame.draw.polygon(L, w, [p[:2] for p in luar + dalam[::-1]])
                    pygame.draw.lines(L, PUTIH, False, [p[:2] for p in luar], 4)
                    self.pendar(*luar[len(luar) // 2][:2], w, 70)
            else:
                bx, by, d = self.titik_layar(x, 0, z)
                if d < 1:
                    continue
                skala = FOKUS / d
                if e["jenis"] == "petir":
                    pts = [(bx + random.uniform(-0.6, 0.6) * skala * (i > 0), by - i * skala * 1.4) for i in range(8)]
                    pygame.draw.lines(L, w, False, pts, tebal + 2)
                    pygame.draw.lines(L, PUTIH, False, pts, 2)
                else:
                    lebar = e["r"] * skala * (1 - maju) * 0.5
                    atas = by - skala * 6 * min(1, maju * 3)
                    pygame.draw.polygon(L, w, [(bx - lebar, by), (bx, atas), (bx + lebar, by)])
                    pygame.draw.line(L, PUTIH, (bx, by), (bx, atas), max(1, int(lebar * 0.3)))
                self.pendar(bx, by, w, skala * 1.5 * (1 - maju))
        for p in self.percik:
            sx, sy, d = self.titik_layar(p[0], p[1], p[2])
            if d > 1:
                r = max(1, p[9] * FOKUS / d * p[6] / p[7])
                self.pendar(sx, sy, p[8], r * 3)
                pygame.draw.circle(L, campur(p[8], PUTIH, 0.5), (sx, sy), r)

    def perbarui_efek(self, dt):
        for p in self.percik:
            p[0] += p[3] * dt
            p[1] = max(0.05, p[1] + p[4] * dt)
            p[2] += p[5] * dt
            p[4] -= 12 * dt
            p[6] -= dt
        self.percik = [p for p in self.percik if p[6] > 0]
        for e in self.efek:
            e["t"] -= dt
        self.efek = [e for e in self.efek if e["t"] > 0]
        for p in self.peluru:
            self.semburan(p["x"], p["z"], p["warna"], 2, 1.5, 1.1)
        for nama in ("getar", "kilat", "judul_t"):
            setattr(self, nama, max(0, getattr(self, nama) - dt))
        if random.random() < (0.9 if self.aktif() else 0.15):     # aura pemain
            w = EMAS if self.aktif() else self.warna_alat()
            self.percik.append([self.x + random.uniform(-0.7, 0.7), random.uniform(0, 1.5), self.z + random.uniform(-0.7, 0.7),
                                0, 7, 0, 0.5, 0.5, w, 0.1])

    # ---------- Hotbar ----------
    def alat(self, slot=None):
        slot = slot or self.mode_serang
        return {"gaya": self.gaya_aktif, "senjata": self.senjata_aktif, "buah": self.buah_aktif}[slot]

    def warna_alat(self):
        a = self.alat()
        return WARNA_BUAH.get(a) or WARNA_ALAT.get(a, PUTIH)

    def daftar_skill(self):
        tabel = {"gaya": SKILL_GAYA, "senjata": SKILL_SENJATA, "buah": SKILL}[self.mode_serang]
        return tabel.get(self.alat())

    def pilih_slot(self, slot):
        self.mode_serang = slot
        self.pesan = f"{slot.title()}: {self.alat() or 'belum punya buah'}"

    def ganti_isi(self):
        daftar = {"gaya": self.gaya, "senjata": self.senjata, "buah": self.buah}[self.mode_serang]
        if daftar:
            baru = daftar[(daftar.index(self.alat()) + 1) % len(daftar)]
            setattr(self, self.mode_serang + "_aktif", baru)
            self.pilih_slot(self.mode_serang)

    def kotak_slot(self, i):
        return pygame.Rect(W // 2 - 300 + i * 204, H - 118, 192, 80)

    def hotbar(self):
        L = self.layar
        for i, slot in enumerate(SLOT):
            r, nama = self.kotak_slot(i), self.alat(slot)
            w = WARNA_BUAH.get(nama) or WARNA_ALAT.get(nama, (110, 110, 130))
            pilih = slot == self.mode_serang
            if pilih:
                r.y -= 8
                self.pendar(r.centerx, r.centery, campur((0, 0, 0), w, 0.5), 120)
            pygame.draw.rect(L, (25, 28, 60), r, border_radius=14)
            pygame.draw.rect(L, EMAS if pilih else w, r, 4 if pilih else 2, border_radius=14)
            x, y = r.x + 30, r.centery + 6
            if slot == "senjata":
                pygame.draw.line(L, w, (x - 14, y + 16), (x + 14, y - 18), 7)
                pygame.draw.line(L, PUTIH, (x - 14, y + 4), (x, y + 18), 4)
            elif slot == "gaya":
                pygame.draw.rect(L, w, (x - 14, y - 10, 28, 24), border_radius=9)
                for k in range(4):
                    pygame.draw.circle(L, w, (x - 10 + k * 7, y - 11), 5)
            else:
                pygame.draw.circle(L, w, (x, y + 2), 16)
                pygame.draw.line(L, (90, 200, 90), (x, y - 13), (x + 8, y - 23), 5)
            self.teks(f"[{i + 1}] {slot.upper()}", r.x + 120, r.y + 24, EMAS, kecil=True)
            self.teks(nama or "-", r.x + 120, r.y + 54, kecil=True)
        daftar = self.daftar_skill()
        for i, tombol in enumerate("ZXC"):
            r = pygame.Rect(W - 250, H - 320 + i * 58, 232, 50)
            pygame.draw.rect(L, (25, 28, 60), r, border_radius=12)
            if not daftar:
                continue
            nama, _, biaya, cd = daftar[i][:4]
            sisa = self.cd.get(nama, 0)
            if sisa > 0:
                pygame.draw.rect(L, (90, 40, 60), (r.x, r.y, r.w * min(1, sisa / cd), r.h), border_radius=12)
            pygame.draw.rect(L, self.warna_alat() if self.energi >= biaya else (90, 90, 90), r, 2, border_radius=12)
            self.teks(f"{tombol}  {nama}" + (f"  {sisa:.1f}s" if sisa > 0 else ""), r.centerx, r.centery, kecil=True)


class Game(Megah):
    def __init__(self):
        pygame.init()
        self.layar = pygame.display.set_mode((W, H), pygame.SCALED | pygame.RESIZABLE)
        pygame.display.set_caption("Kampung Anime: Petualangan")
        self.jam = pygame.time.Clock()
        self.f = pygame.font.SysFont("segoeui", 24, bold=True)
        self.fb = pygame.font.SysFont("segoeui", 56, bold=True)
        self.fk = pygame.font.SysFont("segoeui", 18, bold=True)
        self.siapkan()
        self.kunci = False
        self.baru()
        self.status = "judul"

    def atur_kunci(self, aktif):
        """Shift lock: mouse dikunci, karakter selalu menghadap arah kamera."""
        self.kunci = aktif
        pygame.event.set_grab(aktif)
        pygame.mouse.set_visible(not aktif)
        pygame.mouse.get_rel()

    # ---------- Data pemain ----------
    def baru(self, ras="Manusia"):
        self.ras, self.lv, self.exp, self.beli = ras, 1, 0, 650
        self.buah, self.buah_aktif = [], None
        self.gaya, self.gaya_aktif = ["Tinju"], "Tinju"
        self.senjata, self.senjata_aktif = ["Pedang Kayu"], "Pedang Kayu"
        self.mode_serang, self.zona_buka, self.bos_selesai = "gaya", 1, []
        self.hp, self.energi = self.maks_hp(), self.maks_en()
        self.cd, self.cd_serang, self.combo, self.combo_t = {}, 0, 0, 0
        self.bangkit = self.cd_bangkit = self.pukul = self.kebal = self.langkah = 0.0
        self.kamera = 0.0
        self.pesan = "Bicara dengan NPC (tekan E) untuk beli buah, senjata, dan gaya!"
        self.status = "main"
        self.reset_dunia(0)

    def maks_hp(self):
        return int((100 + self.lv * 25) * (1.3 if self.ras == "Raksasa" else 1))

    def maks_en(self):
        return 100 + self.lv * 4

    def perlu(self):
        return self.lv * 60

    def aktif(self):
        return self.bangkit > 0

    def dasar(self):
        d = 10 + self.lv * 3
        if self.ras == "Manusia":
            d *= 1.6 if self.aktif() else 1.1
        return d

    def reset_dunia(self, zi):
        self.zona, self.kill_zona, self.bos_ada = zi, 0, False
        self.x = self.z = 0.0
        self.arah = 0.0
        self.musuh, self.peluru, self.efek, self.angka, self.respawn = [], [], [], [], []
        self.percik, self.getar, self.kilat, self.judul_t, self.warna_kilat = [], 0, 0, 0, PUTIH
        z = ZONA[zi]
        self.model_pohon = [pohon(*p) for p in z["pohon"]]
        self.rumah = [(-8, 6, rumah((255, 215, 150), (210, 70, 60))), (8, 7, rumah((180, 220, 255), (60, 100, 190))),
                      (-9, -6, rumah((255, 180, 190), (120, 70, 150)))]
        acak = random.Random(3 + zi)
        self.pohon = []
        while len(self.pohon) < 60:
            x, y = acak.uniform(-29, 29), acak.uniform(-29, 29)
            if math.hypot(x, y) > 14 and math.hypot(x + 12, y + 12) > 5.5:
                self.pohon.append((x, y, int(acak.random() < 0.4)))
        for _ in range(12):
            self.spawn()

    def spawn(self, bos=False):
        z = ZONA[self.zona]
        if bos:
            data, x, y = z["bos"], 0, -22
        else:
            data = random.choice(z["monster"])
            sudut, r = random.uniform(0, math.tau), random.uniform(15, 26)
            x, y = math.cos(sudut) * r, math.sin(sudut) * r
        nama, warna, hp, atk, exp, beli = data
        self.musuh.append({"x": x, "z": y, "hp": hp, "maks": hp, "atk": atk, "exp": exp, "beli": beli, "nama": nama,
                           "warna": warna, "bos": bos, "kena": 0, "beku": 0, "bakar": 0, "stun": 0, "tik": 0})

    # ---------- Logika ----------
    def bebas(self, x, z):
        if abs(x) > 30 or abs(z) > 30:
            return False
        if any(abs(x - rx) < 2.5 and abs(z - rz) < 2.2 for rx, rz, _ in self.rumah):
            return False
        return (math.hypot(x + 12, z + 12) > 3.6
                and all(math.hypot(x - px, z - pz) > 0.7 for px, pz, _ in self.pohon))

    def lukai(self, m, dmg):
        dmg = int(dmg * random.uniform(0.9, 1.1))
        m["hp"] -= dmg
        m["kena"] = 0.15
        self.angka.append([m["x"], m["z"], dmg, 1.0])
        self.semburan(m["x"], m["z"], self.warna_alat(), 8, 4)
        if m["hp"] <= 0 and m in self.musuh:
            self.mati(m)

    def status_musuh(self, m, status, detik):
        if status == "tarik":
            m["x"] += (self.x - m["x"]) * 0.6
            m["z"] += (self.z - m["z"]) * 0.6
        elif status:
            m[status] = max(m[status], detik)

    def mati(self, m):
        self.musuh.remove(m)
        self.semburan(m["x"], m["z"], m["warna"], 120 if m["bos"] else 30, 12 if m["bos"] else 7)
        self.fx("cincin", m["x"], m["z"], m["warna"], 9 if m["bos"] else 2.5)
        if m["bos"]:
            self.getar, self.kilat, self.warna_kilat = 1.0, 0.6, PUTIH
        self.exp += m["exp"]
        self.beli += m["beli"]
        self.pesan = f"{m['nama']} kalah! +{m['exp']} EXP  +{m['beli']} Beli"
        if random.random() < (0.5 if m["bos"] else 0.04):
            self.dapat_buah(random.choices(list(SKILL), weights=[45, 30, 15, 7, 3])[0])
        if m["bos"]:
            self.bos_ada = False
            if self.zona not in self.bos_selesai:
                self.bos_selesai.append(self.zona)
            self.zona_buka = max(self.zona_buka, min(len(ZONA), self.zona + 2))
            self.pesan = f"BOS {m['nama']} KALAH! Pulau baru terbuka di Kapten Kapal."
        else:
            self.respawn.append(8.0)
            self.kill_zona += 1
            if self.kill_zona >= 10 and not self.bos_ada:
                self.bos_ada = True
                self.spawn(True)
                self.pesan = f"BOS {ZONA[self.zona]['bos'][0]} muncul di selatan!"
        while self.exp >= self.perlu() and self.lv < 50:
            self.exp -= self.perlu()
            self.lv += 1
            self.hp, self.energi = self.maks_hp(), self.maks_en()
            self.pesan = f"NAIK LEVEL {self.lv}!"
            self.fx("pilar", self.x, self.z, EMAS, 2.5, 1.0)
            self.fx("cincin", self.x, self.z, EMAS, 5, 0.8)
        self.simpan(False)

    def dapat_buah(self, b):
        if b in self.buah:
            self.beli += 300
            self.pesan = f"Buah {b} kembar! Dijual jadi 300 Beli."
            return
        self.buah.append(b)
        self.buah_aktif = self.buah_aktif or b
        self.pesan = f"Kamu mendapat Buah {b}! (Tekan 3 untuk pakai, T untuk ganti)"

    def area(self, dmg, radius, status, detik, kerucut=False):
        for m in self.musuh[:]:
            dx, dz = m["x"] - self.x, m["z"] - self.z
            depan = dx * math.sin(self.arah) + dz * math.cos(self.arah)
            if math.hypot(dx, dz) < radius + (1.2 if m["bos"] else 0) and (depan > 0 or not kerucut):
                self.lukai(m, dmg)
                self.status_musuh(m, status, detik)

    def kekuatan(self):
        if self.mode_serang == "gaya":
            return self.dasar() * GAYA[self.gaya_aktif]["mult"]
        if self.mode_serang == "senjata":
            w = SENJATA[self.senjata_aktif]
            return w["atk"] * (1 + self.lv / 20) * (self.dasar() / (10 + self.lv * 3)) + self.dasar() * 0.5
        return self.dasar()

    def tembak(self, laju, dmg, status, detik, warna, r, tembus):
        self.peluru.append({"x": self.x, "z": self.z, "dx": math.sin(self.arah) * laju, "dz": math.cos(self.arah) * laju,
                            "umur": 1.4, "dmg": dmg, "status": status, "detik": detik, "warna": warna,
                            "r": r, "tembus": tembus, "sudah": set()})

    def serang(self):
        if self.cd_serang > 0 or self.status != "main":
            return
        warna, dmg = self.warna_alat(), self.kekuatan()
        if self.mode_serang == "buah":
            if not self.buah_aktif:
                self.pesan = "Belum punya buah. Beli di Pedagang Buah!"
                return
            self.pukul, self.cd_serang = 0.3, 0.45
            self.tembak(18, dmg * 0.9, "", 0, warna, 0.25, False)
            return
        dorong = 0.3
        if self.mode_serang == "gaya":
            g = GAYA[self.gaya_aktif]
            self.combo = self.combo + 1 if self.combo_t > 0 else 1
            self.combo_t = 0.8
            rng, jeda, dorong = g["range"], g["jeda"], g["dorong"]
            if self.combo % 3 == 0:
                dmg *= 2
                self.getar = 0.25
                self.fx("cincin", self.x + math.sin(self.arah) * 2, self.z + math.cos(self.arah) * 2, warna, 3, 0.35)
        else:
            rng, jeda = SENJATA[self.senjata_aktif]["range"], SENJATA[self.senjata_aktif]["jeda"]
        self.pukul, self.cd_serang = 0.3, jeda
        self.fx("tebas", self.x, self.z, warna, rng, 0.22)
        for m in self.musuh[:]:
            dx, dz = m["x"] - self.x, m["z"] - self.z
            if math.hypot(dx, dz) < rng + (1.2 if m["bos"] else 0) and dx * math.sin(self.arah) + dz * math.cos(self.arah) > 0:
                if not m["bos"]:
                    m["x"] += math.sin(self.arah) * dorong
                    m["z"] += math.cos(self.arah) * dorong
                self.lukai(m, dmg)

    def pakai_skill(self, i):
        daftar = self.daftar_skill()
        if not daftar:
            self.pesan = "Belum punya buah. Beli di Pedagang Buah!"
            return
        nama, jenis, biaya, cd, mult, param, status, detik = daftar[i]
        if self.alat() in self.v2 and jenis != "bola":
            param *= 1.35
        if self.cd.get(nama, 0) > 0 or self.energi < biaya:
            return
        self.energi -= biaya
        self.cd[nama] = cd * (0.4 if self.ras == "Elf" and self.aktif() else 1)
        self.pukul = 0.4
        dmg, warna = self.kekuatan() * mult, self.warna_alat()
        self.pesan = self.judul = nama
        self.efek_skill(jenis, warna, param, biaya >= 35, self.alat())
        if jenis == "bola":
            self.tembak(param, dmg, status, detik, warna, 1.4 if biaya >= 35 else 0.5, biaya >= 35)
        else:
            self.area(dmg, param, status, detik, jenis == "kerucut")

    def bangkitkan(self):
        if self.lv < 5:
            self.pesan = "Kebangkitan ras terbuka di Level 5."
        elif self.cd_bangkit <= 0:
            self.bangkit, self.cd_bangkit = 15.0, 60.0
            self.pesan = self.judul = f"KEBANGKITAN {self.ras.upper()}!"
            self.efek_skill("ledak", EMAS, 6, True, None)

    def perbarui(self, dt):
        t = pygame.key.get_pressed()
        self.kamera += (t[pygame.K_RIGHT] - t[pygame.K_LEFT]) * 2.2 * dt
        maju = (t[pygame.K_w] or t[pygame.K_UP]) - (t[pygame.K_s] or t[pygame.K_DOWN])
        samping = t[pygame.K_d] - t[pygame.K_a]
        maju, samping = self.analog(maju, samping)
        if self.kunci:
            self.kamera += pygame.mouse.get_rel()[0] * 0.004
            self.arah = self.kamera
        if maju or samping:
            gerak = self.kamera + math.atan2(samping, maju)
            if not self.kunci:
                self.arah = gerak
            v = (7 if t[pygame.K_LCTRL] else 4.5) * dt * (1.15 if self.ras == "Elf" else 1) * (1.2 if self.ras == "Siluman" and self.aktif() else 1)
            nx, nz = self.x + math.sin(gerak) * v, self.z + math.cos(gerak) * v
            if self.bebas(nx, self.z):
                self.x = nx
            if self.bebas(self.x, nz):
                self.z = nz
            self.langkah += dt * 11
        else:
            self.langkah = 0
        for nama in ("pukul", "kebal", "cd_serang", "combo_t", "bangkit", "cd_bangkit"):
            setattr(self, nama, max(0, getattr(self, nama) - dt))
        self.cd = {k: max(0, c - dt) for k, c in self.cd.items()}
        self.perbarui_efek(dt)
        self.energi = min(self.maks_en(), self.energi + (8 + self.lv * 0.2) * (1.5 if self.ras == "Elf" else 1) * dt)
        self.hp = min(self.maks_hp(), self.hp + self.maks_hp() * 0.01 * dt)

        for p in self.peluru[:]:
            p["x"] += p["dx"] * dt
            p["z"] += p["dz"] * dt
            p["umur"] -= dt
            kena = False
            for m in self.musuh[:]:
                if id(m) not in p["sudah"] and math.hypot(m["x"] - p["x"], m["z"] - p["z"]) < (1.6 if m["bos"] else 1.1) + p["r"]:
                    p["sudah"].add(id(m))
                    self.lukai(m, p["dmg"])
                    self.status_musuh(m, p["status"], p["detik"])
                    self.fx("cincin", m["x"], m["z"], p["warna"], 2 + p["r"] * 2, 0.35)
                    if not p["tembus"]:
                        kena = True
                        break
            if kena or p["umur"] <= 0:
                self.peluru.remove(p)
        for a in self.angka[:]:
            a[3] -= dt
            if a[3] <= 0:
                self.angka.remove(a)
        for i in range(len(self.respawn) - 1, -1, -1):
            self.respawn[i] -= dt
            if self.respawn[i] <= 0:
                del self.respawn[i]
                if len(self.musuh) < 14:
                    self.spawn()

        for m in self.musuh[:]:
            for k in ("kena", "beku", "bakar", "stun"):
                m[k] = max(0, m[k] - dt)
            if m["bakar"] > 0:
                m["tik"] -= dt
                if m["tik"] <= 0:
                    m["tik"] = 0.5
                    self.lukai(m, self.dasar() * 0.4)
                    if m not in self.musuh:
                        continue
            if m["beku"] > 0 or m["stun"] > 0:
                continue
            dx, dz = self.x - m["x"], self.z - m["z"]
            d = math.hypot(dx, dz)
            if 1.2 < d < (16 if m["bos"] else 9):
                v = (2.6 if m["bos"] else 2.4) * dt / d
                m["x"] += dx * v
                m["z"] += dz * v
            if d < (2.8 if m["bos"] else 1.5) and self.kebal <= 0:
                self.kebal = 1.0
                if self.coba_hindar() or self.ras == "Siluman" and random.random() < (0.6 if self.aktif() else 0.15):
                    self.pesan = "Menghindar!"
                    continue
                self.hp -= m["atk"] * random.uniform(0.8, 1.2) * (0.4 if self.ras == "Raksasa" and self.aktif() else 1)
        if self.hp <= 0:
            self.beli = int(self.beli * 0.9)
            self.hp, self.energi, self.x, self.z = self.maks_hp(), self.maks_en(), 0, 0
            self.pesan = "Kamu pingsan, kehilangan 10% Beli. Bangkit di kampung."

    # ---------- Toko, simpan, perjalanan ----------
    def buka_toko(self, npc):
        self.npc_aktif, self.status = npc, "toko"
        self.atur_kunci(False)
        isi = []
        if npc == "Pedagang Buah":
            isi.append(("Buah acak (termasuk Kitsune langka) - 600 Beli", self.gacha))
        elif npc == "Pandai Besi":
            for n, d in [(n, d) for n, d in SENJATA.items() if "drop" not in d]:
                tag = " [pakai]" if n == self.senjata_aktif else " [dimiliki]" if n in self.senjata else ""
                isi.append((f"{n} (Lv{d['lv']}) - {d['harga']} Beli{tag}", lambda n=n, d=d: self.beli_item(n, d, self.senjata, "senjata_aktif")))
        elif npc == "Guru Bela Diri":
            for n, d in GAYA.items():
                tag = " [pakai]" if n == self.gaya_aktif else " [dimiliki]" if n in self.gaya else ""
                isi.append((f"{n} (Lv{d['lv']}) - {d['harga']} Beli{tag}", lambda n=n, d=d: self.beli_item(n, d, self.gaya, "gaya_aktif")))
        else:
            for i, z in enumerate(ZONA):
                kunci = "" if i < self.zona_buka and self.lv >= z["lv"] else " [terkunci]"
                isi.append((f"{z['nama']} (Lv{z['lv']}){kunci}", lambda i=i: self.pindah(i)))
        self.toko_isi = isi

    def pilih(self, n):
        if 1 <= n <= len(self.toko_isi):
            self.toko_isi[n - 1][1]()
            if self.status == "toko":
                self.buka_toko(self.npc_aktif)

    def gacha(self):
        if self.beli < 600:
            self.pesan = "Beli kurang (butuh 600)."
            return
        self.beli -= 600
        self.dapat_buah(random.choices(list(SKILL), weights=[45, 30, 15, 7, 3])[0])
        self.simpan(False)

    def beli_item(self, nama, data, milik, atribut):
        if nama in milik:
            setattr(self, atribut, nama)
        elif self.lv < data["lv"]:
            self.pesan = f"Butuh Level {data['lv']}."
        elif self.beli < data["harga"]:
            self.pesan = "Beli kurang."
        else:
            self.beli -= data["harga"]
            milik.append(nama)
            setattr(self, atribut, nama)
            self.pesan = f"{nama} dibeli dan dipakai!"
            self.simpan(False)

    def pindah(self, i):
        if i >= self.zona_buka or self.lv < ZONA[i]["lv"]:
            self.pesan = f"Belum bisa. Kalahkan bos pulau sebelumnya dan capai Level {ZONA[i]['lv']}."
            return
        self.reset_dunia(i)
        self.status = "main"
        self.pesan = f"Tiba di {ZONA[i]['nama']}. Kalahkan 10 monster untuk memanggil bos!"

    def simpan(self, info=True):
        kunci = ("ras", "lv", "exp", "beli", "buah", "buah_aktif", "gaya", "gaya_aktif", "senjata",
                 "senjata_aktif", "zona_buka", "bos_selesai")
        SIMPAN.write_text(json.dumps({k: getattr(self, k) for k in kunci}))
        if info:
            self.pesan = "Game disimpan."

    def muat(self):
        if not SIMPAN.exists():
            return
        for k, v in json.loads(SIMPAN.read_text()).items():
            setattr(self, k, v)
        self.hp, self.energi, self.status = self.maks_hp(), self.maks_en(), "main"
        self.reset_dunia(0)
        self.pesan = "Simpanan dimuat."

    def bicara(self):
        for (nx, nz), (nama, _) in NPC.items():
            if math.hypot(self.x - nx, self.z - nz) < 2.5:
                self.buka_toko(nama)
                return
        self.pesan = "Tidak ada yang bisa diajak bicara di sini."

    def hud(self):
        L = self.layar

        def bar(y, nilai, maks, warna, label):
            pygame.draw.rect(L, (35, 35, 70), (28, y, 340, 26), border_radius=13)
            pygame.draw.rect(L, warna, (28, y, max(26, 340 * min(1, nilai / maks)), 26), border_radius=13)
            self.teks(label, 198, y + 13, kecil=True)

        bar(20, self.hp, self.maks_hp(), (255, 110, 135), f"HP {int(self.hp)}/{self.maks_hp()}")
        bar(52, self.energi, self.maks_en(), (90, 170, 255), f"Energi {int(self.energi)}/{self.maks_en()}")
        bar(84, self.exp, self.perlu(), (120, 220, 130), f"Level {self.lv}   EXP {self.exp}/{self.perlu()}")
        self.teks(f"{ZONA[self.zona]['nama']}   Beli {self.beli}   Ras {self.ras}", 198, 126, kecil=True)
        self.hotbar()
        if self.judul_t > 0:
            self.teks(self.judul.upper(), W / 2, 110, self.warna_alat(), besar=True)
        status = f"AKTIF {self.bangkit:.0f}s" if self.aktif() else f"jeda {self.cd_bangkit:.0f}s" if self.cd_bangkit > 0 else "SIAP" if self.lv >= 5 else "Lv5"
        self.teks(f"G Bangkit: {status}", W - 140, 30, kecil=True)
        for m in self.musuh:
            sx, sy, d = self.titik_layar(m["x"], 6.5 if m["bos"] else 2.7, m["z"])
            if d > 1 and d < 30:
                lebar = 90 if m["bos"] else 46
                pygame.draw.rect(L, (35, 35, 70), (sx - lebar / 2, sy, lebar, 6))
                pygame.draw.rect(L, (255, 90, 110), (sx - lebar / 2, sy, lebar * max(0, m["hp"]) / m["maks"], 6))
                if m["bos"]:
                    self.teks(m["nama"], sx, sy - 14, (255, 220, 120), kecil=True)
        for a in self.angka:
            sx, sy, d = self.titik_layar(a[0], 3 + (1 - a[3]) * 1.5, a[1])
            if d > 1:
                self.teks(str(a[2]), sx, sy, (255, 240, 150))

    # ---------- Mesin 3D ----------
    def proyeksi(self, x, y, z):
        """Ubah titik dunia ke koordinat kamera (kanan, atas, depan)."""
        x, y, z = x - self.cx, y - 5.5, z - self.cz
        kanan = x * self.cos - z * self.sin
        depan = x * self.sin + z * self.cos
        return kanan, y * 0.92 + depan * 0.39, depan * 0.92 - y * 0.39

    def poligon(self, titik, warna, tepi=None, tebal=1):
        if any(p[2] < 0.5 for p in titik):
            return
        layar = [(W / 2 + p[0] * FOKUS / p[2], H / 2 - p[1] * FOKUS / p[2]) for p in titik]
        pygame.draw.polygon(self.layar, warna, layar)
        if tebal:
            pygame.draw.polygon(self.layar, tepi or campur(warna, (60, 35, 70), 0.5), layar, tebal)

    def model(self, mx, mz, balok, putar=0.0, tebal=1):
        c, s = math.cos(putar), math.sin(putar)
        sisi_tampak = []
        for x, y, z, hw, h, hd, warna in balok:
            titik = []
            for dz in (-hd, hd):
                for dy in (0, h):
                    for dx in (-hw, hw):
                        lx, lz = x + dx, z + dz
                        titik.append((mx + lx * c + lz * s, y + dy, mz - lx * s + lz * c))
            bias = 0.4 if min(hw * 2, h, hd * 2) < 0.1 else 0     # hiasan tipis digambar paling akhir
            terang = campur(warna, (255, 246, 210), 0.25)
            gelap = campur(warna, (75, 85, 170), 0.38)
            for n, idx in SISI:
                nx, ny, nz = n[0] * c + n[2] * s, n[1], -n[0] * s + n[2] * c
                p = [titik[k] for k in idx]
                tx, ty, tz = (sum(q[a] for q in p) / 4 for a in range(3))
                if nx * (self.cx - tx) + ny * (5.5 - ty) + nz * (self.cz - tz) > 0:
                    kam = [self.proyeksi(*q) for q in p]
                    dep = sum(q[2] for q in kam) / 4
                    cahaya = nx * CAHAYA_MATAHARI[0] + ny * CAHAYA_MATAHARI[1] + nz * CAHAYA_MATAHARI[2]
                    ton = terang if cahaya > 0.7 else warna if cahaya > 0.1 else gelap
                    ton = campur(ton, KABUT, min(0.8, (max(dep, 0) / 44) ** 1.6))
                    sisi_tampak.append((dep - bias, kam, ton))
        for _, kam, ton in sorted(sisi_tampak, key=lambda a: -a[0]):
            self.poligon(kam, ton, campur(ton, (60, 35, 70), 0.55), tebal)

    def teks(self, isi, x, y, warna=PUTIH, besar=False, kecil=False):
        huruf = self.fb if besar else self.fk if kecil else self.f
        r = huruf.size(isi)
        for geser, w in ((2, HITAM), (0, warna)):
            self.layar.blit(huruf.render(isi, True, w), (x - r[0] / 2 + geser, y - r[1] / 2 + geser))

    def siapkan(self):
        self.langit = pygame.Surface((W, H))
        for y in range(H):
            self.langit.fill(campur(LANGIT_ATAS, LANGIT_BAWAH, min(1, y / 260)), (0, y, W, 1))
        self.glow = {}
        self.tirai_kilat = pygame.Surface((W, H))
        self.cahaya = pygame.Surface((420, 420))
        for r in range(210, 0, -6):
            k = int(95 * (1 - r / 210) ** 2)
            pygame.draw.circle(self.cahaya, (k, int(k * 0.9), int(k * 0.6)), (210, 210), r)
        a = random.Random(11)
        self.flora = [(a.uniform(-30, 30), a.uniform(-30, 30), a.random() < 0.3, a.choice(BUNGA), a.uniform(0, 6))
                      for _ in range(520)]
        self.partikel = [(a.uniform(0, W), a.uniform(0, H), a.uniform(15, 40), a.uniform(2, 5)) for _ in range(36)]
        self.awan = [(a.uniform(0, 1600), a.uniform(20, 120), a.uniform(0.7, 1.4)) for _ in range(7)]

    def titik_layar(self, x, y, z):
        k, a, d = self.proyeksi(x, y, z)
        return W / 2 + k * FOKUS / d, H / 2 - a * FOKUS / d, d

    def gambar(self):
        L = self.layar
        self.sin, self.cos = math.sin(self.kamera), math.cos(self.kamera)
        bahu = 1.2 if self.kunci else 0        # kamera geser ke kanan saat shift lock
        self.cx = self.x - self.sin * 9 + self.cos * bahu
        self.cz = self.z - self.cos * 9 - self.sin * bahu
        waktu = pygame.time.get_ticks() / 1000

        L.blit(self.langit, (0, 0))
        sx = W / 2 + ((0.8 - self.kamera + math.pi) % math.tau - math.pi) * FOKUS
        pygame.draw.circle(L, (255, 252, 225), (int(sx), 95), 38)
        for cx, cy, k in self.awan:
            x = (cx - self.kamera * 260) % (W + 500) - 250
            for dx, dy, r in ((0, 0, 40), (45, 8, 32), (-45, 10, 30), (15, -14, 30)):
                pygame.draw.ellipse(L, (255, 255, 255), (x + (dx - r) * k, cy + (dy - r * 0.6) * k, 2 * r * k, 1.2 * r * k))
        for warna, dasar, tinggi, laju, fase in (((170, 200, 235), 80, 55, 180, 0), ((150, 195, 215), 82, 35, 320, 2)):
            garis = [(0, 90)]
            for x in range(0, W + 41, 40):
                u = (x + self.kamera * laju) * 0.006 + fase
                garis.append((x, dasar - tinggi * (0.55 + 0.45 * math.sin(u)) - 0.3 * tinggi * math.sin(u * 2.3)))
            pygame.draw.polygon(L, warna, garis + [(W, 90)])
        L.fill(campur((120, 200, 100), KABUT, 0.55), (0, 75, W, H - 75))

        for i in range(-32, 32, 2):                      # tanah petak-petak
            for j in range(-32, 32, 2):
                if abs(i - self.x) > JARAK_TANAH or abs(j - self.z) > JARAK_TANAH:
                    continue
                d = self.proyeksi(i + 1, 0, j + 1)[2]
                if d > JARAK_LIHAT:
                    continue
                if math.hypot(i + 13, j + 13) < 4.2:
                    warna = campur((70, 170, 235), (170, 230, 255), 0.5 + 0.5 * math.sin(waktu * 2 + i + j))
                elif -2 <= i < 2 or -2 <= j < 2:
                    warna = ZONA[self.zona]["jalan"]
                else:
                    warna = campur(*ZONA[self.zona]["tanah"], ((i * 7 + j * 13) % 5) / 5)
                warna = campur(warna, KABUT, min(0.8, (max(d, 0) / 44) ** 1.6))
                self.poligon([self.proyeksi(p, 0, q) for p, q in
                              ((i, j), (i + 2, j), (i + 2, j + 2), (i, j + 2))], warna, tebal=0)

        for fx, fz, bunga, warna, fase in self.flora:     # rumput liar dan bunga
            if abs(fx - self.x) > 16 or abs(fz - self.z) > 16 or -2 <= fx < 2 or -2 <= fz < 2:
                continue
            if math.hypot(fx + 12, fz + 12) < 4.4 or self.proyeksi(fx, 0, fz)[2] < 1:
                continue
            x0, y0, d = self.titik_layar(fx, 0, fz)
            x1, y1, _ = self.titik_layar(fx + math.sin(waktu * 2 + fase) * 0.1, 0.55 if bunga else 0.45, fz)
            hijau = campur((70, 175, 75), KABUT, min(0.8, (max(d, 0) / 44) ** 1.6))
            pygame.draw.line(L, hijau, (x0, y0), (x1, y1), 2)
            if bunga:
                r = max(2, int(0.15 * FOKUS / d))
                pygame.draw.circle(L, warna, (x1, y1), r)
                pygame.draw.circle(L, (255, 220, 90), (x1, y1), max(1, r // 3))
            else:
                pygame.draw.line(L, hijau, (x0 + 3, y0), (x1 + 5, y1 + 3), 2)

        ayun = math.sin(self.langkah) * 0.25
        objek = [(x, z, m, 0, 1) for x, z, m in self.rumah]
        objek += [(x, z, self.model_pohon[v], 0, 1) for x, z, v in self.pohon]
        for (nx, nz), (nama, warna) in NPC.items():
            objek.append((nx, nz, orang(warna, (70, 60, 90), rambut=(235, 235, 240), jubah=campur(warna, (40, 40, 80), 0.4)),
                          math.atan2(self.x - nx, self.z - nz), 2))
            sx, sy, d = self.titik_layar(nx, 3, nz)
            if 1 < d < 25:
                self.teks(nama, sx, sy, (255, 240, 170), kecil=True)
        baju = (255, 120, 120) if self.kebal > 0.8 else RAS[self.ras][1]
        objek.append((self.x, self.z, orang(baju, (60, 90, 170), ayun, self.pukul > 0, (45, 60, 120)) + self.model_pegang(), self.arah, 2))
        objek += self.objek_lain()
        for i, m in enumerate(self.musuh):
            warna = (255, 255, 255) if m["kena"] > 0 else (170, 220, 255) if m["beku"] > 0 else m["warna"]
            skala = 2.6 if m["bos"] else 1 + self.zona * 0.12
            objek.append((m["x"], m["z"], monster(warna, skala, abs(math.sin(waktu * 4 + i)) * 0.35),
                          math.atan2(self.x - m["x"], self.z - m["z"]), 2))
        dalam = [(self.proyeksi(o[0], 1, o[1])[2], o) for o in objek]
        for d, (x, z, balok, putar, tebal) in sorted(dalam, key=lambda a: -a[0]):
            if 1 < d < JARAK_MODEL:
                self.model(x, z, balok, putar, tebal)

        self.gambar_efek(waktu)
        for px, py, laju, ukuran in self.partikel:        # kelopak bunga melayang
            x = (px + waktu * laju) % W
            y = (py + waktu * laju * 0.6 + math.sin(waktu + px) * 20) % H
            pygame.draw.ellipse(L, (255, 215, 230), (x, y, ukuran * 1.8, ukuran))
        if -210 < sx < W + 210:                           # cahaya (bloom) matahari
            L.blit(self.cahaya, (sx - 210, 95 - 210), special_flags=pygame.BLEND_RGB_ADD)

        if self.getar > 0:
            a = int(self.getar * 18)
            L.scroll(random.randint(-a, a), random.randint(-a, a))
        if self.kilat > 0:
            self.tirai_kilat.fill(self.warna_kilat)
            self.tirai_kilat.set_alpha(int(self.kilat * 220))
            L.blit(self.tirai_kilat, (0, 0))
        if self.kunci:
            pygame.draw.circle(L, PUTIH, (W // 2, H // 2), 9, 2)
            pygame.draw.circle(L, PUTIH, (W // 2, H // 2), 2)
        self.hud()
        panel = pygame.Surface((760, 34), pygame.SRCALPHA)
        pygame.draw.rect(panel, (20, 25, 60, 170), (0, 0, 760, 34), border_radius=17)
        L.blit(panel, (W // 2 - 380, H - 169))
        self.teks(self.pesan, W / 2, H - 152, (255, 235, 170), kecil=True)
        self.teks("WASD jalan | 1/2/3 atau scroll: hotbar | T ganti isi | Q dash | I tas | O online | V aura | F instinct | Klik/Spasi serang | Z X C skill | G bangkit | E NPC | K simpan",
                  W / 2, H - 16, kecil=True)
        if self.status in ("judul", "toko"):
            tirai = pygame.Surface((W, H), pygame.SRCALPHA)
            tirai.fill((10, 15, 40, 170))
            L.blit(tirai, (0, 0))
        if self.status == "judul":
            self.teks("KAMPUNG ANIME: PETUALANGAN", W / 2, 120, EMAS, besar=True)
            self.teks("Pilih Ras (tekan angka):", W / 2, 200)
            for i, r in enumerate(RAS_LIST):
                self.teks(f"{i + 1}. {r} - {RAS[r][0]}", W / 2, 250 + i * 46)
            self.teks("L: lanjutkan simpanan" if SIMPAN.exists() else "Taklukkan 3 Sea dan capai Level 50!", W / 2, 470)
        elif self.status == "toko":
            n = len(self.toko_isi)
            pygame.draw.rect(L, (30, 35, 70), (W // 2 - 420, 120, 840, 110 + n * 48), border_radius=24)
            self.teks(f"{self.npc_aktif}   (Beli {self.beli}, Level {self.lv})", W / 2, 160, EMAS)
            for i, (label, _) in enumerate(self.toko_isi):
                self.teks(f"{i + 1}. {label}", W / 2, 215 + i * 48)
            self.teks("ESC: tutup", W / 2, 225 + n * 48, kecil=True)

    # ---------- Loop utama ----------
    def jalan(self):
        while True:
            dt = min(self.jam.tick(FPS) / 1000, 0.05)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if self.sentuh(e):
                    continue
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and self.status == "main":
                    klik = [s for i, s in enumerate(SLOT) if not self.kunci and self.kotak_slot(i).collidepoint(e.pos)]
                    if klik:
                        self.pilih_slot(klik[0])
                    else:
                        self.serang()
                if e.type == pygame.MOUSEWHEEL and self.status == "main":
                    self.pilih_slot(SLOT[(SLOT.index(self.mode_serang) - e.y) % 3])
                if e.type != pygame.KEYDOWN:
                    continue
                k = e.key
                if k == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                elif self.status == "judul":
                    if pygame.K_1 <= k <= pygame.K_4:
                        self.baru(RAS_LIST[k - pygame.K_1])
                    elif k == pygame.K_l:
                        self.muat()
                elif self.status == "kode":
                    self.ketik(k)
                elif self.status == "toko":
                    if k == pygame.K_ESCAPE:
                        self.status = "main"
                    elif pygame.K_1 <= k <= pygame.K_9:
                        self.pilih(k - pygame.K_0)
                elif k in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                    self.atur_kunci(not self.kunci)
                elif k == pygame.K_ESCAPE:
                    self.atur_kunci(False)
                elif k == pygame.K_SPACE:
                    self.serang()
                elif k == pygame.K_e:
                    self.bicara()
                elif k in (pygame.K_z, pygame.K_x, pygame.K_c):
                    self.pakai_skill((pygame.K_z, pygame.K_x, pygame.K_c).index(k))
                elif self.tombol(k):
                    pass
                elif k == pygame.K_t:
                    self.ganti_isi()
                elif k in (pygame.K_1, pygame.K_2, pygame.K_3):
                    self.pilih_slot(SLOT[k - pygame.K_1])
                elif k == pygame.K_g:
                    self.bangkitkan()
                elif k == pygame.K_k:
                    self.simpan()
            if self.status == "main":
                self.perbarui(dt)
            self.gambar()
            pygame.display.flip()


# ================= FITUR TAMBAHAN =================
from collections import deque

try:
    import paho.mqtt.client as mqtt     # hanya untuk online
except ImportError:
    mqtt = None
ZONA[:] = [ZONA[0], ZONA[2], ZONA[3]]
for z_, n_, l_ in zip(ZONA, ("Sea 1 - Kampung", "Sea 2 - Gurun", "Sea 3 - Salju"), (1, 15, 30)):
    z_["nama"], z_["lv"] = n_, l_
SKILL["Kitsune"] = [("Api Rubah", "bola", 14, 1, 3.5, 20, "bakar", 3), ("Tarian Ekor", "ledak", 30, 5, 7, 7, "bakar", 4),
                    ("Amukan Kitsune", "ledak", 55, 13, 17, 11, "stun", 3)]
WARNA_BUAH["Kitsune"] = (80, 180, 255)
for n_, a_, w_ in (("Pedang Slime", 60, (90, 230, 190)), ("Tongkat Firaun", 220, (255, 200, 40)), ("Pedang Naga Es", 600, (140, 210, 255))):
    SENJATA[n_] = {"lv": 1, "harga": 0, "atk": a_, "jeda": 0.38, "range": 3.6, "drop": True}
    SKILL_SENJATA[n_], WARNA_ALAT[n_] = SKILL_SENJATA["Katana"], w_
NPC.update({(6, 0): ("Pemberi Quest", (90, 200, 90)), (-6, 0): ("Tetua Ras", (230, 230, 240)),
            (0, 7): ("Guru Haki", (90, 60, 140)), (0, -7): ("Ahli Buah V2", (60, 200, 220))})


def orang(baju, celana, ayun=0.0, pukul=False, rambut=RAMBUT, jubah=None):
    """Avatar kotak ala Roblox."""
    t = 0.55 if pukul else -ayun
    return [kotak(-0.25, 0, ayun, 0.48, 0.9, 0.5, celana), kotak(0.25, 0, -ayun, 0.48, 0.9, 0.5, celana),
            kotak(0, 0.9, 0, 1.0, 0.95, 0.5, baju), kotak(-0.75, 0.95, -ayun, 0.46, 0.9, 0.48, KULIT),
            kotak(0.75, 0.95, t, 0.46, 0.9, 0.48, KULIT), kotak(0, 1.88, 0, 0.7, 0.65, 0.65, KULIT),
            kotak(0, 2.53, -0.03, 0.78, 0.18, 0.75, rambut), kotak(0, 2.05, -0.36, 0.78, 0.5, 0.1, rambut),
            kotak(-0.15, 2.22, 0.34, 0.09, 0.14, 0.03, HITAM), kotak(0.15, 2.22, 0.34, 0.09, 0.14, 0.03, HITAM),
            kotak(0, 2.03, 0.34, 0.3, 0.06, 0.03, HITAM)]


class GameUtama(Game):
    def __init__(self):
        super().__init__()
        self.mq, self.room, self.lain, self.kirim_t, self.ketikan = None, None, {}, 0, ""
        self.id_saya, self.masuk = f"{random.getrandbits(40):x}", deque(maxlen=200)

    def baru(self, ras="Manusia"):
        self.v2, self.haki, self.bahan, self.race_v, self.quest = [], [], {}, 1, None
        self.aura = self.instinct = False
        self.hindar, self.isi_hindar, self.cd_dash, self.halaman = 4, 0.0, 0.0, 0
        super().baru(ras)

    def simpan(self, info=True):
        super().simpan(info)
        data = json.loads(SIMPAN.read_text())
        data.update({k: getattr(self, k) for k in ("v2", "haki", "bahan", "race_v", "quest")})
        SIMPAN.write_text(json.dumps(data))

    def muat(self):
        super().muat()
        self.zona_buka = min(self.zona_buka, len(ZONA))
        self.hp = self.maks_hp()

    def maks_hp(self):
        return int(super().maks_hp() * (1 + 0.1 * (self.race_v - 1)))

    def dasar(self):
        return super().dasar() * (1 + 0.15 * (self.race_v - 1)) * (1.3 if self.aura else 1)

    def kekuatan(self):
        return super().kekuatan() * (1.5 if self.alat() in self.v2 else 1)

    def bangkitkan(self):
        lama = self.cd_bangkit
        super().bangkitkan()
        if self.race_v >= 4 and lama <= 0 < self.cd_bangkit:
            self.bangkit = 30.0

    def coba_hindar(self):
        if not self.instinct or self.hindar <= 0:
            return False
        self.hindar -= 1
        self.pesan = f"Instinct! Menghindar ({self.hindar}/4)"
        self.fx("cincin", self.x, self.z, (120, 220, 255), 2.5, 0.3)
        return True

    def tombol(self, k):
        if k == pygame.K_q and self.cd_dash <= 0:
            for _ in range(20):
                nx, nz = self.x + math.sin(self.arah) * 0.3, self.z + math.cos(self.arah) * 0.3
                if not self.bebas(nx, nz):
                    break
                self.x, self.z = nx, nz
                self.semburan(nx, nz, PUTIH, 2, 2)
            self.cd_dash, self.kebal = 1.2, max(self.kebal, 0.4)
        elif k == pygame.K_v:
            if "Aura" in self.haki:
                self.aura = not self.aura
            else:
                self.pesan = "Beli Aura di Guru Haki."
        elif k == pygame.K_f:
            if "Instinct" in self.haki:
                self.instinct = not self.instinct
            else:
                self.pesan = "Beli Instinct di Guru Haki."
        elif k == pygame.K_o:
            self.atur_kunci(False)
            self.buka_toko("Online")
        elif k == pygame.K_i:
            self.halaman = 0
            self.atur_kunci(False)
            self.buka_toko("Tas")
        else:
            return k == pygame.K_q
        return True

    def perbarui(self, dt):
        super().perbarui(dt)
        self.cd_dash = max(0, self.cd_dash - dt)
        if self.hindar < 4:
            self.isi_hindar += dt
            if self.isi_hindar >= 6:
                self.hindar, self.isi_hindar = self.hindar + 1, 0
        if self.aura:
            self.energi = max(0, self.energi - 6 * dt)
            self.aura = self.energi > 0
            self.semburan(self.x, self.z, (150, 60, 220), 1, 2, 1.3)
        self.jaringan(dt)

    def mati(self, m):
        super().mati(m)
        if m["bos"]:
            self.kill_zona = 0
            bahan = ("Inti Slime", "Mahkota Firaun", "Sisik Naga")[self.zona]
            self.bahan[bahan] = self.bahan.get(bahan, 0) + 1
            senjata = ("Pedang Slime", "Tongkat Firaun", "Pedang Naga Es")[self.zona]
            self.pesan = f"DROP: {bahan}"
            if senjata not in self.senjata and random.random() < 0.4:
                self.senjata.append(senjata)
                self.pesan += f" + {senjata}!"
        if m["bos"] or random.random() < 0.3:
            self.bahan["Fragmen"] = self.bahan.get("Fragmen", 0) + (5 if m["bos"] else 1)
        q = self.quest
        if q and q[0] == m["nama"]:
            q[1] -= 1
            if q[1] <= 0:
                self.exp, self.beli, self.quest = self.exp + q[2], self.beli + q[3], None
                self.pesan = f"QUEST SELESAI! +{q[2]} EXP +{q[3]} Beli"
        self.simpan(False)

    def bayar(self, lv, beli, frag):
        if self.lv < lv or self.beli < beli or self.bahan.get("Fragmen", 0) < frag:
            self.pesan = f"Butuh Lv{lv}, {beli} Beli, {frag} Fragmen."
            return False
        self.beli -= beli
        self.bahan["Fragmen"] = self.bahan.get("Fragmen", 0) - frag
        return True

    def naik_ras(self):
        if self.race_v >= 4:
            return
        if self.race_v == 3 and not self.bahan.get("Sisik Naga"):
            self.pesan = "V4 butuh Sisik Naga dari bos Sea 3."
        elif self.bayar(*((10, 2000, 5), (25, 10000, 15), (40, 40000, 30))[self.race_v - 1]):
            self.race_v += 1
            self.pesan = f"Ras {self.ras} naik ke V{self.race_v}!"
            self.simpan(False)

    def buat_v2(self, nama):
        if nama and nama not in self.v2 and self.bayar(15, 8000, 10):
            self.v2.append(nama)
            self.pesan = f"{nama} V2 terbuka!"
            self.simpan(False)

    def beli_haki(self, nama, lv, harga):
        if nama not in self.haki and self.bayar(lv, harga, 0):
            self.haki.append(nama)
            self.simpan(False)

    def ambil_quest(self, data, jumlah):
        self.quest = [data[0], jumlah, data[4] * jumlah, data[5] * jumlah]
        self.pesan = f"Quest: kalahkan {jumlah} {data[0]}"

    def pakai(self, slot, nama):
        setattr(self, slot + "_aktif", nama)
        self.mode_serang = slot

    def halaman_lanjut(self):
        self.halaman += 1

    def buka_toko(self, npc):
        z, v = ZONA[self.zona], lambda n: " V2" if n in self.v2 else ""
        if npc == "Pemberi Quest":
            isi = [(f"Kalahkan {j} {d[0]}", lambda d=d, j=j: self.ambil_quest(d, j))
                   for d, j in ((z["monster"][0], 5), (z["monster"][1], 5), (z["bos"], 1))]
        elif npc == "Tetua Ras":
            isi = [(f"Upgrade Ras (sekarang V{self.race_v}, maks V4)", self.naik_ras)]
        elif npc == "Guru Haki":
            isi = [(f"{n} - Lv{l}, {h} Beli{' [dimiliki]' if n in self.haki else ''}", lambda n=n, l=l, h=h: self.beli_haki(n, l, h))
                   for n, l, h in (("Aura", 8, 3000), ("Instinct", 12, 5000))]
        elif npc == "Ahli Buah V2":
            isi = [(f"V2 {s}: {self.alat(s) or '-'}{v(self.alat(s))} (Lv15, 8000, 10 Frag)", lambda s=s: self.buat_v2(self.alat(s)))
                   for s in ("buah", "gaya")]
        elif npc == "Online":
            isi = [("Buat room baru", self.buat_room), ("Gabung room teman (ketik kode)", self.minta_kode)]
            if self.room:
                isi.append((f"Keluar dari room {self.room}", self.keluar_room))
        elif npc == "Tas":
            semua = [(f"{s.title()}: {n}{v(n)}{' [pakai]' if n == self.alat(s) else ''}", lambda s=s, n=n: self.pakai(s, n))
                     for s, daftar in (("senjata", self.senjata), ("gaya", self.gaya), ("buah", self.buah)) for n in daftar]
            semua += [(f"Bahan: {n} x{j}", lambda: None) for n, j in self.bahan.items()]
            hal = self.halaman % max(1, (len(semua) + 7) // 8)
            isi = semua[hal * 8:hal * 8 + 8] + [("Halaman berikutnya", self.halaman_lanjut)]
        else:
            return super().buka_toko(npc)
        self.npc_aktif, self.status, self.toko_isi = npc, "toko", isi
        self.atur_kunci(False)

    def model_pegang(self):
        w, b = self.warna_alat(), []
        if self.mode_serang == "senjata":
            panjang = 2.4 if "Tombak" in self.senjata_aktif or "Tongkat" in self.senjata_aktif else 1.4
            b = [kotak(0.75, 1.0, 0.35, 0.14, 0.14, 0.45, (90, 55, 35)), kotak(0.75, 0.9, 0.62, 0.5, 0.34, 0.12, EMAS),
                 kotak(0.75, 0.98, 0.68 + panjang / 2, 0.12, 0.22, panjang, w),
                 kotak(0.75, 1.03, 0.73 + panjang, 0.11, 0.12, 0.25, PUTIH)]
        elif self.mode_serang == "buah" and self.buah_aktif:
            b = [kotak(0.75, 0.8, 0.45, 0.35, 0.35, 0.35, w)]
            if self.buah_aktif == "Kitsune":
                b += [kotak(x, 2.7, 0, 0.2, 0.4, 0.15, w) for x in (-0.28, 0.28)]
                for x in (-0.8, -0.4, 0, 0.4, 0.8):
                    b += [kotak(x, 0.9, -0.65, 0.22, 0.25, 0.7, w), kotak(x * 1.5, 1.2, -1.15, 0.25, 0.7 - abs(x) * 0.3, 0.3, PUTIH)]
        if self.aura:
            b += [kotak(x, 0.93, 0, 0.5, 0.4, 0.52, (45, 20, 60)) for x in (-0.75, 0.75)]
        return b

    def gabung(self, kode):
        self.keluar_room()
        self.status = "main"
        if mqtt is None:
            self.pesan = "Online butuh: py -m pip install paho-mqtt"
            return
        topik = f"kampunganime-v1/{kode}/"
        antrean = self.masuk

        def tersambung(c, data, flags, hasil, sifat):
            c.subscribe(topik + "+")

        def terima(c, data, pesan):
            antrean.append((pesan.topic[len(topik):], pesan.payload))

        self.mq = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.mq.on_connect, self.mq.on_message = tersambung, terima
        self.mq.connect_async("broker.hivemq.com", 1883, 30)
        self.mq.loop_start()
        self.room, self.topik = kode, topik
        self.pesan = f"Room {kode}. Bagikan kode ini ke temanmu!"

    def keluar_room(self):
        if self.mq:
            self.mq.disconnect()
            self.mq.loop_stop()
        self.mq, self.room, self.lain = None, None, {}
        self.masuk.clear()
        self.status = "main"
        self.pesan = "Mode offline."

    def buat_room(self):
        self.gabung("".join(random.choice("0123456789") for _ in range(6)))

    def minta_kode(self):
        self.status, self.ketikan = "kode", ""

    def ketik(self, k):
        angka = pygame.key.name(k).strip("[]")
        if k == pygame.K_ESCAPE:
            self.status = "main"
        elif k == pygame.K_BACKSPACE:
            self.ketikan = self.ketikan[:-1]
        elif len(angka) == 1 and angka.isdigit():
            self.ketikan += angka
            if len(self.ketikan) == 6:
                self.gabung(self.ketikan)

    def gambar(self):
        super().gambar()
        if self.status == "kode":
            pygame.draw.rect(self.layar, (30, 35, 70), (W // 2 - 300, 220, 600, 220), border_radius=24)
            self.teks("Ketik 6 angka kode room", W / 2, 260, EMAS)
            self.teks(" ".join(self.ketikan.ljust(6, "_")), W / 2, 330, besar=True)
            self.teks("Backspace: hapus   ESC: batal", W / 2, 405, kecil=True)

    def jaringan(self, dt):
        if not self.mq:
            return
        kini = pygame.time.get_ticks()
        while self.masuk:
            siapa, isi = self.masuk.popleft()
            try:
                x, z, arah, zona = (float(v) for v in json.loads(isi))
            except (ValueError, TypeError):
                continue
            if siapa != self.id_saya and (siapa in self.lain or len(self.lain) < 8):
                self.lain[siapa] = ((x, z, arah, zona), kini)
        self.lain = {a: v for a, v in self.lain.items() if kini - v[1] < 5000}
        self.kirim_t -= dt
        if self.kirim_t <= 0 and self.mq.is_connected():
            self.kirim_t = 0.1
            self.mq.publish(self.topik + self.id_saya, json.dumps([round(self.x, 2), round(self.z, 2), round(self.arah, 2), self.zona]))

    def objek_lain(self):
        return [(x, z, orang((250, 140, 40), (60, 60, 80)), arah, 2)
                for (x, z, arah, zona), _ in self.lain.values() if zona == self.zona]

    def sentuh(self, e):
        return False

    def analog(self, maju, samping):
        return maju, samping

    def hud(self):
        super().hud()
        q = self.quest
        self.teks(f"Ras V{self.race_v}  Fragmen {self.bahan.get('Fragmen', 0)}  Aura {'ON' if self.aura else 'off'}  "
                  f"Instinct {self.hindar if self.instinct else 'off'}", 220, 150, kecil=True)
        if not self.room:
            info = "Offline  (tekan O untuk online)"
        elif self.mq.is_connected():
            info = f"Room {self.room}  |  teman: {len(self.lain)}"
        else:
            info = f"Room {self.room}  |  menyambung..."
        self.teks(info, 220, 198, (150, 230, 255), kecil=True)
        self.teks(f"Quest: {q[0]} sisa {q[1]}" if q else "Quest: - (NPC hijau)", 220, 174, (255, 230, 150), kecil=True)


# ---------- Kontrol sentuh (hanya Android) ----------
class GameSentuh(GameUtama):
    def __init__(self):
        global W, FPS, JARAK_TANAH, JARAK_LIHAT, JARAK_MODEL
        self.jari, self.cache = {}, {}
        # samakan rasio gambar dengan layar HP supaya penuh
        pygame.display.init()
        info = pygame.display.Info()
        W = int(H * max(info.current_w, info.current_h) / max(1, min(info.current_w, info.current_h)))
        FPS, JARAK_TANAH, JARAK_LIHAT, JARAK_MODEL = 30, 13, 26, 28
        super().__init__()

    # ---------- versi ringan untuk HP ----------
    def siapkan(self):
        super().siapkan()
        self.flora, self.awan, self.partikel = self.flora[:70], self.awan[:3], []
        self.cahaya = pygame.Surface((1, 1))

    def pendar(self, x, y, warna, r):
        pass        # cahaya berpendar paling berat, dimatikan di HP

    def semburan(self, x, z, warna, n=20, kuat=6, y=1.0):
        super().semburan(x, z, warna, max(1, n // 5), kuat, y)
        del self.percik[:-60]

    def teks(self, isi, x, y, warna=PUTIH, besar=False, kecil=False):
        kunci = (isi, tuple(warna), besar, kecil)
        g = self.cache.get(kunci)
        if g is None:
            huruf = self.fb if besar else self.fk if kecil else self.f
            depan = huruf.render(isi, True, warna)
            g = pygame.Surface((depan.get_width() + 2, depan.get_height() + 2), pygame.SRCALPHA)
            g.blit(huruf.render(isi, True, HITAM), (2, 2))
            g.blit(depan, (0, 0))
            if len(self.cache) > 300:
                self.cache.clear()
            self.cache[kunci] = g
        self.layar.blit(g, g.get_rect(center=(x, y)))

    def daftar_tombol(self):
        """(kotak, tulisan, tombol keyboard) sesuai layar yang sedang tampil."""
        def k(x, y, w, h, teks, kode):
            return pygame.Rect(x, y, w, h), teks, kode
        if self.status == "judul":
            nama = [(r, pygame.K_1 + i) for i, r in enumerate(RAS_LIST)] + [("LANJUTKAN", pygame.K_l)]
            return [k(10 + i * W // 5, H - 90, W // 5 - 20, 74, t, c) for i, (t, c) in enumerate(nama)]
        if self.status == "toko":
            return [k(W // 2 - 420, 80 + i * 58, 840, 52, t, pygame.K_1 + i) for i, (t, _) in enumerate(self.toko_isi[:9])] + [
                k(W // 2 - 140, H - 84, 280, 66, "TUTUP", pygame.K_ESCAPE)]
        if self.status == "kode":
            isi = [(str(i), pygame.K_0 + i) for i in range(1, 10)] + [("Hapus", pygame.K_BACKSPACE), ("0", pygame.K_0), ("Batal", pygame.K_ESCAPE)]
            return [k(W // 2 - 190 + i % 3 * 130, 450 + i // 3 * 64, 120, 58, t, c) for i, (t, c) in enumerate(isi)]
        kecil = [("Bicara", pygame.K_e), ("Tas", pygame.K_i), ("Online", pygame.K_o), ("Simpan", pygame.K_k),
                 ("Bangkit", pygame.K_g), ("Aura", pygame.K_v), ("Instinct", pygame.K_f), ("Ganti", pygame.K_t)]
        hasil = [k(W - 92 - i % 4 * 90, 70 + i // 4 * 62, 84, 54, t, c) for i, (t, c) in enumerate(kecil)]
        return hasil + [k(W - 150, H - 140, 130, 120, "SERANG", pygame.K_SPACE), k(W - 262, H - 110, 100, 90, "DASH", pygame.K_q)]

    def sentuh(self, e):
        if e.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION, pygame.MOUSEWHEEL):
            return True
        if e.type == pygame.FINGERUP:
            self.jari.pop(e.finger_id, None)
        elif e.type == pygame.FINGERMOTION:
            j = self.jari.get(e.finger_id)
            if j and j[0] == "kamera":
                self.kamera += e.dx * W * 0.006
            elif j and j[0] == "gerak":
                j[2] = (e.x * W, e.y * H)
        elif e.type == pygame.FINGERDOWN:
            p = (e.x * W, e.y * H)
            tekan = [c for r, _, c in self.daftar_tombol() if r.collidepoint(p)]
            if self.status == "main":
                tekan += [c for i, c in enumerate((pygame.K_z, pygame.K_x, pygame.K_c))
                          if pygame.Rect(W - 250, H - 320 + i * 58, 232, 50).collidepoint(p)]
                tekan += [pygame.K_1 + i for i in range(3) if self.kotak_slot(i).collidepoint(p)]
            if tekan:
                if tekan[0] == pygame.K_SPACE:
                    self.jari[e.finger_id] = ["serang", p, p]
                pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=tekan[0]))
            elif self.status == "main":
                gerak = p[0] < W * 0.35 and p[1] > H * 0.3
                self.jari[e.finger_id] = ["gerak" if gerak else "kamera", p, p]
        else:
            return False
        return True

    def analog(self, maju, samping):
        for jenis, awal, kini in self.jari.values():
            dx, dy = kini[0] - awal[0], kini[1] - awal[1]
            d = math.hypot(dx, dy)
            if jenis == "gerak" and d > 15:
                return -dy / d, dx / d
        return maju, samping

    def perbarui(self, dt):
        if any(j[0] == "serang" for j in self.jari.values()):
            self.serang()
        super().perbarui(dt)

    def gambar(self):
        super().gambar()
        if self.status == "toko":
            self.layar.fill((18, 22, 48))
            self.teks(f"{self.npc_aktif}   |   Beli {self.beli}", W / 2, 40, EMAS)
            self.teks(self.pesan, W / 2, H - 105, kecil=True)
        for r, teks, _ in self.daftar_tombol():
            pygame.draw.rect(self.layar, (40, 48, 95), r, border_radius=16)
            pygame.draw.rect(self.layar, EMAS, r, 2, border_radius=16)
            self.teks(teks, r.centerx, r.centery, kecil=True)
        if self.status == "main":
            awal, kini = next(((j[1], j[2]) for j in self.jari.values() if j[0] == "gerak"), ((150, H - 190), (150, H - 190)))
            dx, dy = kini[0] - awal[0], kini[1] - awal[1]
            skala = min(1, 70 / max(1, math.hypot(dx, dy)))
            pygame.draw.circle(self.layar, PUTIH, awal, 90, 3)
            pygame.draw.circle(self.layar, PUTIH, (awal[0] + dx * skala, awal[1] + dy * skala), 36)


if __name__ == "__main__":
    (GameSentuh if ANDROID else GameUtama)().jalan()
