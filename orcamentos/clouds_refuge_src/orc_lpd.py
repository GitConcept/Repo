import os, img2pdf, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

D = os.path.dirname(os.path.abspath(__file__))
TR = "/root/.claude/projects/-home-user-Repo/0e156a42-e4d4-5770-980b-65282302f3a2/tool-results"
FOTO_JANELA = f"{TR}/mcp-Google_Drive-blob-1797596231000-q59r1d.jpg"
FOTO_VINHO = f"{TR}/mcp-Google_Drive-blob-1797596237868-g9ry3l.jpg"
FOTO_CAPA = f"{D}/fotos_previa/p021_c.jpg"  # trocar pelo original: CHALÉ FLOREST 094 @LUGAR.PRA.DOIS.jpg
FOTO_P2 = f"{D}/fotos_previa/lu14_c.jpg"  # trocar pelo original: LUA CRESCENTE @LUGAR.PRA.DOIS077.jpg (Luar do Vale)
FOTO_P3 = f"{D}/fotos_previa/ca3_c.jpg"  # frame do vídeo LUGAR PRA DOIS - CAMERA @CARAÍVA 91.mp4

W, H = 1920, 1080
DARK = (20, 21, 18)
INK = (28, 27, 25)
CREAM = (238, 233, 224)
PAPER = (239, 235, 228)
GREY = (120, 116, 108)

def inter(w, size): return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf", size)

def grain(img, amt=10):
    a = np.asarray(img).astype(np.int16)
    n = np.random.default_rng(7).normal(0, amt, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))

def cover(img, w, h, cy=0.5):
    r = w / h
    if img.width / img.height > r:
        nw = int(img.height * r); x = (img.width - nw) // 2
        img = img.crop((x, 0, x + nw, img.height))
    else:
        nh = int(img.width / r); y = int((img.height - nh) * cy)
        img = img.crop((0, y, img.width, y + nh))
    return img.resize((w, h), Image.LANCZOS)

def mixed(d, xy, parts, size, fill):
    """Título com pesos misturados na mesma linha: [('lugar','Light'),('pra dois','Bold')]"""
    x, y = xy
    for i, (t, w) in enumerate(parts):
        if w == "Serif":
            f = ImageFont.truetype(f"{D}/fonts/CG.ttf", int(size * 1.18))
            try: f.set_variation_by_axes([500])
            except Exception: pass
        else:
            f = inter(w, size)
        d.text((x, y), t, font=f, fill=fill, anchor="ls")
        x += d.textlength(t, font=f) + (size * 0.22 if i < len(parts) - 1 else 0)

def block(d, x, y, lines, font, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill); y += lh
    return y

