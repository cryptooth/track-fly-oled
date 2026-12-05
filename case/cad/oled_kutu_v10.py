"""
V10 RETRO (MX anahtarlar + 18650 pil modulu arka tablada, kapakla birlikte disari cikar; ESP ekranin arkasinda): referans yan gorunus. Duz egik on yuz, ustten one buyuk yay, kalin ust krem bant,
ahsap yanlar one kadar uzanir (ust-on kosesi yuvarlak), arka kapak ahsap yanlarin arasinda ve geride.
SSD1322 3.12" OLED + ESP32-C3 SuperMini + 1x4 membran tus takimi.

Parcalar:
- Krem govde (sasi): on cerceve + ust bant + gizli ic yan/alt duvarlar + miknatis kolonlari + tus bolmesi.
  Arka agzi tablada desteksiz basilir.
- Ahsap U: sol yan + alt + sag yan TEK parca. Govdeye alttan dikey kayarak geçer, 4 tirnakla (kabarcik/cukur) tutunur.
- On panel: ekran tirnaklarla takilir, 4 adet 8x3 miknatisla govdeye tutunur, ustte yuvarlak hatli tirnak cukuru.
- Arka kapak: 4 adet 8x3 miknatis.
- Ust tus kapagi: 2 adet 12x1.5 miknatis, kenarlari yuvarlatilmis/pahli.
- Etekli tus kapaklari + simgeler.

Eksen: X genislik, Y derinlik (on=0), Z yukari. Yuz yerel: u=X, v=egik yuz boyunca yukari, w=disari.
Calistir: python oled_kutu_v10.py  ->  kutu10_*.stl
"""
import math
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS, JoinType
import trimesh

SEG = 48

# ---------------- PARAMETRELER ----------------
TILT = 20.0                     # on yuz egimi
DEPTH = 68.0                    # (asagida yeniden hesaplanir: tus plakasinin arkasindaki bant = onundeki bant)
COVER_T = 4.0                   # arka kapak (ahsap yanlarin arkasindan tasar)
R_TS, R_BS = 4.0, 4.0            # yan kenar yaricaplari: ust-yan, alt-yan
R_TF, R_BF, R_TB, R_BB = 0.0, 2.0, 4.0, 3.0   # yan profil kose yaricaplari: ust-on (0 = keskin, on yuzde hic yay yok), alt-on, ust-arka, alt-arka
WALL = 2.2                      # krem dis duvar (ust, on)

# ahsap U ve sasi
WOOD_T = 2.5                    # ahsap U kalinligi
WOOD_CLR = 0.2                  # ahsap ile sasi arasi bosluk
WALL_C = 1.6                    # sasinin ahsap altinda kalan ic duvari
F_BAND = 1.2                    # yanda on kenar boyunca gorunen ince krem cizgi
T_F = F_BAND + WOOD_T            # on cerceve ic derinligi (45 derece birlesim)
TOP_BAND = 11.0                 # yanda ustteki kalin krem bant (ahsabin ust kenari H - TOP_BAND)
R_W = 6.0                       # ahsabin ust-on kosesi yaricapi
BEVEL_STEPS = 10                # on cerceve / ahsap birlesim yuzu 45 derece (merdiven yaklasimi)
SNAP_R, SNAP_H = 1.6, 0.45      # ahsap ic yuzundeki kabarcik (yaricap, cikinti)

# Ekran
PCB_W, PCB_H, PCB_T = 100.6, 33.5, 1.6
GLASS_T = 2.8
HOLE_DX, HOLE_DY = 95.0, 28.5
VA_W, VA_H = 78.8, 21.18
VA_RIGHT = 11.35
VA_LEFT = PCB_W - VA_RIGHT - VA_W
VA_TOP = 4.4
VA_BOTTOM = PCB_H - VA_TOP - VA_H
WIN_MARGIN, WIN_CHAMFER = 0.6, 1.2
STANDOFF_D, PIN_D = 4.6, 2.0
SNAP_U = [22.0, 78.0]
SNAP_W, SNAP_T, SNAP_OVER, SNAP_RECESS, SNAP_GAP = 7.0, 1.0, 0.5, 1.4, 1.0
STOP_CLR, STOP_LEN, STOP_T = 0.2, 16.0, 2.0

# On panel
PANEL_T = 2.4
PANEL_RECESS = 0.8
PANEL_CLR = 0.3
PANEL_R = 2.5                   # panel kose yaricapi
PANEL_EDGE = 0.5                # panel on kenar pahi
OPEN_CH = 0.4                   # govde agzi kenar pahi
FRAME_V = 2.0                   # panel etrafinda gorunen ince krem cerceve: sol, sag, ust esit
CHIN_H = 6.5                    # panelin altindaki krem dudak yuksekligi (yuz boyunca; ic taban icin en az ~6.3)
CHIN_OUT = 0.0                  # alt dudagin on yuzden one cikmasi (0 = dudak yok, on yuz duz)
CHIN_R = 1.2                    # alt dudagin ust-on kenar yuvarlatmasi
CREAM_IN = 1.0                  # krem govde/kapak yanlardan ahsabin 1 mm icinde (ahsap 1 mm disarida gorunur)
PCB_MARGIN_V = 3.5
NOTCH_L, NOTCH_D = 20.0, 2.5    # panel ust kenarinda boydan boya tirnak kesigi (uzunluk, derinlik; uclari yuvarlak)

# Miknatislar 8x3
MAG_D, MAG_H, MAG_WALL = 8.2, 3.1, 1.2
PAD_D, PAD_H = 11.0, 1.4
LIP_H, LIP_T, LIP_CLR = 3.0, 1.6, 0.3

# ESP32-C3 yuvasi (V1 ile ayni)
ESP_W, ESP_L, ESP_T = 18.5, 22.5, 1.0
ESP_X_OFFSET = 25.0
USB_W, USB_H, USB_OVERHANG = 9.0, 3.3, 0.8
PLUG_W, PLUG_H = 13.0, 7.5
FIT, TRAY_FLOOR, BOARD_Z = 0.2, 1.2, 7.0
HOOK_W, HOOK_OVER, HOOK_T = 7.0, 0.6, 1.2
END_WALL, FLANGE_W = 3.0, 34.0
DOVE_X, DOVE_N, DOVE_F, DOVE_D, DOVE_CLR = 13.0, 4.0, 6.0, 2.0, 0.2
TRAY_H, RAIL_LEN = 14.0, 12.0
FOOT_D, FOOT_H = 9.0, 0.8

# Membran + ust kapak + tus kapaklari (V4 ile ayni mantik)
# Mekanik anahtarlar (Cherry MX uyumlu, 15.6 x 15.6 govde) ve tus plakasi
PITCH = 19.0                    # tus araligi (merkezden merkeze)
SW_CUT = 14.0                   # MX plaka kesigi
PLATE_T = 1.5                   # MX klipsleri icin plaka kalinligi
SW_BODY = 15.6                  # anahtar govdesi
SW_BELOW = 5.0                  # plaka ustunden alt govdenin dibine
SW_PINS = 3.3                   # alt govdeden asagi pin boyu
SW_TOP = 6.6                    # plaka ustunden ust govdenin tepesi
STEM_ABOVE = 11.6               # plaka ustunden stem ucu (basilmamis) - kumpasla kontrol et
TRAVEL = 4.0                    # tam basma yolu
# Keycap
CAP_W, CAP_TOP_W, CAP_H, CAP_R = 18.0, 17.6, 7.5, 2.0   # alt genislik, ust genislik, yukseklik, kose
CAP_UP = 3.5                    # keycap ust yuzu govde ustunden bu kadar yukarida (az disarida)
CAP_IN = 16.0                   # keycap ic boslugu (anahtar govdesi 15.6 icine girer)
CAP_TOP_T = 1.5                 # keycap ust kalinligi
CAP_CHAMF = 0.6
STEM_D, CROSS_L, CROSS_W, STEM_DEPTH = 5.5, 4.15, 1.35, 3.8   # stem tutucu, MX arti soketi
SOCKET_TOP = 1.2                # soket tavani keycap ustunden bu kadar asagida
ICON_DEPTH = 0.6                # simgeler keycap ustune gomulu (ayri renk icin ayri STL)
ICONS = ["prev", "playpause", "next", "info"]
# Tus plakasi (govdeye ustten oturur, 2 adet 12 x 1.5 miknatis)
WELL_CLR = 0.4                  # keycap ile kuyu duvari arasi
TRAY_WALL = 1.5                 # kuyu onunde plaka seviyesinde en ince duvar
TRAY_BACK = 2.0                 # kuyu arkasindaki duvar
LID_MARGIN = 9.5                # plakanin on ust kenari, ust yuzun on kenarindan bu kadar geride (ekran tirnaklari icin)
TRAY_CLR, TRAY_R, TRAY_CH = 0.2, 3.0, 0.5
LMAG_D, LMAG_H = 12.2, 1.6
TRAY_END = 2.0                  # plakanin miknatisin otesine uzamasi
LEDGE_T = 3.0                   # govdede plaka uclarini tasiyan cikinti kalinligi
# 18650 pil modulu (18650 Battery Shield V3, USB-A sokulu). ESP ile birlikte "arka tabla"da;
# arka tabla arka kapaga kirlangic raylarla takilir, kapak cekilince pil disari gelir.
BAT_L, BAT_W, BAT_PCB_T = 98.0, 29.1, 1.5     # modul PCB olculeri (olculdu: 29.1 genislik, 1.5 kalinlik)
BAT_CLR = 0.35                  # kanal duvari ile PCB kenari arasi pay (her yanda)
BAT_SLOT_H = 2.4                # destek ustu ile dudak alti arasi kanal yuksekligi (1.5 kart + 0.9 pay)
BAT_HOLDER_H = 21.0             # PCB ustunden pil yuvasi/pil tepesi (kumpasla olc!)
BAT_HOLDER_L, BAT_HOLDER_W = 78.0, 21.0
BAT_STANDOFF = 10.0             # PCB alti, tabla tabanindan (bobin icin; vida direkleri bu boyda)
BAT_HOLE_DX, BAT_HOLE_DY = 95.0, 25.0   # modulun 4 kose delik merkezleri arasi (olculdu)
INS_D, INS_HOLE, INS_DEPTH = 4.0, 3.7, 5.6   # isiyla takilan insert: dis cap 4, boy 5 (M3); delik capi, derinligi
BOSS_D = 7.0                    # vida diregi capi
SCREW_HEAD = (5.6, 2.0)         # M3 vida basi (kontrol icin)
BAT_PADS = [34.0, 58.0, 82.0]   # kenar ped ciftlerinin anahtarli (USB) uca uzakligi
BAT_PAD_WIN = 10.0              # ped hizasinda dudak/destek boslugu (kablo lehimi icin)
BAT_SW = (1.0, 13.0)            # on/off anahtarinin USB ucundan konumu (on kenar, ray penceresi)
BAT_LIP, BAT_LIP_T = 0.8, 1.2   # dudak/destek duvardan ne kadar iceri cikar (kartta kenardan 1 mm iceride eleman var), kalinlik
LATCH_X = 3.0                   # sol uctaki tirnak payi
WIRE_CLR = 4.0                  # pil tepesi ile anahtar pinleri arasi kablo payi
REAR_Z = 0.2                    # arka tabla tabaninin sasi tabanindan yuksekligi
# ----------------------------------------------

