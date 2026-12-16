"""CLI do ARA 962: demo, relogio, grafico, serve."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import AVISO, HABITOS, PREMISSAS_DEMO, grafico_svg, relogio
from .server import PORTA_PADRAO, servir


def imprimir_resultado(r: dict) -> None:
    print("ARA 962 — Longevidade (árvore centenária)")
    print(AVISO)
    print()
    print(f"idade_cronologica_ficticia: {r['idade_cronologica']:g} anos "
          f"({r['aneis_contados']} anéis contados)")
    print("contribuicoes_ficticias (anos de brinquedo, coeficientes inventados):")
    for c in r["contribuicoes"]:
        sinal = "+" if c["contribuicao_anos_brinquedo"] >= 0 else ""
        teto = " [teto]" if c["atingiu_teto"] else ""
        print(f"  {c['habito']}: valor={c['valor']:g} "
              f"ref={c['referencia_neutra']:g} "
              f"coef_inventado={c['coeficiente_inventado']:g} "
              f"-> {sinal}{c['contribuicao_anos_brinquedo']:.2f}{teto}")
    inc = r["incerteza"]
    print(f"ajuste_total_anos_brinquedo: {r['ajuste_total_anos_brinquedo']:+.2f}")
    print(f"idade_simulada_brinquedo: {r['idade_simulada_brinquedo']:.2f}")
    print(f"incerteza_meia_largura_anos: ±{inc['meia_largura_anos']:.2f} "
          f"(enorme de propósito)")
    print(f"intervalo_brinquedo: [{inc['intervalo'][0]:.2f}, "
          f"{inc['intervalo'][1]:.2f}]")
    print()
    print("sensibilidade do brinquedo (+1 passo em cada hábito):")
    for s in r["sensibilidade"]:
        print(f"  {s['habito']}: delta {s['delta_anos_brinquedo']:+.3f} "
              f"anos de brinquedo")
    print()
    print("Isto NÃO é recomendação médica nem estimativa de vida longa.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ara962",
        description=(
            "ARA 962 — Longevidade (árvore centenária). Relógio de "
            "envelhecimento SIMULADO com coeficientes inventados: "
            "sem diagnóstico, sem recomendação médica, sem rede."))
    parser.add_argument("--version", action="version",
                        version=f"ara962 {__version__}")
    sub = parser.add_subparsers(dest="comando")
    sub.add_parser("demo", help="pessoa fictícia da demo (48 anéis)")

    p_rel = sub.add_parser(
        "relogio", help="relógio de brinquedo a partir de JSON e/ou flags")
    p_rel.add_argument("arquivo", nargs="?",
                       help="JSON de premissas (veja exemplo/cenario.json)")
    p_rel.add_argument("--idade-cronologica", type=float, default=None)
    for campo in HABITOS:
        p_rel.add_argument(f"--{campo.replace('_', '-')}",
                           type=float, default=None)

    p_graf = sub.add_parser("grafico", help="corte da árvore em SVG (demo)")
    p_graf.add_argument("arquivo", nargs="?",
                        help="arquivo de saída (padrão: stdout)")

    p_serve = sub.add_parser(
        "serve", help=f"árvore web em 127.0.0.1:{PORTA_PADRAO}")
    p_serve.add_argument("--porta", type=int, default=PORTA_PADRAO)

    args = parser.parse_args(argv)
    try:
        if args.comando is None:
            parser.print_help()
            return 0
        if args.comando == "demo":
            imprimir_resultado(relogio(PREMISSAS_DEMO))
        elif args.comando == "relogio":
            premissas: dict = {}
            if args.arquivo:
                with open(args.arquivo, encoding="utf-8") as f:
                    premissas = json.load(f)
                if not isinstance(premissas, dict):
                    raise ValueError("arquivo precisa conter um objeto JSON")
            for campo in PREMISSAS_DEMO:
                valor = getattr(args, campo)
                if valor is not None:
                    premissas[campo] = valor
            imprimir_resultado(relogio(premissas))
        elif args.comando == "grafico":
            svg = grafico_svg()
            if args.arquivo:
                with open(args.arquivo, "w", encoding="utf-8") as f:
                    f.write(svg)
            else:
                sys.stdout.write(svg)
        elif args.comando == "serve":
            servir(args.porta)
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
