"""Testes do ARA 962 — núcleo, determinismo e servidor local."""

import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from longevidade.core import (  # noqa: E402
    AVISO, HABITOS, PREMISSAS_DEMO, contribuicoes, grafico_svg, relogio,
    validar)
from longevidade.server import criar_servidor  # noqa: E402


class TestNucleo(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(relogio(), relogio(PREMISSAS_DEMO))
        self.assertEqual(relogio(), relogio())

    def test_rotulo_simulacao_e_sem_recomendacao(self):
        r = relogio()
        self.assertTrue(r["simulacao_rotulada"])
        self.assertTrue(r["coeficientes_inventados"])
        self.assertFalse(r["recomendacao_medica"])
        self.assertIn("Não é diagnóstico", r["aviso"])
        self.assertIn("inventados", AVISO)

    def test_aneis_iguais_idade_cronologica(self):
        r = relogio({"idade_cronologica": 73})
        self.assertEqual(r["aneis_contados"], 73)
        self.assertEqual(len(r["aneis"]), 73)
        self.assertEqual([a["ano"] for a in r["aneis"]],
                         list(range(1, 74)))
        self.assertTrue(all(a["largura_relativa"] > 0 for a in r["aneis"]))

    def test_referencias_neutras_ajuste_zero(self):
        p = {"idade_cronologica": 40}
        p.update({c: s["referencia"] for c, s in HABITOS.items()})
        r = relogio(p)
        self.assertEqual(r["ajuste_total_anos_brinquedo"], 0.0)
        self.assertEqual(r["idade_simulada_brinquedo"], 40.0)

    def test_incerteza_enorme_sempre(self):
        for premissas in (None, {"idade_cronologica": 20},
                          {"idade_cronologica": 90, "tabagismo_nivel": 2,
                           "sono_horas": 3}):
            r = relogio(premissas)
            self.assertGreaterEqual(r["incerteza"]["meia_largura_anos"], 14.0)
            lo, hi = r["incerteza"]["intervalo"]
            self.assertLess(lo, r["idade_simulada_brinquedo"])
            self.assertGreater(hi, r["idade_simulada_brinquedo"])
            self.assertGreater(hi - lo, 25.0)

    def test_contribuicoes_somam_ajuste_e_respeitam_teto(self):
        p = validar({"sono_horas": 12, "atividade_min_semana": 900,
                     "tabagismo_nivel": 2, "alcool_doses_semana": 40})
        contribs = contribuicoes(p)
        for c in contribs:
            self.assertLessEqual(abs(c["contribuicao_anos_brinquedo"]),
                                 HABITOS[c["habito"]]["teto"] + 1e-9)
        r = relogio(p)
        self.assertAlmostEqual(
            sum(c["contribuicao_anos_brinquedo"] for c in contribs),
            r["ajuste_total_anos_brinquedo"], places=3)

    def test_sensibilidade_um_por_habito(self):
        r = relogio()
        self.assertEqual(len(r["sensibilidade"]), len(HABITOS))
        sono = next(s for s in r["sensibilidade"]
                    if s["habito"] == "sono_horas")
        self.assertLess(sono["delta_anos_brinquedo"], 0)  # coef. inventado < 0

    def test_validacao(self):
        for ruim in ({"idade_cronologica": 0}, {"idade_cronologica": 200},
                     {"sono_horas": 99}, {"campo_x": 1},
                     {"sono_horas": "oito"}, {"sono_horas": True},
                     {"estresse_nota": float("nan")}):
            with self.assertRaises(ValueError, msg=str(ruim)):
                relogio(ruim)

    def test_grafico_deterministico_e_rotulado(self):
        svg = grafico_svg()
        self.assertEqual(svg, grafico_svg())
        self.assertIn("48 anéis contados", svg)
        self.assertIn("SIMULAÇÃO", svg)
        self.assertIn("incerteza enorme", svg)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever,
                                   daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _get(self, rota):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{rota}", timeout=5) as resp:
            return resp.status, resp.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        dados = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertEqual(dados["ok"], True)
        self.assertEqual(dados["agente"], "ara962")
        self.assertEqual(dados["porta"], 9620)

    def test_demo_e_pagina(self):
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["aneis_contados"], 48)
        _, pagina = self._get("/")
        self.assertIn("árvore centenária", pagina)
        self.assertIn("SIMULAÇÃO ROTULADA", pagina)
        self.assertIn("Não é diagnóstico", pagina)

    def test_post_relogio_e_erro(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/relogio",
            data=json.dumps({"idade_cronologica": 60}).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as resp:
            dados = json.loads(resp.read().decode())
        self.assertEqual(dados["aneis_contados"], 60)
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/relogio",
            data=b'{"sono_horas": 99}',
            headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