a = math.radians(TILT)
_ca, _sa = math.cos(math.radians(90 - TILT)), math.sin(math.radians(90 - TILT))

OPEN_X = WOOD_T + WOOD_CLR + FRAME_V                    # govde agzi yan kenari (u): ahsap + bosluk + ince krem
pu0 = OPEN_X + PANEL_CLR
XI0 = WOOD_T + WOOD_CLR + WALL_C
sw_esp = ESP_W / 2 + FIT + 1.6
need_W = 2 * XI0 + 0.6 + LATCH_X + BAT_L + 0.3 + 1.6                  # pil modulu (ESP artik ekranin arkasinda)
W0 = 2 * (pu0 + PAD_D + 0.7) + PCB_W
EXTRA_U = max(0.0, (need_W - W0) / 2)                                   # gerekirse panel yanlardan genisler
pcb_u0 = pu0 + PAD_D + 0.7 + EXTRA_U
W = 2 * pcb_u0 + PCB_W
pu1 = W - pu0
fb = R_BF / math.tan(math.radians((90 + TILT) / 2))
ft = R_TF / math.tan(math.radians((90 - TILT) / 2))
# pil modulu anahtar pinlerinin altina sigsin diye gereken yukseklik -> panel ust/alt bezeli buyur
TZ0 = XI0 + REAR_Z
bat_pcb_b = TZ0 + TRAY_FLOOR + BAT_STANDOFF
bat_top = bat_pcb_b + BAT_PCB_T + BAT_HOLDER_H
TRAY_H = bat_pcb_b + BAT_PCB_T - TZ0   # arka duvar PCB ust yuzu hizasinda biter (arka vida baslari duvara degmesin)
H_req = bat_top + WIRE_CLR + SW_BELOW + SW_PINS + STEM_ABOVE + SOCKET_TOP - CAP_UP
L0 = CHIN_H + 2 * PANEL_CLR + 2 * PCB_MARGIN_V + PCB_H + FRAME_V + ft
EXTRA_V = max(0.0, H_req / math.cos(a) - L0)
v_p0 = CHIN_H
pv0 = v_p0 + PANEL_CLR
pcb_v0 = pv0 + PCB_MARGIN_V + EXTRA_V / 2
pcb_v1 = pcb_v0 + PCB_H
pv1 = pcb_v1 + PCB_MARGIN_V + EXTRA_V / 2
v_p1 = pv1 + PANEL_CLR
L = v_p1 + FRAME_V + ft
H = L * math.cos(a)
TOP_Y = L * math.sin(a)
# derinlik: tus plakasinin arkasindaki krem bant, onundeki bantla ayni olsun
FRONT_GAP = LID_MARGIN + ft                              # ust yuzun on kenarindan tus plakasina
_s45 = STEM_ABOVE + SOCKET_TOP + PLATE_T - CAP_UP        # plaka cebinin 45 derece on egimi
TRAY_BACK = _s45 + TRAY_WALL - TRAY_CLR * math.sqrt(2) + TRAY_CLR   # tus plakasi: kuyunun arkasi da onu kadar genis (bosluklar dahil)
_y_b = TOP_Y + FRONT_GAP + _s45 + TRAY_WALL + 2 * (CAP_W / 2 + WELL_CLR) + TRAY_BACK   # plakanin arka kenari
DEPTH = _y_b + FRONT_GAP                                 # govde bandi: plakanin arkasinda da onu kadar
DB = DEPTH - COVER_T
W_PB = -(PANEL_RECESS + PANEL_T)
W_COL = W_PB - PAD_H
XI = WOOD_T + WOOD_CLR + WALL_C                         # sasi ic yuzu (yanlar, x)
ZI = XI                                                 # sasi ic tabani (z)
z_w = H - TOP_BAND                                      # ahsabin dis ust kenari
z_split = z_w - WOOD_T                                  # ahsap ic yuzunun ust siniri


def prism(cs, x0, x1):
    cs = cs if isinstance(cs, CS) else CS([cs])
    return cs.extrude(x1 - x0).transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], dtype=float))


def col_from_cs(cs, y0, y1):
    return cs.extrude(y1 - y0).transform(np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]], dtype=float))


def box(x0, y0, z0, x1, y1, z1):
    return M.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def face(m):
    return m.rotate((90 - TILT, 0, 0))


def f2w(v, w):
    return v * _ca - w * _sa, v * _sa + w * _ca


def ccw(pts):
    cs = CS([pts])
    return cs if cs.area() > 0 else CS([pts[::-1]])


def rrect(u0, v0, u1, v1, r):
    r = max(min(r, (u1 - u0) / 2 - 0.01, (v1 - v0) / 2 - 0.01), 0.01)
    return CS.square((u1 - u0 - 2 * r, v1 - v0 - 2 * r)).translate((u0 + r, v0 + r)).offset(r, JoinType.Round, circular_segments=SEG)


def slab(cs, z0, z1):
    return cs.extrude(z1 - z0).translate((0, 0, z0))


# ================= DIS FORM =================
# S = yan profil prizmasi (egik duz on yuz, ustten one R_TF yay) ^ onden-arkaya uzanan XZ kesiti (ust-yan R_TS, alt-yan R_BS)
def rounded_poly(pts, radii, n=32):
    out = []
    P = [np.array(p, float) for p in pts]
    for i, v in enumerate(P):
        r = radii[i]
        if r <= 0:
            out.append(tuple(v)); continue
        p, q = P[i - 1], P[(i + 1) % len(P)]
        d1, d2 = (p - v) / np.linalg.norm(p - v), (q - v) / np.linalg.norm(q - v)
        th = math.acos(np.clip(d1 @ d2, -1, 1))
        t = r / math.tan(th / 2)
        bis = (d1 + d2) / np.linalg.norm(d1 + d2)
        c = v + bis * r / math.sin(th / 2)
        t1, t2 = v + d1 * t, v + d2 * t
        a1, a2 = math.atan2(*(t1 - c)[::-1]), math.atan2(*(t2 - c)[::-1])
        da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n + 1):
            ang = a1 + da * k / n
            out.append((c[0] + r * math.cos(ang), c[1] + r * math.sin(ang)))
    return ccw(out)


prof_cs = rounded_poly([(0, 0), (DEPTH, 0), (DEPTH, H), (TOP_Y, H)], [R_BF, R_BB, R_TB, R_TF])


def xz_cs(t, inset=0.0):
    """XZ kesiti t kadar iceri ofset (ust koseler R_TS, alt koseler R_BS); inset: yanlardan ek iceri alma"""
    c = [(R_BS + inset, R_BS, R_BS), (W - R_BS - inset, R_BS, R_BS), (R_TS + inset, H - R_TS, R_TS), (W - R_TS - inset, H - R_TS, R_TS)]
    return CS.hull(sum((CS.circle(r - t, 96).translate((x, z)) for x, z, r in c), CS()))


_rs_cache = {}


def rsolid(t):
    t = round(t, 4)
    if t not in _rs_cache:
        pc = prof_cs.offset(-t, JoinType.Round, circular_segments=SEG) if t > 0 else prof_cs
        _rs_cache[t] = prism(pc, -1, W + 1) ^ col_from_cs(xz_cs(t), -60, DEPTH + 60)
    return _rs_cache[t]


S = rsolid(0.0)
S_c = prism(prof_cs, -1, W + 1) ^ col_from_cs(xz_cs(0.0, CREAM_IN), -60, DEPTH + 60)   # krem dis yuzey (yanlarda 1 mm iceride)


