"""Núcleo do ARA 962 — relógio de envelhecimento de brinquedo.

ATENÇÃO (leia antes de qualquer número): todos os coeficientes abaixo
foram INVENTADOS para fins de ilustração/didática. Eles não vêm de
estudo nenhum, não medem idade biológica, não estimam expectativa de
vida e NÃO são recomendação médica. O intervalo de incerteza é
propositalmente enorme para deixar cristalino que o resultado é uma
simulação rotulada, não uma medida. Ciência do envelhecimento de
verdade envolve genética, ambiente, história clínica e muito mais —
nada disso cabe num formulário de hábitos fictícios.
"""

from __future__ import annotations

import math

AVISO = (
    "SIMULAÇÃO ROTULADA — coeficientes de brinquedo inventados, sem base "
    "científica. Não é diagnóstico, não é recomendação médica, não mede "
    "idade biológica nem expectativa de vida. Para saúde de verdade, "
    "procure um profissional de saúde."
)

# Cada hábito fictício: (rótulo, unidade, mínimo, máximo, referência
# neutra, coeficiente inventado em "anos de brinquedo" por unidade,
# teto da contribuição). Sinal: positivo = relógio de brinquedo anda
# mais rápido; negativo = anda mais devagar. TUDO inventado.
HABITOS: dict[str, dict] = {
    "sono_horas": {
        "rotulo": "Sono (horas/noite)", "unidade": "h",
        "min": 3.0, "max": 12.0, "referencia": 7.5,
        "coef": -0.9, "teto": 3.0, "passo": 0.5,
    },
    "atividade_min_semana": {
        "rotulo": "Atividade física (min/semana)", "unidade": "min",
        "min": 0.0, "max": 900.0, "referencia": 150.0,
        "coef": -0.006, "teto": 3.0, "passo": 30.0,
    },
    "tabagismo_nivel": {
        "rotulo": "Tabagismo (0=nunca, 1=passado, 2=atual)", "unidade": "nível",
        "min": 0.0, "max": 2.0, "referencia": 0.0,
        "coef": 2.8, "teto": 5.6, "passo": 1.0,
    },
    "alcool_doses_semana": {
        "rotulo": "Álcool (doses/semana)", "unidade": "doses",
        "min": 0.0, "max": 40.0, "referencia": 2.0,
        "coef": 0.22, "teto": 3.5, "passo": 1.0,
    },
    "alimentacao_nota": {
        "rotulo": "Alimentação (nota fictícia 0–10)", "unidade": "nota",
        "min": 0.0, "max": 10.0, "referencia": 5.0,
        "coef": -0.45, "teto": 2.25, "passo": 1.0,
    },
    "convivio_nota": {
        "rotulo": "Convívio social (nota fictícia 0–10)", "unidade": "nota",
        "min": 0.0, "max": 10.0, "referencia": 5.0,
        "coef": -0.35, "teto": 1.75, "passo": 1.0,
    },
    "estresse_nota": {
        "rotulo": "Estresse percebido (nota fictícia 0–10)", "unidade": "nota",
        "min": 0.0, "max": 10.0, "referencia": 5.0,
        "coef": 0.4, "teto": 2.0, "passo": 1.0,
    },
}

PREMISSAS_DEMO: dict = {
    "idade_cronologica": 48,
    "sono_horas": 6.5,
    "atividade_min_semana": 90,
    "tabagismo_nivel": 1,
    "alcool_doses_semana": 5,
    "alimentacao_nota": 6,
    "convivio_nota": 7,
    "estresse_nota": 6,
}

# Incerteza de brinquedo, propositalmente enorme: meia-largura mínima
# de 14 anos, crescendo com o tamanho do ajuste total.
INCERTEZA_BASE_ANOS = 14.0
INCERTEZA_POR_AJUSTE = 0.6


def _numero(valor, campo: str) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{campo} precisa ser número")
    v = float(valor)
    if not math.isfinite(v):
        raise ValueError(f"{campo} precisa ser finito")
    return v


