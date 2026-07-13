install: venv
venv:
	bash setup.sh
run: venv pageserver/pageserver.py
	. venv/bin/activate && python3 pageserver/pageserver.py || true

test: venv
	. venv/bin/activate && \
	pytest --log-cli-level=DEBUG -vs test || \
	pytest --xkill

clean:
	. venv/bin/activate && pytest --xkill
	rm -f *.pyc
	rm -rf __pycache__
veryclean:
	make clean
	rm -rf pageserver/credentials.ini
	rm -rf venv

.PHONEY: start stop run test clean veryclean