def front_half(wb):
    """w < wb yari uzayi"""
    return face(box(-50, -200, -200, W + 50, 400, wb))


def yfw(z, e):
    """on yuzden e kadar geride (w = -e) olan dogrunun z yuksekligindeki y'si"""
    return z * math.tan(a) + e / math.cos(a)


# ================= AHSAP U (sol yan + alt + sag yan; on kenara kadar, arkada DB'de biter) =================
def wood_poly(dm):
    """derinlik dm'deki ahsap yan kontur (YZ): on cizgi w = -(F_BAND + dm), ust kenar z_w - dm, ust-on kose R_W.
    Dista ahsap daha buyuk, icte krem cerceve/bant daha buyuk -> 45 derece birlesim (baskida sarkma yok)."""
    e = F_BAND + dm
    zt = z_w - dm
    return rounded_poly([(yfw(-40, e), -40), (yfw(zt, e), zt), (DB + 30, zt), (DB + 30, -40)], [0, R_W, 0, 0])


def wood_region(extra_d, shift):
    out = M()
    ds = list(np.linspace(0, WOOD_T, BEVEL_STEPS + 1)) + ([WOOD_T + extra_d] if extra_d > 0 else [])
    for j in range(len(ds) - 1):
        d0, d1 = ds[j], ds[j + 1]
        dm = min((d0 + d1) / 2, WOOD_T)
        reg = wood_poly(dm)
        if shift > 0:
            reg = reg.offset(shift, JoinType.Round, circular_segments=SEG)
        layer = col_from_cs(xz_cs(d0) - xz_cs(d1), -60, DEPTH + 60)
        out += layer ^ prism(reg, -2, W + 2) ^ S
    return out


wood = wood_region(0.0, 0.0) ^ box(-1, -1, -1, W + 1, DB - WOOD_CLR, H + 1)   # arka kapakla arasinda 0.2 mm
wood = max(wood.decompose(), key=lambda p: p.volume())   # sifir hacimli kirintilari at
wood_keepout = wood_region(WOOD_CLR, WOOD_CLR + WOOD_T / BEVEL_STEPS) ^ box(-1, -1, -1, W + 1, DB, H + 1)

# ================= KREM SASI =================
body = (S_c ^ box(-1, -1, -1, W + 1, DB, H + 1)) - wood_keepout
cavity = rsolid(WALL) ^ box(XI, -50, ZI, W - XI, DB + 5, H + 5)
body -= cavity

# ust cerceve arkasi dolgusu ve alt cerceve arkasi dolgusu (arka agiz tablada baskida sarkma olmasin)
y_a, z_f = f2w(v_p1, W_PB)
fill_cs = ccw([(-10, z_f), (y_a, z_f), (y_a + (H + 1 - z_f), H + 1), (-10, H + 1)])
body += prism(fill_cs, XI - 0.01, W - XI + 0.01) ^ S_c
fill_b_cs = CS.square((400, 400)).translate((v_p0 - 400, -200)).rotate(90 - TILT)
body += (prism(fill_b_cs, XI - 0.01, W - XI + 0.01) ^ S_c) - wood_keepout

# ---------- miknatis kolonlari ----------
u_c = [pu0 + PAD_D / 2, pu1 - PAD_D / 2]
v_c = [pv0 + PAD_D / 2, pv1 - PAD_D / 2]
mag_pos = [(u, v) for v in v_c for u in u_c]
r_col = MAG_D / 2 + MAG_WALL
# arka tabla konumu (y): modul PCB arka kenari kapaga yakin, onu ESP tablasindan once biter
END_WALL_R = END_WALL
y_mb = DB - END_WALL_R - BAT_CLR
y_mf = y_mb - BAT_W
rear_front = y_mf - 1.8
Y_COLEND = rear_front - 1.0                             # alt kolonlarin bitisi
COL_TAPER = 14.0
col_cs, back_mag, col_top = [], [], []
for u, v in mag_pos:
    _, zs = f2w(v, W_COL)
    _, ze = f2w(v, W_COL - MAG_H)
    zm = (zs + ze) / 2
    xw = XI - 1.0 if u < W / 2 else W - XI
    cs = CS.hull(CS.circle(r_col, SEG).translate((u, zs)) + CS.circle(r_col, SEG).translate((u, ze))
                 + CS.square((1.0, 2 * r_col)).translate((xw, zm - r_col)))
    col_cs.append(cs)
    top = v > (pv0 + pv1) / 2
    col_top.append(top)
    if top:
        back_mag.append((u, zm))


def col_solid(cs, top, u):
    if top:
        return col_from_cs(cs, 0, DB)
    # alt kolon: arka tablaya kadar gitmez; ucu 45 derece sivrilerek yan duvar/taban kosesine biter
    xc = XI - 1.0 if u < W / 2 else W - XI
    corner = CS.square((1.0, 1.0)).translate((xc, ZI - 1.0))
    return col_from_cs(cs, 0, Y_COLEND - COL_TAPER) + M.hull(col_from_cs(cs, Y_COLEND - COL_TAPER - 0.01, Y_COLEND - COL_TAPER)
                                                              + col_from_cs(corner, Y_COLEND - 0.01, Y_COLEND))


cols = (sum((col_solid(cs, t, mp[0]) for cs, t, mp in zip(col_cs, col_top, mag_pos)), M()) ^ S_c) - wood_keepout
cols -= face(box(-50, -50, W_COL, W + 50, 200, 50))
body += cols


def along_y(d, y0, y1, x, z):
    return M.cylinder(y1 - y0, d / 2, circular_segments=SEG).rotate((-90, 0, 0)).translate((x, y0, z))


front_mag_pockets = sum((face(M.cylinder(MAG_H + 0.01, MAG_D / 2, circular_segments=SEG).translate((u, v, W_COL - MAG_H)))
                         for u, v in mag_pos), M())
back_mag_pockets = sum((along_y(MAG_D, DB - MAG_H, DB + 1, x, z) for x, z in back_mag), M())
mag_check_body = ((front_mag_pockets ^ face(box(-50, -50, -50, W + 50, 200, W_COL))) - body).volume() + \
    ((back_mag_pockets ^ box(-1, -1, -1, W + 1, DB, H + 1)) - body).volume()
body = body - front_mag_pockets - back_mag_pockets

# ---------- on panel agzi (yuvarlak koseli + pahli kenar) ----------
op_cs = rrect(OPEN_X, v_p0, W - OPEN_X, v_p1, PANEL_R + PANEL_CLR)
opening = slab(op_cs, W_PB - 0.01, 5) + M.hull(slab(op_cs, -OPEN_CH, -OPEN_CH + 0.01) + slab(op_cs.offset(OPEN_CH, JoinType.Round, circular_segments=SEG), 0, 5))
body -= face(opening)

# ---------- alt dudak: panelin altinda one cikan krem bant ----------
_cp = rounded_poly([(-6, -1.0), (v_p0 - 0.6, -1.0), (v_p0 - 0.6, CHIN_OUT), (-6, CHIN_OUT)], [0, 0, CHIN_R, 0])   # (v, w)
chin = face(prism(_cp, CREAM_IN + WOOD_T + WOOD_CLR, W - CREAM_IN - WOOD_T - WOOD_CLR)) ^ box(-1, -50, 0, W + 1, DB, H)
if CHIN_OUT > 0:
    body += chin

# ================= MEKANIK TUS BOLMESI =================
kcx = W / 2
ft_top = TOP_Y + ft
key_x = [kcx + (i - 1.5) * PITCH for i in range(4)]
cap_top = H + CAP_UP
plate_top = cap_top - SOCKET_TOP - STEM_ABOVE           # stem ucu keycap soket tavanina oturur
z_lb = plate_top - PLATE_T                              # tus plakasinin alti
cap_bot = cap_top - CAP_H
assert cap_bot - TRAVEL >= plate_top + 0.8, "keycap basilinca plakaya degiyor"
s45 = H - z_lb
y_ft = ft_top + LID_MARGIN                              # plakanin ust on kenari
y_f = y_ft + s45                                        # plakanin alt on kenari (on yuz 45 derece)
wy = CAP_W / 2 + WELL_CLR
wellx = 1.5 * PITCH + CAP_W / 2 + WELL_CLR
key_y = y_f + TRAY_WALL + wy
y_b = key_y + wy + TRAY_BACK                            # plakanin arka kenari
assert DB - y_b >= 2.0, f"arka cerceve {DB - y_b:.1f}"
assert DEPTH - R_TB >= y_b + 1.0
mag_x = wellx + 1.6 + LMAG_D / 2
lx = mag_x + LMAG_D / 2 + TRAY_END
yfr = lambda z: y_f - (z - z_lb)
y_m = (y_f + y_b) / 2
z_fb = z_lb - LEDGE_T
blk_x = lx + 2.0


def zslab(x0, y0, x1, y1, r, z):
    return slab(rrect(x0, y0, x1, y1, r), z, z + 0.01)


# dolu blok (plaka cebinin duvarlari) + uclarda plakayi tasiyan cikintilar; ortasi asagi acik (anahtar govdeleri icin)
body += (box(kcx - blk_x, y_ft - 3, z_lb, kcx + blk_x, DB, H + 1) ^ S_c)
for s_ in (-1, 1):
    x0, x1 = sorted((kcx + s_ * wellx, kcx + s_ * blk_x))
    body += (box(x0, y_f, z_fb, x1, DB, z_lb + 0.01) ^ S_c)