def wrap(d, text, font, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: out.append(cur); cur = w
    out.append(cur); return out

def logo(d, xy, size, fill, anchor="l"):
    a, b = inter("Light", size), inter("Bold", size)
    w = d.textlength("LUGAR", font=a) + d.textlength("PRA DOIS", font=b) + size * 0.25
    x, y = xy
    if anchor == "r": x -= w
    d.text((x, y), "LUGAR", font=a, fill=fill)
    d.text((x + d.textlength("LUGAR", font=a) + size * 0.25, y), "PRA DOIS", font=b, fill=fill)

def marker(d, xy, size, fill, anchor="l"):
    t1, t2 = "//////", " 2026"
    fi, fb = inter("LightItalic", size), inter("SemiBold", size)
    w = d.textlength(t1, font=fi) + d.textlength(t2, font=fb)
    x, y = xy
    if anchor == "r": x -= w
    d.text((x, y), t1, font=fi, fill=fill)
    d.text((x + d.textlength(t1, font=fi), y), t2, font=fb, fill=fill)

def frame(d, box, fill, gaps=()):
    x0, y0, x1, y1 = box
    d.line((x0, y0, x1, y0), fill=fill, width=2); d.line((x1, y0, x1, y1), fill=fill, width=2)
    d.line((x0, y1, x1, y1), fill=fill, width=2); d.line((x0, y0, x0, y1), fill=fill, width=2)

def serif_font(size):
    f = ImageFont.truetype(f"{D}/fonts/CG.ttf", size)
    try: f.set_variation_by_axes([500])
    except Exception: pass
    return f

def tracked_under(d, xy, text, font, fill, track, anchor="l"):
    ws = [d.textlength(c, font=font) for c in text]
    tot = sum(ws) + track * (len(text) - 1)
    x, y = xy
    if anchor == "m": x -= tot / 2
    x0 = x
    for c, w in zip(text, ws):
        d.text((x, y), c, font=font, fill=fill); x += w + track
    d.line((x0, y + font.size + 10, x0 + tot, y + font.size + 10), fill=fill, width=2)

def page1(cliente, projeto):
    ph = Image.open(FOTO_CAPA).convert("RGB")
    ph = ph.crop((230, 0, ph.width, ph.height))
    pg = cover(ph, W, H, 0.55)
    from PIL import ImageFilter as _F
    pg = pg.filter(_F.GaussianBlur(5))
    pg = ImageEnhance.Brightness(pg).enhance(0.82)
    pg = ImageEnhance.Contrast(pg).enhance(1.1)
    pg = ImageEnhance.Color(pg).enhance(0.9)
    # escurece levemente o centro para o título respirar
    veil = Image.new("RGB", (W, H), DARK)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((0, 330, W, 760), fill=95)
    from PIL import ImageFilter
    pg = Image.composite(veil, pg, m.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(pg, "RGBA")
    marker(d, (110, 90), 34, CREAM)
    logo(d, (W - 110, 90), 34, CREAM, "r")
    # título grande com "seleção de texto" (referência 1)
    d.text((W / 2, 405), "uma proposta para", font=inter("Light", 48), fill=CREAM, anchor="ms")
    fs = serif_font(230)
    tw = d.textlength(cliente, font=fs)
    x0, x1 = W / 2 - tw / 2 - 30, W / 2 + tw / 2 + 30
    y0, y1 = 455, 650
    d.rectangle((x0, y0, x1, y1), fill=(201, 214, 170, 150))
    d.line((x0, y0 - 10, x0, y1), fill=(201, 214, 170, 255), width=5)
    d.line((x1, y0, x1, y1 + 10), fill=(201, 214, 170, 255), width=5)
    d.ellipse((x0 - 16, y0 - 40, x0 + 16, y0 - 8), fill=(201, 214, 170, 255))
    d.ellipse((x1 - 16, y1 + 8, x1 + 16, y1 + 40), fill=(201, 214, 170, 255))
    d.text((W / 2, 600), cliente, font=fs, fill=CREAM, anchor="ms")
    caps_line(d, (W / 2, 730), [(projeto.upper(), "Bold")], 30, CREAM, track=6, underline=False)
    logo(d, (110, 960), 34, CREAM)
    marker(d, (W - 110, 960), 34, CREAM, "r")
    return grain(pg, 12)

def page2(cliente, sub, itens, valor):
    pg = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(pg)
    # foto
    fx0, fy0, fx1, fy1 = 1130, 90, 1830, 990
    ph = cover(ImageEnhance.Color(Image.open(FOTO_P2).convert("RGB")).enhance(0.85), fx1 - fx0, fy1 - fy0, 0.5)
    d.line((980, 250, 1130, 250), fill=INK, width=2)
    pg.paste(ph, (fx0, fy0))
    d.line((1060, 250, 1060, 1040), fill=INK, width=2); d.line((1060, 1040, 1780, 1040), fill=INK, width=2)
    # topo
    logo(d, (110, 90), 28, INK)
    marker(d, (1060, 90), 28, INK, "r")
    # título
    mixed(d, (104, 330), [(cliente.split()[0].lower(), "Light"), (" ".join(cliente.split()[1:]).lower(), "Serif")], 120, INK)
    d.text((110, 375), sub, font=inter("Regular", 30), fill=GREY)
    # escopo
    f = inter("Medium", 30)
    y = 500
    for it in itens:
        y = block(d, 110, y, wrap(d, it.upper(), f, 860), f, INK, 42) + 14
    # investimento
    t = "INVESTIMENTO TOTAL"
    ft = inter("Medium", 24)
    x = 110
    for c in t:
        d.text((x, 815), c, font=ft, fill=INK); x += d.textlength(c, font=ft) + 5
    d.line((110, 850, x - 5, 850), fill=INK, width=2)
    d.text((104, 985), valor, font=inter("Bold", 130), fill=INK, anchor="ls")
    return grain(pg, 7)

def motion_blur(img, k):
    a = np.asarray(img).astype(np.float32)
    ker = np.ones(k, np.float32) / k
    out = np.empty_like(a)
    for c in range(3):
        out[..., c] = np.apply_along_axis(lambda r: np.convolve(np.pad(r, k, mode="edge"), ker, "same")[k:-k], 1, a[..., c])
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def caps_line(d, xy, parts, size, fill, track=4, anchor="m", underline=True):
    """linha de caixa-alta espaçada e sublinhada, com trechos em peso diferente"""
    fonts = {w: inter(w, size) for _, w in parts}
    chars = [(c, fonts[w]) for t, w in parts for c in t]
    ws = [d.textlength(c, font=f) for c, f in chars]
    tot = sum(ws) + track * (len(chars) - 1)
    x, y = xy
    if anchor == "m": x -= tot / 2
    x0 = x
    for (c, f), w in zip(chars, ws):
        d.text((x, y), c, font=f, fill=fill); x += w + track
    if underline: d.line((x0, y + size + 9, x0 + tot, y + size + 9), fill=fill, width=2)

def page3():
    from PIL import ImageFilter
    ph = Image.open(FOTO_P3).convert("RGB")
    h = int(ph.width * 9 / 16); y = int(ph.height * 0.30)
    ph = ph.crop((0, y, ph.width, y + h)).resize((W // 2, H // 2), Image.LANCZOS)
    ph = motion_blur(ph, 61).filter(ImageFilter.GaussianBlur(2)).resize((W, H), Image.BICUBIC)
    pg = ImageEnhance.Brightness(ph).enhance(0.78)
    pg = ImageEnhance.Color(pg).enhance(0.95)
    # escurece topo e base para legibilidade
    veil = Image.new("RGB", (W, H), (12, 14, 10))
    m = np.zeros((H, W), np.float32)
    yy = np.arange(H)[:, None]
    m += np.clip((220 - yy) / 220, 0, 1) * 150 + np.clip((yy - 760) / 320, 0, 1) * 185 + 40
    pg = Image.composite(veil, pg, Image.fromarray(np.clip(m, 0, 255).astype(np.uint8)))
    d = ImageDraw.Draw(pg)
    marker(d, (64, 52), 36, CREAM)
    logo(d, (W - 64, 52), 36, CREAM, "r")
    # bloco central reduzido 20% em torno do centro
    # bloco original ocupa x 300–1530, y 268–870; reduzido a 64% e centralizado
    k, bx, by, tx, ty = 0.64, 915, 569, 960, 455
    S = lambda x, y: (tx + (x - bx) * k, ty + (y - by) * k)
    ft = inter("SemiBold", int(132 * k))
    d.text(S(300, 400), "Espaços", font=ft, fill=CREAM, anchor="ls")
    d.text(S(300, 545), "se sentem.", font=ft, fill=CREAM, anchor="ls")
    for a, b in [((1000, 345), (1530, 345)), ((1530, 345), (1530, 760)), ((320, 600), (320, 870)), ((320, 870), (1000, 870))]:
        d.line((*S(*a), *S(*b)), fill=CREAM, width=2)
    fl = inter("Light", int(52 * k))
    rx = S(1530, 0)[0] - 70
    d.text((rx, S(0, 790)[1]), "A gente registra o que", font=fl, fill=CREAM, anchor="rs")
    d.text((rx, S(0, 852)[1]), "se vive lá dentro.", font=fl, fill=CREAM, anchor="rs")
    caps_line(d, (W / 2, 760), [("REGISTROS SINCEROS E SENSORIAIS DE ", "Regular"), ("ESPAÇOS E EXPERIÊNCIAS", "Bold")], 30, CREAM, underline=False)
    caps_line(d, (W / 2, 814), [("LUZ, TEXTURA, SOM E SILÊNCIO", "Bold"), (" COMO ELES SÃO", "Regular")], 30, CREAM, underline=False)
    logo(d, (64, H - 52 - 36), 36, CREAM)
    d.text((W - 64, H - 52 - 36), "@LUGAR.PRA.DOIS", font=inter("Bold", 32), fill=CREAM, anchor="ra")
    return grain(pg, 10)

def gerar(cliente, projeto, sub, itens, valor, saida):
    tmp = os.path.join(D, "out"); os.makedirs(tmp, exist_ok=True)
    jpgs = []
    for i, p in enumerate((page1(cliente, projeto), page2(cliente, sub, itens, valor), page3()), 1):
        f = f"{tmp}/pg{i}.jpg"; p.save(f, "JPEG", quality=92); jpgs.append(f)
    lay = img2pdf.get_layout_fun((img2pdf.mm_to_pt(1920 * 0.352778), img2pdf.mm_to_pt(1080 * 0.352778)))
    open(saida, "wb").write(img2pdf.convert(jpgs, layout_fun=lay))

if __name__ == "__main__":
    gerar("Clouds Refuge", "Produção audiovisual e fotografia", "Produção audiovisual e fotografia",
          ["1 vídeo editado apresentando toda a estrutura do local",
           "Fotos de catálogo do espaço",
           "Custos de deslocamento inclusos"],
          "R$ 2.200", os.path.join(D, "..", "Orcamento_Clouds_Refuge_LugarPraDois_PREVIA.pdf"))
