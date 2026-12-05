# Ekran 2x8 soketine takilan adaptor karti (TRACK FLY OLED V02) - montaj cizimi icin yaklasik model.
# Olculer kullanicinin kart cizimimden (20 px = 1 mm) alindi.
# Kart yerel ekseni (sag elli): x = cizimde saga (0..26), y = cizimde yukari (0 ust kenar = OLED kenari, -45 alt kenar),
# z = ekrana dogru (0 = parca yuzu, -PCB_T = bakir yuzu).
from manifold3d import Manifold as M

SEG = 24
CARD_W, CARD_L, PCB_T = 26.0, 45.0, 1.6
P = 2.54

# J1: 2x8 erkek header, parca yuzunde (plastik 2.5, uzun uc 6.0 ekran soketine, kisa uc 3.0 bakirda)
J1_X = [24.1 - P * k for k in range(8)]          # pin 2/1 sagda ... pin 16/15 solda
J1_Y_EVEN, J1_Y_ODD = -4.7, -4.7 - P             # cift numarali pinler ust sira
J1_CUT = {11, 12, 13}                            # kesilen pinler
HDR_PL, HDR_LONG, HDR_SHORT = 2.5, 6.0, 3.0
J1_C = ((J1_X[0] + J1_X[-1]) / 2, (J1_Y_EVEN + J1_Y_ODD) / 2)   # header merkezi (kart yerel)

# ESP32-C3 SuperMini: cip yuzu ekrana dogru, erkek pin seritleri uzerinde
ESP_X0, ESP_X1, ESP_Y0, ESP_Y1 = 1.5, 24.0, -28.5, -10.5
ESP_T = 1.0
ESP_PIN_X = [3.8 + P * k for k in range(8)]
ESP_PIN_Y = (-11.85, -27.1)
USB_X1, USB_Y0, USB_Y1, USB_L, USB_H = 25.4, -23.97, -15.03, 7.35, 3.26

# direncler ve J2 (7 pin JST-XH, bakir yuzde yatik, alt kenarda)
R1_P = [(3.8, -34.6), (3.8, -37.1)]
R2_P = [(8.25, -34.6), (15.85, -34.6)]
J2_X = [5.75 + 2.5 * k for k in range(7)]
XH_LEN = 2.5 * 6 + 4.9


def box(x0, y0, z0, x1, y1, z1):
    return M.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cyl(d, z0, z1, x, y, seg=SEG):
    return M.cylinder(z1 - z0, d / 2, circular_segments=seg).translate((x, y, z0))


def hrow(xs, y, z0, z1, pl0, pl1):
    """pin seridi: plastik govde (z pl0..pl1) + kare pinler (z0..z1)"""
    m = box(min(xs) - P / 2, y - P / 2, pl0, max(xs) + P / 2, y + P / 2, pl1)
    for x in xs:
        m += box(x - 0.32, y - 0.32, z0, x + 0.32, y + 0.32, z1)
    return m


def parts():
    """kart yerel koordinatlarda parcalar: ad -> Manifold"""
    d = {}
    pcb = box(0, -CARD_L, -PCB_T, CARD_W, 0, 0)
    for xs, y in ((J1_X, J1_Y_EVEN), (J1_X, J1_Y_ODD)):
        for x in xs:
            pcb -= cyl(1.0, -PCB_T - 1, 1, x, y, 12)
    d["kart"] = pcb
    # J1 header (kesilen pinler yok)
    j1 = box(J1_X[-1] - P / 2, J1_Y_ODD - P / 2, 0, J1_X[0] + P / 2, J1_Y_EVEN + P / 2, HDR_PL)
    for k, x in enumerate(J1_X):
        for y, num in ((J1_Y_EVEN, 2 * k + 2), (J1_Y_ODD, 2 * k + 1)):
            if num in J1_CUT:
                continue
            j1 += box(x - 0.32, y - 0.32, -PCB_T - HDR_SHORT, x + 0.32, y + 0.32, HDR_PL + HDR_LONG)
    d["j1"] = j1
    # ESP pin seritleri (plastik kart ile ESP arasinda)
    d["esp_pin"] = sum((hrow(ESP_PIN_X, y, -PCB_T - 2.0, HDR_PL + ESP_T + 0.8, 0, HDR_PL) for y in ESP_PIN_Y), M())
    z_e0 = HDR_PL
    esp = box(ESP_X0, ESP_Y0, z_e0, ESP_X1, ESP_Y1, z_e0 + ESP_T)
    for x in ESP_PIN_X:
        for y in ESP_PIN_Y:
            esp -= cyl(1.0, z_e0 - 1, z_e0 + 2, x, y, 12)
    esp += box(6.0, -22.5, z_e0 + ESP_T, 11.0, -17.5, z_e0 + ESP_T + 0.9)          # C3 cip
    esp += box(13.0, -25.5, z_e0 + ESP_T, 16.5, -13.5, z_e0 + ESP_T + 1.2)         # anten/regulator bolgesi
    esp += box(USB_X1 - USB_L, USB_Y0, z_e0 + ESP_T, USB_X1, USB_Y1, z_e0 + ESP_T + USB_H)   # USB-C
    d["esp"] = esp
    # R1 dik, R2 yatik (parca yuzu)
    (ax, ay), (bx, by) = R1_P
    r1 = cyl(2.4, 0.4, 6.8, ax, ay) + cyl(0.5, 6.7, 8.6, ax, ay, 8)
    r1 += box(ax - 0.25, by - 0.25, 8.2, ax + 0.25, ay + 0.25, 8.7) + cyl(0.5, -PCB_T - 1.5, 8.6, bx, by, 8)
    r1 += cyl(0.5, -PCB_T - 1.5, 0.5, ax, ay, 8)
    d["r1"] = r1
    (cx0, cy), (cx1, _) = R2_P
    r2 = M.cylinder(6.0, 1.15, circular_segments=SEG).rotate((0, 90, 0)).translate((9.05, cy, 1.25))
    r2 += M.cylinder(cx1 - cx0, 0.25, circular_segments=8).rotate((0, 90, 0)).translate((cx0, cy, 1.25))
    for x in (cx0, cx1):
        r2 += cyl(0.5, -PCB_T - 1.5, 1.4, x, cy, 8)
    d["r2"] = r2
    # J2: 7 pin JST-XH, bakir yuzde yatik, agzi alt kenardan disari (-y)
    xc = sum(J2_X) / len(J2_X)
    j2 = box(xc - XH_LEN / 2, -CARD_L - 3.0, -PCB_T - 5.75, xc + XH_LEN / 2, -CARD_L + 4.0, -PCB_T)
    j2 -= box(xc - XH_LEN / 2 + 0.8, -CARD_L - 3.5, -PCB_T - 5.0, xc + XH_LEN / 2 - 0.8, -CARD_L + 1.5, -PCB_T - 0.8)
    for x in J2_X:
        j2 += box(x - 0.32, -CARD_L - 1.0, -PCB_T - 3.2, x + 0.32, -CARD_L + 3.0, -PCB_T - 2.6)
    d["j2"] = j2
    return d


def display_socket():
    """ekran arkasindaki 2x8 disi soket, soket yerel: merkez (0,0), z=0 ekran PCB arka yuzu, -z kartin tarafina"""
    return box(-4 * P, -P, -8.5, 4 * P, P, 0)