body -= front_mag_pockets + back_mag_pockets            # blok cepleri doldurmasin: tekrar ac
c_ = TRAY_CH
pocket = M.hull(zslab(kcx - lx, yfr(z_lb), kcx + lx, y_b, TRAY_R, z_lb)
                + zslab(kcx - lx, yfr(H - c_), kcx + lx, y_b, TRAY_R, H - c_)
                + zslab(kcx - lx - c_, yfr(H) - c_, kcx + lx + c_, y_b + c_, TRAY_R + c_, H)
                + zslab(kcx - lx - c_, yfr(H) - c_, kcx + lx + c_, y_b + c_, TRAY_R + c_, H + 1))
body -= pocket
body -= box(kcx - wellx, y_f, z_fb - 1, kcx + wellx, y_b, z_lb + 0.01)   # anahtar govdeleri asagi sarkar
tear = CS.circle(LMAG_D / 2, SEG)
lid_mag_body = sum((tear.extrude(LMAG_H + 0.01).translate((kcx + s_ * mag_x, y_m, z_lb - LMAG_H)) for s_ in (-1, 1)), M())
lmag_check_body = ((lid_mag_body ^ box(-1, -1, -1, W + 1, DB, z_lb)) - body).volume()
body -= lid_mag_body

# tus plakasi (kuyu + 1.5 mm MX plakasi; on kenari 45 derece, koseler yuvarlak, ust kenar pahli)
cl = TRAY_CLR
d2 = cl * math.sqrt(2)
lid = M.hull(zslab(kcx - lx + cl, yfr(z_lb) + d2, kcx + lx - cl, y_b - cl, TRAY_R - cl, z_lb)
             + zslab(kcx - lx + cl, yfr(H - c_) + d2, kcx + lx - cl, y_b - cl, TRAY_R - cl, H - c_)
             + zslab(kcx - lx + cl + c_, yfr(H) + d2 + c_, kcx + lx - cl - c_, y_b - cl - c_, TRAY_R - cl - c_, H - 0.01))
lid -= slab(rrect(kcx - wellx, key_y - wy, kcx + wellx, key_y + wy, 2.0), plate_top, H + 1)       # keycap kuyusu
lid -= sum((box(kx - SW_CUT / 2, key_y - SW_CUT / 2, z_lb - 1, kx + SW_CUT / 2, key_y + SW_CUT / 2, plate_top + 0.01)
            for kx in key_x), M())                                                                 # MX kesikleri
lid_mag = sum((M.cylinder(LMAG_H + 0.01, LMAG_D / 2, circular_segments=SEG).translate((kcx + s_ * mag_x, y_m, z_lb - 0.01))
               for s_ in (-1, 1)), M())
lmag_check_lid = ((lid_mag ^ box(-1, -1, z_lb, W + 1, 200, H)) - lid).volume()
lid = lid - lid_mag

# anahtar modeli (onizleme ve kontrol icin; ust govdenin ortasinda stem gecis boslugu var)
switches = M()
for kx in key_x:
    s1 = box(kx - SW_CUT / 2, key_y - SW_CUT / 2, plate_top - SW_BELOW, kx + SW_CUT / 2, key_y + SW_CUT / 2, z_lb)
    s1 += box(kx - SW_BODY / 2, key_y - SW_BODY / 2, plate_top - SW_BELOW, kx + SW_BODY / 2, key_y + SW_BODY / 2, z_lb - 0.3)
    s1 += box(kx - SW_BODY / 2, key_y - SW_BODY / 2, plate_top, kx + SW_BODY / 2, key_y + SW_BODY / 2, plate_top + SW_TOP)
    s1 -= M.cylinder(SW_TOP + 1, 3.2, circular_segments=SEG).translate((kx, key_y, plate_top + 1.0))
    s1 += box(kx - CROSS_L / 2 + 0.1, key_y - 0.55, plate_top + 1.0, kx + CROSS_L / 2 - 0.1, key_y + 0.55, plate_top + STEM_ABOVE)
    s1 += box(kx - 0.6, key_y - CROSS_L / 2 + 0.1, plate_top + 1.0, kx + 0.6, key_y + CROSS_L / 2 - 0.1, plate_top + STEM_ABOVE)
    for px, py in ((-3.81, 2.54), (2.54, 5.08)):
        s1 += M.cylinder(SW_PINS, 0.5, circular_segments=16).translate((kx + px, key_y + py, plate_top - SW_BELOW - SW_PINS))
    switches += s1

# ---------- ahsap tirnaklari: ahsapta kabarcik, sasida cukur ----------
snap_pts = [(y, z_split - 4.0) for y in (DB * 0.5, DB * 0.85)]
bumps, dimples = M(), M()
for y, z in snap_pts:
    for side in (-1, 1):
        if side < 0:
            bc, dc = WOOD_T + SNAP_H - SNAP_R, WOOD_T + WOOD_CLR + 0.6 - (SNAP_R + 0.2)
            bump = M.sphere(SNAP_R, SEG).translate((bc, y, z)) ^ box(WOOD_T - 0.01, -1, -1, W, DB, H)
        else:
            bc, dc = W - (WOOD_T + SNAP_H - SNAP_R), W - (WOOD_T + WOOD_CLR + 0.6 - (SNAP_R + 0.2))
            bump = M.sphere(SNAP_R, SEG).translate((bc, y, z)) ^ box(0, -1, -1, W - WOOD_T + 0.01, DB, H)
        bumps += bump
        dimples += M.sphere(SNAP_R + 0.2, SEG).translate((dc, y, z))
wood_plain = wood
wood += bumps
body -= dimples
for x in (R_BS + 10, W - R_BS - 10):
    for y in (12, DB - 10):
        wood -= M.cylinder(FOOT_H, FOOT_D / 2, circular_segments=SEG).translate((x, y, -0.01))

# ================= ON PANEL (yerel: on yuz w=0) =================
FRONT_T = PANEL_T
pcs = rrect(pu0, pv0, pu1, pv1, PANEL_R)
panel_l = M.hull(slab(pcs, -PANEL_T, -PANEL_EDGE) + slab(pcs.offset(-PANEL_EDGE, JoinType.Round, circular_segments=SEG), -0.01, 0))
win_u0 = pcb_u0 + VA_LEFT - WIN_MARGIN
win_v0 = pcb_v0 + VA_BOTTOM - WIN_MARGIN
win_w, win_h = VA_W + 2 * WIN_MARGIN, VA_H + 2 * WIN_MARGIN
panel_l -= box(win_u0, win_v0, -FRONT_T - 1, win_u0 + win_w, win_v0 + win_h, 1)
panel_l -= (CS.square((win_w, win_h), center=True)
            .extrude(WIN_CHAMFER + 0.01, scale_top=((win_w + 2 * WIN_CHAMFER) / win_w, (win_h + 2 * WIN_CHAMFER) / win_h))
            .translate((win_u0 + win_w / 2, win_v0 + win_h / 2, -WIN_CHAMFER)))
# yuvarlak hatli tirnak cukuru (panelin ust kenarinin ortasi), 45 derece egimli -> yuzu tablada baskida sarkmaz
stad = lambda length, r: CS.square((length - 2 * r, 0.01), center=True).offset(r, JoinType.Round, circular_segments=SEG)
# tirnak kesigi: panelin tum kalinligi boyunca (tirnak panelin arkasina gecip arka yuzune takilir ve oneye ceker)
notch_cut = slab(stad(NOTCH_L, NOTCH_D).translate((W / 2, pv1)), -20, 5)

hcx, hcy = pcb_u0 + PCB_W / 2, pcb_v0 + PCB_H / 2
w_pcb_front = -FRONT_T - GLASS_T
w_pcb_back = w_pcb_front - PCB_T
standoffs = M()
for sx in (-1, 1):
    for sy in (-1, 1):
        u, v = hcx + sx * HOLE_DX / 2, hcy + sy * HOLE_DY / 2
        standoffs += M.cylinder(GLASS_T + 0.5, STANDOFF_D / 2, circular_segments=SEG).translate((u, v, w_pcb_front))
        pin = M.cylinder(PCB_T + 0.6, PIN_D / 2, circular_segments=SEG) + \
            M.cylinder(0.6, PIN_D / 2, PIN_D / 2 - 0.4, circular_segments=SEG).translate((0, 0, PCB_T + 0.6))
        standoffs += pin.rotate((180, 0, 0)).translate((u, v, w_pcb_front + 0.01))
w_root = -FRONT_T + SNAP_RECESS
w_catch = w_pcb_back - 0.1
w_tip = w_catch - 1.6
snaps, snap_pockets = M(), M()
for edge in (-1, 1):
    v_edge = pcb_v0 if edge < 0 else pcb_v1
    for su in SNAP_U:
        u = pcb_u0 + su
        prof_s = [(0.15, w_root), (0.15, w_catch), (-SNAP_OVER, w_catch), (-SNAP_OVER, w_catch - 0.3),
                  (0.15, w_tip), (0.15 + SNAP_T, w_tip), (0.15 + SNAP_T, w_root)]
        prof_p = [(0.15 - 0.01, -FRONT_T - 0.01), (0.15 - 0.01, w_root), (0.15 + SNAP_T + SNAP_GAP, w_root),
                  (0.15 + SNAP_T + SNAP_GAP, -FRONT_T - 0.01)]
        for pts, acc in ((prof_s, "s"), (prof_p, "p")):
            m = prism(ccw([(v_edge + edge * a_, b) for a_, b in pts]),
                      u - SNAP_W / 2 - (0.5 if acc == "p" else 0), u + SNAP_W / 2 + (0.5 if acc == "p" else 0))
            if acc == "s":
                snaps += m
            else:
                snap_pockets += m
