export FLASK_APP=app/app.py
export PYTHONPATH=app/
VENV_NAME=.venv
VENV_PYTHON = $(VENV_NAME)/bin/python3 -m
ECHO = echo

run: install
	$(VENV_PYTHON) flask run

install:
	@if [ -d $(VENV_NAME) ]; then \
		$(ECHO) "Installation déjà complète..."; \
	else \
		python3 -m venv $(VENV_NAME); \
		$(VENV_PYTHON) pip install -r requirements.txt; \
	fi

setup_db: install	
	$(VENV_PYTHON) app.database.setup.insertion_base_de_donnees

clean:
	rm -rf $(VENV_NAME)
