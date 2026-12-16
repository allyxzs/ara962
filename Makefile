.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara962 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara962 demo

grafico:
	./bin/ara962 grafico assets/grafico.svg

serve:
	./bin/ara962 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara962 grafico /tmp/ara962-grafico-check.svg
	diff assets/grafico.svg /tmp/ara962-grafico-check.svg
	./bin/ara962 demo > /dev/null
	./bin/ara962 relogio exemplo/cenario.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