stops = M()
for side in (-1, 1):
    u_edge = pcb_u0 if side < 0 else pcb_u0 + PCB_W
    ua = u_edge + side * STOP_CLR
    ub = ua + side * STOP_T
    stops += box(min(ua, ub), hcy - STOP_LEN / 2, w_pcb_back, max(ua, ub), hcy + STOP_LEN / 2, -FRONT_T + 0.3)
pads, pad_pockets = M(), M()
for u, v in mag_pos:
    pads += M.cylinder(PAD_H + 0.01, PAD_D / 2, circular_segments=SEG).translate((u, v, -PANEL_T - PAD_H))
    pad_pockets += M.cylinder(MAG_H + 0.01, MAG_D / 2, circular_segments=SEG).translate((u, v, -PANEL_T - PAD_H - 0.01))
pads ^= slab(pcs, -10, 10)
panel_l = panel_l - snap_pockets + standoffs + snaps + stops + pads
panel_l -= notch_cut
mag_check_panel = ((pad_pockets ^ box(-1, -1, -PANEL_T - PAD_H, W + 1, 200, 0)) - panel_l).volume()
panel_l -= pad_pockets
L2W = lambda m: face(m.translate((0, 0, -PANEL_RECESS)))
panel = L2W(panel_l)
disp = L2W(box(pcb_u0 + 5, pcb_v0 + 1.85, -FRONT_T - GLASS_T, pcb_u0 + 94.6, pcb_v1 - 1.85, -FRONT_T)
           + box(pcb_u0, pcb_v0, -FRONT_T - GLASS_T - PCB_T, pcb_u0 + PCB_W, pcb_v1, -FRONT_T - GLASS_T))

# ================= ARKA KAPAK (dolu, kenarlari yuvarlak) =================
cover_xz = xz_cs(0, CREAM_IN)       # krem govdeyle ayni genislik (ahsap 1 mm disarida)
cover_base = col_from_cs(cover_xz, DB, DEPTH + 1) ^ prism(prof_cs, -1, W + 1)
cover = cover_base
li0x, li1x = XI + LIP_CLR, W - XI - LIP_CLR
li0z, li1z = ZI + LIP_CLR, H - WALL - LIP_CLR
lip = box(li0x, DB - LIP_H, li0z, li1x, DB + 0.01, li1z) - box(li0x + LIP_T, DB - LIP_H - 1, li0z + LIP_T, li1x - LIP_T, DB + 1, li1z - LIP_T)
lip -= sum((col_from_cs(cs.offset(LIP_CLR + 0.2, JoinType.Round, circular_segments=SEG), DB - LIP_H - 2, DB + 1) for cs in col_cs), M())
lip -= box(kcx - blk_x - 1, DB - LIP_H - 2, z_fb - 1.0, kcx + blk_x + 1, DB + 1, H + 1)
cover += lip ^ rsolid(WALL + LIP_CLR).translate((0, 0, 0))
cover_mag_pockets = sum((along_y(MAG_D, DB - 0.01, DB + MAG_H, x, z) for x, z in back_mag), M())
mag_check_cover = ((cover_mag_pockets ^ box(-1, DB, -1, W + 1, DEPTH, H + 1)) - cover).volume()
cover -= cover_mag_pockets

# ESP32 yuvasi
ex = W - XI - 0.3 - sw_esp                              # ESP en sagda
BL, BW = ESP_L, ESP_W
pw = BW / 2 + FIT
sw = pw + 1.6
yb = -HOOK_T - 0.15
ye0, ye1 = BL + 0.15, BL + 0.15 + END_WALL
usb_zl = BOARD_Z + ESP_T + USB_H / 2
conn_z0 = usb_zl - USB_H / 2
bb0 = conn_z0 + USB_H
bb1 = bb0 + ESP_T
cz = bb1 + 0.1


def stadium(w, h, length):
    return (CS.square((w - h, 0.01), center=True).offset(h / 2, JoinType.Round, circular_segments=SEG)
            .extrude(length).rotate((-90, 0, 0)))


def dovetail(n, f, d, z0, z1, clr=0.0):
    cs = ccw([(-n / 2, 0), (n / 2, 0), (f / 2, -d), (-f / 2, -d)])
    if clr:
        cs = cs.offset(clr, JoinType.Miter) + CS.square((n + 2 * clr, 2)).translate((-(n + 2 * clr) / 2, -0.01))
    return cs.extrude(z1 - z0).translate((0, 0, z0))


tray = box(-sw, yb, 0, sw, ye0, TRAY_FLOOR)
tray -= box(-pw + 1.5, 2.0, -1, pw - 1.5, BL - 3.0, TRAY_FLOOR + 1)
for s_ in (-1, 1):
    tray += box(min(s_ * pw, s_ * sw), 0.0, 0, max(s_ * pw, s_ * sw), ye0, bb1 - 0.2)
tray += box(-pw, 0.2, 0, pw, 0.9, bb0)
tray += box(-USB_W / 2 + 0.5, BL - 6.0, 0, USB_W / 2 - 0.5, ye0, conn_z0)
wall_ = box(-sw, ye0, 0, sw, ye1, TRAY_H)
wall_ -= box(-USB_W / 2 - 0.2, ye0 - 1, conn_z0 - 0.1, USB_W / 2 + 0.2, ye1 + 1, conn_z0 + USB_H + 0.25)
wall_ -= stadium(PLUG_W - 0.5, PLUG_H - 0.5, END_WALL).translate((0, ye0 + 1.0, usb_zl))
tray += wall_
tray += prism(ccw([(yb, 0), (-0.15, 0), (-0.15, cz), (HOOK_OVER - 0.15, cz), (HOOK_OVER - 0.15, cz + 0.3),
                   (-0.15, cz + 1.5), (yb, cz + 1.5)]), -HOOK_W / 2, HOOK_W / 2)
tray -= box(-HOOK_W / 2 - 0.6, yb - 1, TRAY_FLOOR, -HOOK_W / 2, 0.0, 20)
tray -= box(HOOK_W / 2, yb - 1, TRAY_FLOOR, HOOK_W / 2 + 0.6, 0.0, 20)
to_use = lambda m: m.translate((ex, DB - ye1, TZ0))
tray_use = to_use(tray)
usb_z = TZ0 + usb_zl
# --- pil modulu bolumu (ESP tablasiyla tek parca: "arka tabla") ---
# arka panel: panel tipi USB-C soket (altta) + KCD5 yuvarlak acma/kapama anahtari (ustte),
# arkadan bakinca solda (x buyuk taraf). Olculer arka_panel.py'de (test plakasi da oradan uretilir).
import arka_panel as AP
assert abs(AP.T_C - (DEPTH - DB)) < 1e-6, "arka panel kapak kalinligi farkli"
_cb = cover_base.bounding_box()                                   # kapagin dis kenarlari
usb_z = ZI + 0.4 + AP.USB_POCKET / 2                              # soket altta, olabildigince asagi: ic cep sasi tabanina 0.4 mm
pn_x = min(W - XI - 0.4 - AP.SW_CLIP / 2, _cb[3] - (usb_z - _cb[2]))  # yan kenara da alt kenar kadar (anahtar tirnaklari duvara en az 0.4 mm)
sw_z = usb_z + AP.USB_FLANGE / 2 + AP.SW_FLANGE / 2 + 3.0         # anahtar ustte, flanslar arasi 3 mm
# arka tabla ortalanir; panel elemanlarina yer kalmazsa diger tarafa kayar
rx0 = min((W - (LATCH_X + BAT_L + 0.3 + 1.6)) / 2,
          pn_x - max(AP.SW_CLIP / 2, AP.USB_BODY_D / 2 + 1.0) - 0.5 - (LATCH_X + BAT_L + 0.3 + 1.6))
bat_x0 = rx0 + LATCH_X                                  # modul PCB sol ucu (eksi ucu)
bat_x1 = bat_x0 + BAT_L                                 # modul PCB sag ucu (USB/anahtar ucu)
assert rx0 >= XI + 0.3 - 1e-6, "pil modulu sigmiyor"
fz = TZ0 + TRAY_FLOOR
pcb_b, pcb_t = bat_pcb_b, bat_pcb_b + BAT_PCB_T
lz0, lz1 = pcb_b + BAT_SLOT_H, pcb_b + BAT_SLOT_H + BAT_LIP_T        # dudak alti/ustu
yf_w, yb_w = y_mf - BAT_CLR, y_mb + BAT_CLR             # kanal on/arka duvar yuzleri
rx1 = bat_x1 + 1.9                                       # sag dayanagin disi
wins = [(bat_x1 - p - BAT_PAD_WIN / 2, bat_x1 - p + BAT_PAD_WIN / 2) for p in BAT_PADS]
sw_win = (bat_x1 - BAT_SW[1], bat_x1 - BAT_SW[0] + 2.0)


def segs(x0, x1, holes):
    out, cur = [], x0
    for h0, h1 in sorted(holes):
        if h1 <= cur or h0 >= x1:
            continue
        if h0 > cur:
            out.append((cur, h0))
        cur = max(cur, h1)
    if cur < x1:
        out.append((cur, x1))
    return out