def validar(premissas: dict | None) -> dict:
    """Valida e completa premissas com a demo fictícia."""
    p = dict(PREMISSAS_DEMO)
    if premissas:
        if not isinstance(premissas, dict):
            raise ValueError("premissas precisam ser um objeto JSON")
        desconhecidas = set(premissas) - set(p)
        if desconhecidas:
            raise ValueError(f"campos desconhecidos: {sorted(desconhecidas)}")
        p.update(premissas)
    idade = _numero(p["idade_cronologica"], "idade_cronologica")
    if not 1 <= idade <= 120:
        raise ValueError("idade_cronologica fora de 1–120")
    p["idade_cronologica"] = idade
    for campo, spec in HABITOS.items():
        v = _numero(p[campo], campo)
        if not spec["min"] <= v <= spec["max"]:
            raise ValueError(
                f"{campo} fora de {spec['min']:g}–{spec['max']:g} {spec['unidade']}")
        p[campo] = v
    return p


def contribuicoes(p: dict) -> list[dict]:
    """Contribuição fictícia de cada hábito, com teto por hábito."""
    lista = []
    for campo, spec in HABITOS.items():
        bruto = spec["coef"] * (p[campo] - spec["referencia"])
        limitado = max(-spec["teto"], min(spec["teto"], bruto))
        lista.append({
            "habito": campo,
            "rotulo": spec["rotulo"],
            "valor": p[campo],
            "referencia_neutra": spec["referencia"],
            "coeficiente_inventado": spec["coef"],
            "contribuicao_anos_brinquedo": round(limitado, 3),
            "atingiu_teto": abs(bruto) > spec["teto"] + 1e-12,
        })
    return lista


def aneis(p: dict, ajuste: float) -> list[dict]:
    """Anéis de crescimento fictícios: um por ano cronológico.

    A largura de cada anel é uma função determinística de brinquedo
    (seno + fase do ajuste total) — só para desenhar a árvore.
    """
    total = int(round(p["idade_cronologica"]))
    fase = ajuste * 0.35
    lista = []
    for ano in range(1, total + 1):
        largura = 1.0 + 0.45 * math.sin(ano * 0.7 + fase) \
            + 0.2 * math.sin(ano * 0.23)
        lista.append({"ano": ano, "largura_relativa": round(max(0.25, largura), 3)})
    return lista


def relogio(premissas: dict | None = None) -> dict:
    """Relógio simulado: idade cronológica + ajustes fictícios.

    Devolve também o intervalo de incerteza enorme e a sensibilidade
    (o que muda no brinquedo ao mexer um passo em cada hábito).
    """
    p = validar(premissas)
    contribs = contribuicoes(p)
    ajuste = round(sum(c["contribuicao_anos_brinquedo"] for c in contribs), 3)
    simulada = round(p["idade_cronologica"] + ajuste, 2)
    meia = round(INCERTEZA_BASE_ANOS + INCERTEZA_POR_AJUSTE * abs(ajuste), 2)
    sensibilidade = []
    for campo, spec in HABITOS.items():
        q = dict(p)
        q[campo] = min(spec["max"], p[campo] + spec["passo"])
        if q[campo] == p[campo]:
            q[campo] = max(spec["min"], p[campo] - spec["passo"])
        novo = round(sum(c["contribuicao_anos_brinquedo"]
                         for c in contribuicoes(q)), 3)
        sensibilidade.append({
            "habito": campo,
            "passo": spec["passo"],
            "delta_anos_brinquedo": round(novo - ajuste, 3),
        })
    return {
        "aviso": AVISO,
        "simulacao_rotulada": True,
        "coeficientes_inventados": True,
        "recomendacao_medica": False,
        "premissas": p,
        "idade_cronologica": p["idade_cronologica"],
        "ajuste_total_anos_brinquedo": ajuste,
        "idade_simulada_brinquedo": simulada,
        "incerteza": {
            "meia_largura_anos": meia,
            "intervalo": [round(max(0.0, simulada - meia), 2),
                          round(simulada + meia, 2)],
            "leitura": (
                "intervalo propositalmente enorme: o número central não "
                "significa nada sozinho — é brinquedo, não medida"),
        },
        "contribuicoes": contribs,
        "sensibilidade": sensibilidade,
        "aneis": aneis(p, ajuste),
        "aneis_contados": int(round(p["idade_cronologica"])),
    }


