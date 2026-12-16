# ARA 962 — Longevidade 🌳

![demo](assets/demo.gif)

![logo](assets/logo.svg)

**A árvore centenária: cada anel, um ano contado — e um relógio de
envelhecimento de brinquedo, rotulado como brinquedo.**

> ⚠️ **RESSALVA DE SAÚDE (leia antes de qualquer número):** isto é uma
> **simulação com coeficientes inventados**, sem base científica. Não é
> diagnóstico, não é recomendação médica, não mede idade biológica, não
> estima expectativa de vida e não substitui profissional de saúde.
> Ciência do envelhecimento de verdade envolve genética, ambiente,
> história clínica e muito mais do que um formulário de hábitos
> fictícios. O intervalo de incerteza aqui é **enorme de propósito**
> (no mínimo ±14 anos) para deixar cristalino que o número central não
> significa nada sozinho.

## O que faz

Um agente local e privado da família **9xx Inteligência & Pesquisa**
para conversar sobre longevidade e ciência do envelhecimento sem cair
em promessa milagrosa:

- **Relógio simulado e rotulado**: idade cronológica + contribuições
  fictícias de 7 hábitos (sono, atividade física, tabagismo, álcool,
  alimentação, convívio social, estresse), cada uma com coeficiente
  **inventado**, referência neutra e teto — tudo listado e auditável
  no código (`src/longevidade/core.py`).
- **Incerteza enorme explicitada**: meia-largura mínima de ±14 anos,
  crescendo com o tamanho do ajuste; na interface, ela vira anéis
  tracejados apagados além da casca da árvore.
- **Sensibilidade do brinquedo**: quanto o número fictício mexeria ao
  variar um passo em cada hábito (continua sendo brinquedo).
- **Anéis de crescimento contados**: um anel por ano cronológico,
  desenhados deterministicamente no corte transversal do tronco.

Sem recomendação médica em nenhum lugar: nem CLI, nem interface, nem
API sugerem o que você deve fazer com a sua saúde.

## Exemplo conferido (demo determinística, pessoa fictícia de 48 anos)

```text
$ ./bin/ara962 demo
ARA 962 — Longevidade (árvore centenária)
SIMULAÇÃO ROTULADA — coeficientes de brinquedo inventados, sem base científica. Não é diagnóstico, não é recomendação médica, não mede idade biológica nem expectativa de vida. Para saúde de verdade, procure um profissional de saúde.

idade_cronologica_ficticia: 48 anos (48 anéis contados)
contribuicoes_ficticias (anos de brinquedo, coeficientes inventados):
  sono_horas: valor=6.5 ref=7.5 coef_inventado=-0.9 -> +0.90
  atividade_min_semana: valor=90 ref=150 coef_inventado=-0.006 -> +0.36
  tabagismo_nivel: valor=1 ref=0 coef_inventado=2.8 -> +2.80
  alcool_doses_semana: valor=5 ref=2 coef_inventado=0.22 -> +0.66
  alimentacao_nota: valor=6 ref=5 coef_inventado=-0.45 -> -0.45
  convivio_nota: valor=7 ref=5 coef_inventado=-0.35 -> -0.70
  estresse_nota: valor=6 ref=5 coef_inventado=0.4 -> +0.40
ajuste_total_anos_brinquedo: +3.97
idade_simulada_brinquedo: 51.97
incerteza_meia_largura_anos: ±16.38 (enorme de propósito)
intervalo_brinquedo: [35.59, 68.35]
```

Ou seja: "51,97" com intervalo de 35,6 a 68,4 — o recado é justamente
que um número desses, sem ciência por trás, não vale nada.

![print da interface](assets/print.png)

![gráfico gerado pelo próprio código](assets/grafico.svg)

## Como rodar

Só Python 3 (biblioteca padrão, zero dependências):

```sh
./bin/ara962 demo                              # pessoa fictícia da demo
./bin/ara962 relogio exemplo/cenario.json      # premissas de um JSON
./bin/ara962 relogio --idade-cronologica 60 --sono-horas 8
./bin/ara962 grafico assets/grafico.svg        # corte da árvore em SVG
./bin/ara962 serve                             # http://127.0.0.1:9620
./bin/ara962 --version
make check                                     # testes + gráfico byte a byte
```

A página web é o corte transversal da árvore centenária: casca rugosa,
anéis contados um a um, rachadura do centro à casca e os anéis
tracejados da incerteza; os hábitos fictícios ficam numa placa de
madeira pregada ao lado.

## API local (só 127.0.0.1:9620)

| Rota | Descrição |
|---|---|
| `GET /api/health` | `{"ok": true, "agente": "ara962", "porta": 9620, ...}` |
| `GET /api/demo` | relógio de brinquedo da pessoa fictícia (JSON completo) |
| `POST /api/relogio` | corpo JSON com premissas → contribuições, incerteza, sensibilidade e anéis |

Toda resposta carrega `simulacao_rotulada: true`,
`coeficientes_inventados: true`, `recomendacao_medica: false` e o
aviso de saúde por extenso.

## Testes

```sh
make test    # unittest: núcleo, determinismo, incerteza, servidor
make check   # + grafico.svg byte a byte + demo + exemplo
```

## Privacidade

Local e privado: servidor só em `127.0.0.1:9620`, sem rede externa,
sem CDN, sem telemetria. Nenhum dado de saúde (nem fictício) sai da
sua máquina. Não informe dados reais esperando uma avaliação — não há
avaliação nenhuma aqui, só um brinquedo rotulado.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