rear = box(rx0, rear_front, TZ0, rx1, DB - END_WALL_R + 0.01, fz)                           # taban
rear += box(rx0, DB - END_WALL_R, TZ0, rx1, DB, TZ0 + TRAY_H)                              # kapaga dayanan arka duvar
rear += box(rx0, rear_front, fz - 0.01, rx1, rear_front + 1.6, fz + 4.0)                   # on kenar (taban sertligi)
for _x in (rx0, rx1 - 1.6):                                                                 # yan kenarlar
    rear += box(_x, rear_front, fz - 0.01, _x + 1.6, DB - END_WALL_R + 0.01, fz + 4.0)
# 4 koseden vidali montaj: direklere isiyla insert basilir, modul ustten M3 vidalarla baglanir
_hc = ((bat_x0 + bat_x1) / 2, (y_mf + y_mb) / 2)
bat_holes = [(_hc[0] + sx * BAT_HOLE_DX / 2, _hc[1] + sy * BAT_HOLE_DY / 2) for sx in (-1, 1) for sy in (-1, 1)]
for hx, hy in bat_holes:
    rear += M.cylinder(pcb_b - fz + 0.01, BOSS_D / 2, circular_segments=SEG).translate((hx, hy, fz - 0.01))
    # diregin dibinde 45 derece pah (tabana saglam baglansin)
    rear += M.cylinder(1.5, BOSS_D / 2 + 1.5, BOSS_D / 2, circular_segments=SEG).translate((hx, hy, fz - 0.01)) ^ \
        box(rx0, rear_front, fz - 0.01, rx1, DB - END_WALL_R + 0.01, fz + 2)
for hx, hy in bat_holes:
    rear -= M.cylinder(INS_DEPTH + 1, INS_HOLE / 2, circular_segments=SEG).translate((hx, hy, pcb_b - INS_DEPTH))
    rear -= M.cylinder(0.5, INS_HOLE / 2 + 0.4, INS_HOLE / 2, circular_segments=SEG).rotate((180, 0, 0)).translate((hx, hy, pcb_b + 0.01))  # agiz pahi
# kirlangic kanallari (kapaktaki raylara ustten gecer)
rail_xs = [bat_x0 + 18.0, bat_x0 + BAT_L - 18.0]
for xr in rail_xs:
    rear -= dovetail(DOVE_N, DOVE_F, DOVE_D, TZ0 - 1, TZ0 + RAIL_LEN, clr=DOVE_CLR).translate((xr, DB, 0))
cover -= box(rx0 - 1, DB - LIP_H - 1, -1, rx1 + 1, DB, TZ0 + TRAY_H + 1)
# kesikle kolon bosluklari arasinda kalan kil gibi dudak artiklarini temizle (< 2 mm3)
_lip_zone = box(-1, DB - LIP_H - 1, -1, W + 1, DB - 0.001, H + 1)
lip_slivers = [p for p in (cover ^ _lip_zone).decompose() if p.volume() < 2.0]
for p in lip_slivers:
    b = p.bounding_box()
    cover -= box(b[0] - 0.05, DB - LIP_H - 1, b[2] - 0.05, b[3] + 0.05, DB, b[5] + 0.05)
print("Kapak dudagindan temizlenen ince artik:", len(lip_slivers), "adet")
for xr in rail_xs:
    cover += dovetail(DOVE_N, DOVE_F, DOVE_D, TZ0 + 0.6, TZ0 + RAIL_LEN - 0.2).translate((xr, DB, 0))

# pil modulu modeli (onizleme/kontrol)
bat_mod = box(bat_x0, y_mf, pcb_b, bat_x1, y_mb, pcb_t)
bat_mod += box(_hc[0] - BAT_HOLDER_L / 2, _hc[1] - BAT_HOLDER_W / 2, pcb_t, _hc[0] + BAT_HOLDER_L / 2, _hc[1] + BAT_HOLDER_W / 2, pcb_t + BAT_HOLDER_H - 1.5)
bat_mod += M.cylinder(65.0, 9.25, circular_segments=SEG).rotate((0, 90, 0)).translate((_hc[0] - 32.5, _hc[1], pcb_t + 1.5 + 9.25))
bat_mod += box(bat_x1 - 13.0, y_mf - 1.8, pcb_t, bat_x1 - 7.0, y_mf + 3.0, pcb_t + 2.5)       # on/off anahtari (tahmini konum)
bat_mod -= sum((M.cylinder(5, 1.6, circular_segments=SEG).translate((hx, hy, pcb_b - 1)) for hx, hy in bat_holes), M())
screws = sum((M.cylinder(SCREW_HEAD[1], SCREW_HEAD[0] / 2, circular_segments=SEG).translate((hx, hy, pcb_t))
              + M.cylinder(SCREW_HEAD[1] + BAT_PCB_T + 4.5, 1.5, circular_segments=SEG).translate((hx, hy, pcb_t + SCREW_HEAD[1] - (SCREW_HEAD[1] + BAT_PCB_T + 4.5)))
              for hx, hy in bat_holes), M())
bat_mod += screws
cover_cuts = M()                    # USB-C deligi yok (ESP ekranin arkasinda); ileride Type-C sarj girisi buraya eklenebilir
for i in range(7):
    x0 = W / 2 - ESP_X_OFFSET - 3 * 9 + i * 9 - 1.25
    cover_cuts += box(x0, DB - 5, H - 19, x0 + 2.5, DEPTH + 1, H - 11)
# arka kapagi cekmek icin alt orta tirnak cukuru (dis yuzde, 45 derece egimli -> dis yuzu tablada baskida sarkmaz)
csc_x, csc_z = W / 2 - 30, 9.0
cover_cuts += M.hull(slab(stad(24, 2.5), 0, 0.01).rotate((90, 0, 0)).translate((csc_x, DEPTH + 1.0, csc_z))
                + slab(stad(24, 2.5), 0, 0.01).rotate((90, 0, 0)).translate((csc_x, DEPTH, csc_z))
                + slab(stad(20, 0.05), 0, 0.01).rotate((90, 0, 0)).translate((csc_x, DEPTH - 2.0, csc_z)))

# ---------- arka panel: anahtar + USB-C soket delikleri (icten 2 mm'ye incelen cepler) ----------
L2C = lambda m, zc: m.rotate((-90, 0, 0)).translate((pn_x, DEPTH, zc))   # yerel (z disari) -> kapak
cover_cuts += L2C(AP.sw_cut(), sw_z) + L2C(AP.usb_cut(), usb_z)
sw_rocker = L2C(AP.sw_model(), sw_z)
usb_sock = L2C(AP.usb_model(), usb_z)
panel_parts = sw_rocker + usb_sock
cover -= cover_cuts

# ================= TUS KAPAKLARI + SIMGELER =================


def icon_cs(name):
    if name in ("prev", "next"):
        h = 2.5
        ic = ccw([(-2.3, 0), (0.4, h), (0.4, -h)]) + ccw([(0.2, 0), (2.9, h), (2.9, -h)]) + CS.square((0.9, 2 * h)).translate((-3.3, -h))
        return ic if name == "prev" else ic.mirror((1, 0))
    if name == "playpause":
        h = 2.6
        return ccw([(-3.5, h), (-3.5, -h), (0.4, 0)]) + CS.square((0.9, 2 * h)).translate((1.1, -h)) + CS.square((0.9, 2 * h)).translate((2.7, -h))
    if name == "info":
        return (CS.circle(0.75, SEG).translate((0, 2.3)) + CS.square((1.1, 3.6)).translate((-0.55, -2.6))
                + CS.square((2.6, 0.8)).translate((-1.3, -2.6)) + CS.square((1.6, 0.7)).translate((-1.15, 0.3)))
    return CS()


caps, icons = M(), M()
ci = CAP_IN / 2
for i, kx in enumerate(key_x):
    ob = rrect(-CAP_W / 2, -CAP_W / 2, CAP_W / 2, CAP_W / 2, CAP_R)
    ot = rrect(-CAP_TOP_W / 2, -CAP_TOP_W / 2, CAP_TOP_W / 2, CAP_TOP_W / 2, CAP_R)
    oc = ot.offset(-CAP_CHAMF, JoinType.Round, circular_segments=SEG)
    c = M.hull(slab(ob, 0, 0.01) + slab(ot, CAP_H - CAP_CHAMF - 0.01, CAP_H - CAP_CHAMF) + slab(oc, CAP_H - 0.01, CAP_H))
    c -= slab(rrect(-ci, -ci, ci, ci, 0.5), -1, CAP_H - CAP_TOP_T)                       # ic bosluk (anahtar govdesi girer)
    st0 = CAP_H - SOCKET_TOP - STEM_DEPTH
    c += M.cylinder(CAP_H - CAP_TOP_T - st0 + 0.01, STEM_D / 2, circular_segments=SEG).translate((0, 0, st0))
    c -= box(-CROSS_L / 2, -CROSS_W / 2, st0 - 0.01, CROSS_L / 2, CROSS_W / 2, CAP_H - SOCKET_TOP)   # MX arti soketi
    c -= box(-CROSS_W / 2, -CROSS_L / 2, st0 - 0.01, CROSS_W / 2, CROSS_L / 2, CAP_H - SOCKET_TOP)
    ic = icon_cs(ICONS[i])
    ic_m = ic.extrude(ICON_DEPTH + 0.01).translate((0, 0, CAP_H - ICON_DEPTH)) if not ic.is_empty() else M()
    caps += (c - ic_m).translate((kx, key_y, cap_bot))
    icons += (ic_m ^ c).translate((kx, key_y, cap_bot))