def grafico_svg(premissas: dict | None = None) -> str:
    """Corte transversal da árvore centenária (determinístico).

    Anéis cheios = anos cronológicos fictícios da demo; anéis externos
    apagados = meia-largura da incerteza (o recado visual do brinquedo).
    """
    r = relogio(premissas)
    cx, cy = 300, 300
    aneis_lista = r["aneis"]
    soma = sum(a["largura_relativa"] for a in aneis_lista) or 1.0
    raio_util = 218.0
    partes = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="760" height="620" '
        'viewBox="0 0 760 620">',
        '<rect width="760" height="620" fill="#f3ead8"/>',
        f'<circle cx="{cx}" cy="{cy}" r="262" fill="#5b3a22"/>',
        f'<circle cx="{cx}" cy="{cy}" r="248" fill="#7a4e2c"/>',
        f'<circle cx="{cx}" cy="{cy}" r="236" fill="#c99a5e"/>',
    ]
    acumulado = 0.0
    raios = []
    for a in aneis_lista:
        acumulado += a["largura_relativa"]
        raios.append(raio_util * acumulado / soma)
    for i in range(len(raios) - 1, -1, -1):
        cor = "#e3c188" if i % 2 == 0 else "#d3a968"
        partes.append(
            f'<circle cx="{cx}" cy="{cy}" r="{raios[i]:.2f}" '
            f'fill="{cor}" stroke="#8a5a30" stroke-width="1"/>')
    # Anéis da incerteza: apagados, tracejados, fora da casca.
    n_inc = int(round(r["incerteza"]["meia_largura_anos"]))
    for k in range(1, n_inc + 1):
        partes.append(
            f'<circle cx="{cx}" cy="{cy}" r="{236 + k * 2}" fill="none" '
            f'stroke="#9b8a6d" stroke-width="1" stroke-dasharray="3 5" '
            f'opacity="{max(0.08, 0.55 - k * 0.03):.2f}"/>')
    partes += [
        f'<circle cx="{cx}" cy="{cy}" r="5" fill="#6b4423"/>',
        '<text x="300" y="592" text-anchor="middle" font-family="Georgia,serif" '
        f'font-size="19" fill="#4a2f18">{r["aneis_contados"]} anéis contados '
        f'(idade cronológica fictícia) · relógio de brinquedo '
        f'{r["idade_simulada_brinquedo"]:.1f} ± '
        f'{r["incerteza"]["meia_largura_anos"]:.1f} anos</text>',
        '<text x="612" y="120" font-family="Georgia,serif" font-size="15" '
        'fill="#4a2f18">anéis tracejados =</text>',
        '<text x="612" y="142" font-family="Georgia,serif" font-size="15" '
        'fill="#4a2f18">incerteza enorme</text>',
        '<text x="612" y="164" font-family="Georgia,serif" font-size="15" '
        'fill="#4a2f18">(de propósito)</text>',
        '<text x="612" y="220" font-family="Georgia,serif" font-size="14" '
        'fill="#7a2e1d">SIMULAÇÃO: coeficientes</text>',
        '<text x="612" y="240" font-family="Georgia,serif" font-size="14" '
        'fill="#7a2e1d">inventados, sem valor</text>',
        '<text x="612" y="260" font-family="Georgia,serif" font-size="14" '
        'fill="#7a2e1d">médico algum.</text>',
        "</svg>",
        "",
    ]
    return "\n".join(partes)
