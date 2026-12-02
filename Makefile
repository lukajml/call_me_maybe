# School Version

# VENV_PATH = /goinfre/lulauren/venv
# 
# install:
# 	VIRTUAL_ENV=$(VENV_PATH) \
# 	UV_PROJECT_ENVIRONMENT=$(VENV_PATH) uv sync
# 
# run:
# 	VIRTUAL_ENV=$(VENV_PATH) \
# 	UV_PROJECT_ENVIRONMENT=$(VENV_PATH) uv run python -m src
# 
# debug:
# 	VIRTUAL_ENV=$(VENV_PATH) \
# 	UV_PROJECT_ENVIRONMENT=$(VENV_PATH) uv run python -m pdb -m src
# 
# clean:
# 	find . -name '__pycache__' -exec rm -rf {} +
# 	find . -name '.mypy_cache' -exec rm -rf {} +
# 
# fclean:
# 	rm -r $(VENV_PATH)
# 
# lint:
# 	VIRTUAL_ENV=$(VENV_PATH) \
# 	UV_PROJECT_ENVIRONMENT=$(VENV_PATH) uv run flake8 . --extend-exclude .venv,llm_sdk,data
# 	VIRTUAL_ENV=$(VENV_PATH) \
# 	UV_PROJECT_ENVIRONMENT=$(VENV_PATH) uv run mypy . --warn-return-any --warn-unused-ignores \
# 		--ignore-missing-imports --disallow-untyped-defs \
# 		--check-untyped-defs --exclude .venv
# 
# lint-strict:
# 	VIRTUAL_ENV=$(VENV_PATH) \
# 	UV_PROJECT_ENVIRONMENT=$(VENV_PATH) uv run flake8 . --extend-exclude .venv,llm_sdk,data
# 	VIRTUAL_ENV=$(VENV_PATH) \
# 	UV_PROJECT_ENVIRONMENT=$(VENV_PATH) uv run mypy . --strict --extend-exclude .venv,llm_sdk,data

.PHONY: install run debug clean fclean lint lint-strict


# Home Version

install:
	uv sync

run:
	uv run python -m src

debug:
	uv run python -m pdb -m src

clean:
	find . -name '__pycache__' -exec rm -rf {} +
	find . -name '.mypy_cache' -exec rm -rf {} +

fclean:
	rm -r .venv

lint:
	uv run flake8 . --extend-exclude .venv,llm_sdk,data
	uv run mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs --exclude .venv

lint-strict:
	uv run flake8 . --extend-exclude .venv,llm_sdk,data
	uv run mypy . --strict --extend-exclude .venv,llm_sdk,data