# ================= DISA AKTAR + KONTROLLER =================
def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts), process=True)


def drop(m):
    bb = m.bounding_box()
    return m.translate((-bb[0], -bb[1], -bb[2]))


def overhang_area(m, limit_deg=50):
    t = to_trimesh(m)
    bad = (t.face_normals[:, 2] < -math.sin(math.radians(limit_deg))) & (t.triangles_center[:, 2] > 0.3)
    return round(float(t.area_faces[bad].sum()), 1)


body = max(body.decompose(), key=lambda p: p.volume())     # sifir hacimli kirintilari at
# SON govdede miknatis cepleri tamamen bos mu? (sonradan eklenen bir parca doldurmasin)
_fp = front_mag_pockets ^ face(box(-50, -50, -50, W + 50, 200, W_COL))
_bp = back_mag_pockets ^ box(-1, -1, -1, W + 1, DB, H + 1)
_lp = lid_mag_body ^ box(-1, -1, -1, W + 1, DB, z_lb)
pocket_fill = {"on": round((_fp ^ body).volume(), 3), "arka": round((_bp ^ body).volume(), 3), "tus plakasi": round((_lp ^ body).volume(), 3)}
pocket_shape = {"on": round(_fp.volume(), 1), "arka": round(_bp.volume(), 1), "tus plakasi": round(_lp.volume(), 1)}

BED_CH = 1.2                    # tablaya oturan yuvarlak kenarlarin ilk 1.2 mm'si 45 derece pah (baskida sarkmasin)


def bed_foot(outer_p, h=BED_CH):
    """tabla seviyesinde yuvarlak kenarin altini dolduran 45 derece pah (sadece h yuksekligine kadar)"""
    sec = outer_p.slice(h)
    return M.hull(slab(sec, h - 0.01, h) + slab(sec.offset(-h, JoinType.Round, circular_segments=SEG), 0, 0.01))


parts = {"govde": body, "ahsap_alt": wood, "on_panel": panel, "arka_kapak": cover, "arka_tabla": rear,
         "tus_plakasi": lid, "tus_kapaklari": caps}
for name, part in parts.items():
    print(f"{name:14s} {part.status()}  hacim {part.volume() / 1000:5.1f} cm3  parca {len(part.decompose())}  genus {part.genus()}")

body_print = drop(body.rotate((-90, 0, 0)))
_t = [-c for c in wood.bounding_box()[:3]]
_feet = sum((M.cylinder(FOOT_H, FOOT_D / 2, circular_segments=SEG).translate((x, y, -0.01))
             for x in (R_BS + 10, W - R_BS - 10) for y in (12, DB - 10)), M())
_wslice = (wood_plain ^ box(-1, -1, BED_CH - 0.02, W + 1, DB, BED_CH + 0.02)).translate(_t)
_foot = bed_foot(_wslice ^ box(-500, -500, BED_CH - 0.5, 500, 500, 500), BED_CH).translate([-c for c in _t])
_foot = _foot ^ prism(wood_poly(WOOD_T).offset(-0.5, JoinType.Round, circular_segments=SEG), -2, W + 2)  # on cerceveye degmesin
wood_print = max(((wood + _foot).translate(_t) - _feet.translate(_t)).decompose(), key=lambda p: p.volume())
wood = wood_print.translate([-c for c in _t])
panel_print = drop(panel.rotate((-(90 - TILT), 0, 0)).rotate((180, 0, 0)))
_cr = cover.rotate((-90, 0, 0))
_t = [-c for c in _cr.bounding_box()[:3]]
cover_print = (_cr.translate(_t) + bed_foot(cover_base.rotate((-90, 0, 0)).translate(_t))) \
    - (cover_cuts + cover_mag_pockets).rotate((-90, 0, 0)).translate(_t)   # pah eklendikten sonra cepler tekrar acilir
cover = cover_print.translate([-c for c in _t]).rotate((90, 0, 0))
lid_print = drop(lid)                                        # tus plakasi: plaka tabanda, kuyu yukari acik
_cr2 = caps.rotate((180, 0, 0))                              # keycap ust yuzu tablada (stem tutucu tavandan yukselir)
cb = _cr2.bounding_box()
caps_print = _cr2.translate((-cb[0], -cb[1], -cb[2]))
icons_print = icons.rotate((180, 0, 0)).translate((-cb[0], -cb[1], -cb[2]))
out = {"kutu10_govde.stl": body_print, "kutu10_ahsap_alt.stl": wood_print, "kutu10_on_panel.stl": panel_print,
       "kutu10_arka_kapak.stl": cover_print, "kutu10_arka_tabla.stl": drop(rear), "kutu10_tus_plakasi.stl": lid_print,
       "kutu10_tus_kapaklari.stl": caps_print, "kutu10_tus_simgeleri.stl": icons_print,
       "kutu10_montaj.stl": body + wood + panel + cover + lid + caps + icons}
for fn, m in out.items():
    to_trimesh(m).export(fn)

esp = to_use(box(-BW / 2, 0, bb0, BW / 2, BL, bb1)
             + box(-USB_W / 2, BL - 7.0 + USB_OVERHANG, conn_z0, USB_W / 2, BL + USB_OVERHANG, conn_z0 + USB_H)
             + sum((box(sx * 7.62 - 1.27, 2.36 + i * 2.54 - 1.27, bb1, sx * 7.62 + 1.27, 2.36 + i * 2.54 + 1.27, bb1 + 2.5)
                    + box(sx * 7.62 - 0.32, 2.36 + i * 2.54 - 0.32, bb1, sx * 7.62 + 0.32, 2.36 + i * 2.54 + 0.32, bb1 + 8.5)
                    for sx in (-1, 1) for i in range(8)), M()))
kp = switches
for fn, m in {"_on10_govde.stl": body, "_on10_ahsap.stl": wood, "_on10_panel.stl": panel, "_on10_kapak.stl": cover,
              "_on10_ekran.stl": disp, "_on10_yuva.stl": rear, "_on10_pil.stl": bat_mod, "_on10_buton.stl": sw_rocker, "_on10_kovan.stl": usb_sock, "_on10_tus.stl": kp,
              "_on10_kapaklar.stl": caps, "_on10_simge.stl": icons, "_on10_ustkapak.stl": lid}.items():
    to_trimesh(m).export(fn)

# ---------- ekran 2x8 soketine takili adaptor karti (montaj cizimi icin; kutu parcalarini degistirmez) ----------
# Varsayim: ekranin 2x8 disi soketi PCB arkasinda, onden bakinca sag kenarda dikey (8 pin v boyunca), v ortasinda.
import adaptor_kart as AK
SOCK_U = pcb_u0 + PCB_W - 5.0                     # soket merkezi (ekran yerel u)
SOCK_V = hcy
w_card_f = w_pcb_back - 8.5 - AK.HDR_PL            # kartin parca yuzu (soket 8.5 + header plastigi 2.5)
_uref, _vref = SOCK_U - AK.J1_C[1], SOCK_V + AK.J1_C[0]
K2W = lambda m: L2W(m.rotate((0, 0, -90)).translate((_uref, _vref, w_card_f)))
card_parts = {k: K2W(m) for k, m in AK.parts().items()}
disp_sock = L2W(AK.display_socket().rotate((0, 0, 90)).translate((SOCK_U, SOCK_V, w_pcb_back)))   # 8 pin v boyunca
card_all = sum(card_parts.values(), M())
for k, m in card_parts.items():
    to_trimesh(m).export(f"_on10_kart_{k}.stl")
to_trimesh(disp_sock).export("_on10_kart_soket.stl")
_kobst = {"govde": body, "ahsap": wood, "on panel": panel, "arka kapak": cover, "tabla": rear, "pil": bat_mod,
          "anahtarlar": switches, "tus plakasi": lid, "guc anahtari": sw_rocker, "usb soket": usb_sock}
print("Adaptor karti kesisim:", {k: round((card_all ^ m).volume(), 2) for k, m in _kobst.items()},
      " ekran(pin haric):", round(((card_all - card_parts["j1"]) ^ disp).volume(), 2), " soket(pin haric):", round(((card_all - card_parts["j1"]) ^ disp_sock).volume(), 2))
_rg = cover + rear + bat_mod + panel_parts
print("Arka grup cekilirken karta carpma:", {d_: round((_rg.translate((0, d_, 0)) ^ (card_all + disp_sock)).volume(), 2) for d_ in (1, 5, 10, 20, 40)})
_kb = card_all.bounding_box()
print(f"Adaptor karti dunya bbox: x {_kb[0]:.1f}..{_kb[3]:.1f}  y {_kb[1]:.1f}..{_kb[4]:.1f}  z {_kb[2]:.1f}..{_kb[5]:.1f} | ekran PCB x {pcb_u0:.1f}..{pcb_u0 + PCB_W:.1f}")
v = lambda m: round(m.volume(), 2)
print(f"Dis olcu: {W:.1f} x {DEPTH:.1f} x {H:.1f} mm, keycap ile {cap_top:.1f}")
print("Sarkma >50 (mm2): govde", overhang_area(body_print), " ahsap", overhang_area(wood_print), " panel", overhang_area(panel_print),
      " arka kapak", overhang_area(cover_print), " tus plakasi", overhang_area(lid_print), " keycap", overhang_area(caps_print), " arka tabla", overhang_area(drop(rear)))
