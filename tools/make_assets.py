"""Gera assets/logo.svg, assets/print.png e assets/demo.gif (PIL).

Print e GIF desenham o corte da árvore centenária: anéis contados
crescendo quadro a quadro, com os anéis tracejados da incerteza.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from longevidade.core import relogio  # noqa: E402

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

RAIZ = os.path.join(os.path.dirname(__file__), "..")
ASSETS = os.path.join(RAIZ, "assets")

FUNDO = (46, 36, 24)
CASCA = (74, 47, 24)
CASCA2 = (91, 58, 34)
ANEL_A = (227, 193, 136)
ANEL_B = (211, 169, 104)
LINHA = (138, 90, 48)
CREME = (243, 234, 216)
OURO = (232, 207, 159)
VERMELHO = (122, 46, 29)


def fonte(tamanho, negrito=False):
    nomes = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if negrito
        else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for nome in nomes:
        if os.path.exists(nome):
            return ImageFont.truetype(nome, tamanho)
    return ImageFont.load_default()


def desenhar_corte(d, cx, cy, raio, aneis, n_visiveis, n_incerteza):
    d.ellipse([cx - raio, cy - raio, cx + raio, cy + raio], fill=CASCA)
    r2 = raio * 0.94
    d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=CASCA2)
    for i in range(90):  # casca rugosa
        a = i * 2.39996
        r1 = raio * (0.90 + (i % 5) * 0.016)
        d.line([cx + r1 * math.cos(a), cy + r1 * math.sin(a),
                cx + (r1 + raio * 0.055) * math.cos(a),
                cy + (r1 + raio * 0.055) * math.sin(a)],
               fill=(58, 36, 18), width=max(2, raio // 90))
    visiveis = aneis[:n_visiveis]
    soma = sum(a["largura_relativa"] for a in aneis) or 1.0
    acc, raios = 0.0, []
    for a in visiveis:
        acc += a["largura_relativa"]
        raios.append(raio * 0.84 * acc / soma)
    for i in range(len(raios) - 1, -1, -1):
        r = raios[i]
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  fill=ANEL_A if i % 2 == 0 else ANEL_B,
                  outline=LINHA, width=1)
    if raios:  # rachadura
        pts = [(cx, cy), (cx + raio * .28, cy - raio * .21),
               (cx + raio * .51, cy - raio * .35),
               (cx + raio * .78, cy - raio * .51)]
        d.line(pts, fill=(107, 68, 35), width=max(2, raio // 80))
    for k in range(1, n_incerteza + 1):  # incerteza tracejada
        r = raio + k * raio * 0.012
        tom = max(90, 205 - k * 7)
        for graus in range(k * 7, 360 + k * 7, 18):
            a1, a2 = math.radians(graus), math.radians(graus + 7)
            d.line([cx + r * math.cos(a1), cy + r * math.sin(a1),
                    cx + r * math.cos(a2), cy + r * math.sin(a2)],
                   fill=(tom, tom - 18, tom - 55), width=1)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(107, 68, 35))


def logo():
    r = relogio()
    aneis = r["aneis"]
    soma = sum(a["largura_relativa"] for a in aneis)
    acc, circulos = 0.0, []
    for i, a in enumerate(aneis):
        acc += a["largura_relativa"]
        raio = 86 * acc / soma
        circulos.append(
            f'<circle cx="100" cy="100" r="{raio:.1f}" '
            f'fill="{"#e3c188" if i % 2 == 0 else "#d3a968"}" '
            f'stroke="#8a5a30" stroke-width="0.7"/>')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" '
           'viewBox="0 0 200 200">\n'
           '<circle cx="100" cy="100" r="98" fill="#4a2f18"/>\n'
           '<circle cx="100" cy="100" r="92" fill="#5b3a22"/>\n'
           + "\n".join(reversed(circulos))
           + '\n<circle cx="100" cy="100" r="3" fill="#6b4423"/>\n</svg>\n')
    with open(os.path.join(ASSETS, "logo.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def print_png():
    r = relogio()
    img = Image.new("RGB", (1200, 760), FUNDO)
    d = ImageDraw.Draw(img)
    d.text((600, 36), "ARA 962 — Longevidade", font=fonte(40, True),
           fill=OURO, anchor="ma")
    d.text((600, 88), "a árvore centenária · relógio de envelhecimento "
           "SIMULADO", font=fonte(22), fill=(205, 187, 150), anchor="ma")
    # faixa de aviso
    d.rounded_rectangle([150, 128, 1050, 176], 8, fill=(90, 35, 23),
                        outline=(224, 161, 132), width=2)
    d.text((600, 140), "Coeficientes inventados — não é diagnóstico nem "
           "recomendação médica", font=fonte(21, True),
           fill=(255, 227, 211), anchor="ma")
    desenhar_corte(d, 330, 470, 235, r["aneis"], len(r["aneis"]),
                   round(r["incerteza"]["meia_largura_anos"]))
    d.text((330, 714), f"{r['aneis_contados']} anéis contados",
           font=fonte(26, True), fill=OURO, anchor="ma")
    # placa de madeira
    d.rounded_rectangle([640, 210, 1140, 700], 10, fill=(107, 68, 35),
                        outline=(74, 47, 24), width=4)
    for x in range(704, 1140, 64):
        d.line([x, 214, x, 696], fill=(92, 58, 30), width=3)
    d.text((890, 232), "Hábitos fictícios", font=fonte(28, True),
           fill=CREME, anchor="ma")
    y = 292
    for c in r["contribuicoes"]:
        d.text((668, y), c["rotulo"].split(" (")[0], font=fonte(20),
               fill=CREME)
        sinal = "+" if c["contribuicao_anos_brinquedo"] >= 0 else ""
        d.text((1112, y), f"{sinal}{c['contribuicao_anos_brinquedo']:.2f}",
               font=fonte(20, True), fill=(255, 233, 184), anchor="ra")
        y += 40
    d.rounded_rectangle([668, y + 8, 1112, y + 108], 8, fill=CREME)
    d.text((890, y + 20), f"relógio de brinquedo: "
           f"{r['idade_simulada_brinquedo']:.1f} anos",
           font=fonte(22, True), fill=(74, 47, 24), anchor="ma")
    d.text((890, y + 58), f"± {r['incerteza']['meia_largura_anos']:.1f} anos "
           "de incerteza (enorme)", font=fonte(21), fill=VERMELHO,
           anchor="ma")
    img.save(os.path.join(ASSETS, "print.png"))


def demo_gif():
    r = relogio()
    total = len(r["aneis"])
    quadros = []
    passos = [2, 6, 12, 20, 28, 36, 43, total, total, total]
    for i, n in enumerate(passos):
        img = Image.new("RGB", (900, 640), FUNDO)
        d = ImageDraw.Draw(img)
        d.text((450, 26), "ARA 962 — Longevidade (árvore centenária)",
               font=fonte(30, True), fill=OURO, anchor="ma")
        d.text((450, 70), "SIMULAÇÃO: coeficientes inventados, sem valor "
               "médico", font=fonte(20, True), fill=(255, 190, 160),
               anchor="ma")
        inc = round(r["incerteza"]["meia_largura_anos"]) if n == total else 0
        desenhar_corte(d, 300, 370, 205, r["aneis"], n, inc)
        d.text((300, 592), f"{n} anéis contados", font=fonte(26, True),
               fill=OURO, anchor="ma")
        d.rounded_rectangle([570, 150, 860, 520], 10, fill=(107, 68, 35),
                            outline=(74, 47, 24), width=4)
        d.text((715, 172), "relógio de", font=fonte(26), fill=CREME,
               anchor="ma")
        d.text((715, 206), "brinquedo", font=fonte(26), fill=CREME,
               anchor="ma")
        if n == total:
            d.text((715, 268), f"{r['idade_simulada_brinquedo']:.1f} anos",
                   font=fonte(38, True), fill=(255, 233, 184), anchor="ma")
            d.text((715, 330), f"± {r['incerteza']['meia_largura_anos']:.1f}",
                   font=fonte(34, True), fill=(255, 190, 160), anchor="ma")
            d.text((715, 380), "anos de incerteza", font=fonte(22),
                   fill=CREME, anchor="ma")
            d.text((715, 430), "(enorme de", font=fonte(22), fill=CREME,
                   anchor="ma")
            d.text((715, 462), "propósito)", font=fonte(22), fill=CREME,
                   anchor="ma")
        else:
            d.text((715, 300), "contando…", font=fonte(28), fill=CREME,
                   anchor="ma")
        quadros.append(img)
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=420, loop=0)


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    logo()
    print_png()
    demo_gif()
    print("assets gerados: logo.svg print.png demo.gif")
