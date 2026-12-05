# Arka kapak panel elemanlari: KCD5 yuvarlak acma/kapama anahtari + panel tipi USB-C soket.
# Yerel eksenler: z = eleman ekseni, z=0 kapagin DIS yuzu (disari +z), kapak z = -T_C..0.
# Delik/cep kesicileri ve kontrol modelleri merkez (0,0)'da uretilir; ana model ve test plakasi bunu kullanir.
# Calistirilirsa test plakasi uretir: panel_test_plakasi.stl
from manifold3d import Manifold as M
import trimesh

SEG = 64
T_C = 4.0                       # arka kapak kalinligi
PANEL_T = 2.0                   # deliklerin cevresinde birakilan duvar (tirnaklar ince panele gore; icten cep acilir)

# KCD5 yuvarlak rocker anahtar (cizimden)
SW_GOVDE = 14.0                 # olculen: tirnakli (centikli) govde capi
SW_HOLE = 14.4                  # montaj deligi (16.2 test baskisinda bol geldi; baskida ~14.2 olur)
SW_FLANGE, SW_FL_T = 17.3, 1.6  # dis flans capi, kalinligi
SW_ROCK = 2.95 - 1.6            # rocker'in flanstan cikintisi
SW_BODY = (15.0, 13.95)         # govde kesiti
SW_DEPTH, SW_PINS = 12.9, 6.1   # flans altindan govde boyu, pin boyu (toplam 19)
SW_CLIP = 16.5                  # tirnaklarin acik hali
SW_POCKET = 19.5                # icten cep capi (tirnaklar acilabilsin)

# Panel tipi USB-C soket (cizimden)
USB_HOLE = 12.2                 # montaj deligi (cizim 12.0)
USB_KEY_W, USB_KEY_H = 3.3, 12.6   # ust/alt kanal genisligi, kanallarla toplam yukseklik (cizim 12.4)
USB_FLANGE, USB_FL_T = 14.5, 1.0
USB_BODY_D, USB_DEPTH = 12.0, 16.7 - 1.0   # govde (kanatlar haric), flans altindan boy
USB_CABLE = 10.0
USB_POCKET = 17.0


def box(x0, y0, z0, x1, y1, z1):
    return M.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cyl(d, z0, z1):
    return M.cylinder(z1 - z0, d / 2, circular_segments=SEG).translate((0, 0, z0))


def sw_cut(back=4.0):
    """anahtar deligi + icten cep (cep kapagin ic yuzunden 'back' mm daha ice uzanir: dudak vb. temizlenir)"""
    return cyl(SW_HOLE, -T_C - back - 1, 1) + cyl(SW_POCKET, -T_C - back, -PANEL_T)


def usb_cut(back=4.0):
    return cyl(USB_HOLE, -T_C - back - 1, 1) + box(-USB_KEY_W / 2, -USB_KEY_H / 2, -T_C - back - 1, USB_KEY_W / 2, USB_KEY_H / 2, 1) \
        + cyl(USB_POCKET, -T_C - back, -PANEL_T)


def sw_model():
    m = cyl(SW_FLANGE, 0, SW_FL_T) + box(-5.5, -6.0, SW_FL_T - 0.01, 5.5, 6.0, SW_FL_T + SW_ROCK)
    m += box(-SW_BODY[0] / 2, -SW_BODY[1] / 2, -SW_DEPTH, SW_BODY[0] / 2, SW_BODY[1] / 2, 0.01) ^ cyl(SW_GOVDE, -SW_DEPTH, 0.01)
    for px in (-5.0, 0.0, 5.0):
        m += box(px - 1.7, -0.25, -SW_DEPTH - SW_PINS, px + 1.7, 0.25, -SW_DEPTH + 0.01)
    return m


def usb_model():
    m = cyl(USB_FLANGE, 0, USB_FL_T) + cyl(USB_BODY_D, -USB_DEPTH, 0.01)
    m += cyl(4.0, -USB_DEPTH - USB_CABLE, -USB_DEPTH + 0.01)
    m -= box(-4.4, -1.6, -3, 4.4, 1.6, USB_FL_T + 1)              # soket agzi
    return m


if __name__ == "__main__":
    # test plakasi: kapak kalinliginda, soket altta, anahtar ustte (ana modeldeki aralikla)
    GAP = 3.0
    dz = SW_FLANGE / 2 + USB_FLANGE / 2 + GAP
    plate = box(-12, -12, -T_C, 12, dz + 10, 0)
    plate -= usb_cut(1.0)
    plate -= sw_cut(1.0).translate((0, dz, 0))
    mesh = plate.rotate((180, 0, 0))                              # dis yuz tablada
    bb = mesh.bounding_box()
    mesh = mesh.translate((-bb[0], -bb[1], -bb[2])).to_mesh()
    trimesh.Trimesh(vertices=mesh.vert_properties[:, :3], faces=mesh.tri_verts).export("panel_test_plakasi.stl")
    # anahtar delik test seridi: ayni 4 mm kapak + 2 mm duvar, uc delik capi yan yana
    sizes = (14.2, 14.4, 14.6)
    strip = box(-11, -11, -T_C, 11 + 21 * (len(sizes) - 1), 11, 0)
    for i, d in enumerate(sizes):
        c = cyl(d, -T_C - 1, 1) + cyl(SW_POCKET, -T_C - 0.5, -PANEL_T)
        strip -= c.translate((21 * i, 0, 0))
        # capi dis yuze yaz: delik altinda kucuk centik sayisi (1=14.2, 2=14.4, 3=14.6)
        for k in range(i + 1):
            strip -= box(21 * i - 3 + 3 * k - 0.6, -10.2, -0.6, 21 * i - 3 + 3 * k + 0.6, -8.6, 1)
    sm = strip.rotate((180, 0, 0)); bb = sm.bounding_box()
    sm = sm.translate((-bb[0], -bb[1], -bb[2])).to_mesh()
    trimesh.Trimesh(vertices=sm.vert_properties[:, :3], faces=sm.tri_verts).export("anahtar_delik_testi.stl")
    print("anahtar testi:", strip.status(), f"{22 + 21 * (len(sizes) - 1)} x 22 x {T_C} mm, delikler", sizes)
    print("test plakasi:", plate.status(), f"24 x {dz + 22:.1f} x {T_C} mm, delik cevresi {PANEL_T} mm; anahtar Ø{SW_HOLE}, soket Ø{USB_HOLE} + kanal {USB_KEY_W} x {USB_KEY_H}")