pairs = {"govde/ahsap": (body, wood), "govde/panel": (body, panel), "govde/arka": (body, cover), "ahsap/arka": (wood, cover),
         "ahsap/panel": (wood, panel), "panel/arka": (panel, cover), "ekran/govde": (disp, body), "ekran/ahsap": (disp, wood),
         "ekran/panel(pim haric)": (disp, panel - L2W(standoffs)), 
         "tabla/govde": (rear, body), "tabla/kapak": (rear, cover), "pil/tabla": (bat_mod, rear),
         "pil/govde": (bat_mod, body), "pil/anahtar": (bat_mod, switches), "pil/ekran": (bat_mod, disp),
         "plaka/govde": (lid, body), "plaka/keycap": (lid, caps), "keycap/govde": (caps, body), "keycap/anahtar": (caps, switches),
         "anahtar/govde": (switches, body), "anahtar/plaka": (switches, lid), "anahtar/ekran": (switches, disp), "anahtar/panel": (switches, panel),
         "anahtar/tabla": (switches, rear), "tabla/ahsap": (rear, wood), "plaka/arka": (lid, cover)}
print("Kesisimler:", {k: v(x ^ y) for k, (x, y) in pairs.items()})
print("Miknatis cebi tasma: govde", round(mag_check_body, 3), " panel", round(mag_check_panel, 3), " kapak", round(mag_check_cover, 3),
      " tus plakasi govde", round(lmag_check_body, 3), " tus plakasi", round(lmag_check_lid, 3))
# ahsap U alttan dikey takilabilir mi? (kabarciklar haric, asagi kaydirinca sasiye degmemeli)
slide = {s: v(wood_plain.translate((0, 0, -s)) ^ body) for s in (0.3, 1, 3, 8, 20, 40, 70)}
print("Ahsap U asagi kaydirma kesisimi:", slide)
print("Kabarcik/cukur kesisimi (0 olmali):", v(bumps ^ body))
print(f"Yanda: ust krem bant {TOP_BAND} mm, on krem cizgi {F_BAND} mm; ahsap ic yuzu x={WOOD_T}, sasi ic x={XI}")
# tirnak icin panel arkasinda bos alan var mi? (kesigin altinda, panel arka yuzunun 2.5 mm gerisine kadar)
nail = L2W(box(W / 2 - 8, pv1 - NOTCH_D - 2.0, -PANEL_T - 2.5, W / 2 + 8, pv1, -PANEL_T - 0.01))
print("Tirnak bolgesi engeli: govde", v(nail ^ body), " ekran", v(nail ^ disp), " panel", v(nail ^ panel))
# basili konum: keycap TRAVEL kadar asagida; plakaya, kuyuya, anahtar govdesine (stem haric) degmemeli
_pressed = caps.translate((0, 0, -TRAVEL))
_sw_body = switches - sum((box(kx - CROSS_L, key_y - CROSS_L, plate_top + 1.0, kx + CROSS_L, key_y + CROSS_L, plate_top + STEM_ABOVE + 1)
                     for kx in key_x), M())
print("Basili keycap kesisimi: plaka", v(_pressed ^ lid), " govde", v(_pressed ^ body), " anahtar govdesi", v(_pressed ^ _sw_body),
      f" | keycap alti basiliyken plaka ustunden {cap_bot - TRAVEL - plate_top:.1f} mm yukarida")
print(f"Keycap'ler govde ustunden {CAP_UP} mm disarida; tam basinca ust yuz {CAP_UP - TRAVEL:+.1f} mm")
print("Son govdede miknatis ceplerine dolan malzeme (hepsi 0 olmali):", pocket_fill, " cep hacimleri:", pocket_shape)
_cp = cover_mag_pockets ^ box(-1, DB, -1, W + 1, DEPTH, H + 1)
_pp = L2W(pad_pockets ^ box(-1, -1, -PANEL_T - PAD_H, W + 1, 200, 0))
_lm = lid_mag ^ box(-1, -1, z_lb, W + 1, 200, H)
print("Son parcalarda miknatis ceplerine dolan malzeme: arka kapak", round((_cp ^ cover).volume(), 3),
      " on panel", round((_pp ^ panel).volume(), 3), " tus plakasi", round((_lm ^ lid).volume(), 3))
# arka kapak + arka tabla + pil + ESP birlikte arkaya cekilebiliyor mu? (govde ve ahsaba degmemeli)
_rear_all = cover + rear + bat_mod + panel_parts
print("Arka kapak grubu cekilirken kesisim:", {s_: v(_rear_all.translate((0, s_, 0)) ^ (body + wood)) for s_ in (0.5, 3, 10, 20, 35, 50)})
_pin_bottom = plate_top - SW_BELOW - SW_PINS
print(f"Pil tepesi z={bat_top:.1f}, anahtar pin ucu z={_pin_bottom:.1f} -> kablo payi {_pin_bottom - bat_top:.1f} mm;"
      f" ek yukseklik (panel) {EXTRA_V:.1f} mm, ek genislik {2 * EXTRA_U:.1f} mm")
print(f"Pil modulu x={bat_x0:.1f}..{bat_x1:.1f}, y={y_mf:.1f}..{y_mb:.1f}; alt kolonlar y={Y_COLEND:.1f}'de biter")
# ekranin arkasinda ESP karti icin bos derinlik: PCB alaninin arkasinda, ilk engele (govde, pil, tabla, anahtar, tus plakasi) kadar
_obst = body + rear + bat_mod + switches + lid


def _free(u0, u1, v0, v1):
    lo, hi = 0.0, 40.0
    for _ in range(18):
        mid = (lo + hi) / 2
        probe = L2W(box(u0, v0, w_pcb_back - mid, u1, v1, w_pcb_back - 0.05))
        if (probe ^ _obst).volume() > 0.01:
            hi = mid
        else:
            lo = mid
    return lo


_cu = (pcb_u0 + pcb_u0 + PCB_W) / 2
print(f"Ekran PCB arkasinda bos derinlik (PCB arka yuzunden): tum PCB alani {_free(pcb_u0, pcb_u0 + PCB_W, pcb_v0, pcb_v1):.1f} mm, "
      f"orta 60x20 mm bolge {_free(_cu - 30, _cu + 30, hcy - 10, hcy + 10):.1f} mm")
print(f"Tus plakasi: kuyunun onunde {key_y - wy - (yfr(H) + TRAY_CLR * math.sqrt(2)):.1f} mm, arkasinda {y_b - TRAY_CLR - (key_y + wy):.1f} mm | "
      f"govde bandi: plakanin onunde {yfr(H) - TOP_Y:.1f} mm, arkasinda {DEPTH - y_b:.1f} mm | derinlik {DEPTH:.1f} mm")
# krem gövde, icerideki dolgular dahil, hicbir yerde krem dis yuzeyin (S_c) disina tasmamali
print("Govdenin krem dis yuzeyden tasan hacmi (0 olmali):", round((body - S_c).volume(), 4))
_lz = cover ^ box(-1, DB - LIP_H - 1, -1, W + 1, DB - 0.001, H + 1)
print("Kapak dudaginda 2 mm3'ten kucuk parca (0 olmali):", sum(1 for p in _lz.decompose() if p.volume() < 2.0))

print(f"Pil modulu vidali: PCB alti tabandan {pcb_b - fz:.1f} mm, delik merkezleri {BAT_HOLE_DX} x {BAT_HOLE_DY},"
      f" direk cap {BOSS_D}, insert deligi {INS_HOLE} x {INS_DEPTH} mm, vida M3 x {BAT_PCB_T + 4.5:.0f}")
_bh = M.cylinder(SCREW_HEAD[1] + 30, SCREW_HEAD[0] / 2 + 0.5, circular_segments=SEG)
print("Vida baslari: pil/anahtar modeli ile cakisma", v(sum((_bh.translate((hx, hy, pcb_t + 0.01)) for hx, hy in bat_holes), M()) ^ (bat_mod - screws)),
      " tabla ile", v(screws ^ rear), f" | direk kartin altinda uzun kenardan {(BAT_W - BAT_HOLE_DY) / 2 + BOSS_D / 2:.1f} mm, kisa kenardan {(BAT_L - BAT_HOLE_DX) / 2 + BOSS_D / 2:.1f} mm iceri girer")

_others = body + wood + rear + bat_mod + lid + switches + disp + panel
print("Arka panel: anahtar/diger", v(sw_rocker ^ _others), " soket/diger", v(usb_sock ^ _others), " anahtar/kapak", v(sw_rocker ^ cover),
      " soket/kapak", v(usb_sock ^ cover), " anahtar/soket", v(sw_rocker ^ usb_sock))
_ws = box(pn_x - 6, DEPTH - 19 - 10, sw_z - 5, pn_x + 6, DEPTH - 19, sw_z + 5)
print("Anahtar pinlerinin arkasinda 10 mm kablo yeri bos mu (0 olmali):", v(_ws ^ _others))
_thin = cover ^ box(pn_x - 1, DB - 0.5, sw_z + AP.SW_HOLE / 2 + 0.3, pn_x + 1, DEPTH + 1, sw_z + AP.SW_HOLE / 2 + 0.6)
print(f"Arka panel: soket merkezi x={pn_x:.2f} z={usb_z:.2f} (yan kenara {_cb[3] - pn_x:.2f}, alt kenara {usb_z - _cb[2]:.2f} mm), anahtar z={sw_z:.2f};"
      f" delik cevresi kapak kalinligi {(_thin.bounding_box()[4] - _thin.bounding_box()[1]):.2f} mm")
