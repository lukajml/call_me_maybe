# School Version

# VENV_PATH = /goinfre/lulauren/venv
# 
# VENV = VIRTUAL_ENV=$(VENV_PATH) UV_PROJECT_ENVIRONMENT=$(VENV_PATH)
# 
# all: install run
# 
# re : fclean all
# 
# install:
# 	$(VENV) uv sync
# 
# moulinette:
# 	@$(VENV) uv run python -m moulinette prepare_exercises --set=private
# 
# moulinette2:
# 	@$(VENV) uv run python -m src
# 	
# moulinette3:
# 	clear
# 	@$(VENV) uv run python -m moulinette grade_student_answers --set private --student_answer_path data/output/function_calling_results.json
# 
# run:
# 	@$(VENV) uv run python -m src \
# 	--functions_definition data/input/functions_definition.json \
# 	--input data/input/function_calling_tests.json \
# 	--output data/output/function_calling_results.json
# 
# debug:
# 	@$(VENV) uv run python -m pdb -m src \
# 	--functions_definition data/input/functions_definition.json \
# 	--input data/input/function_calling_tests.json \
# 	--output data/output/function_calling_results.json
# 
# clean:
# 	find . -name '__pycache__' -exec rm -rf {} +
# 	find . -name '.mypy_cache' -exec rm -rf {} +
# 	find . -name '.ruff_cache' -exec rm -rf {} +
# 
# fclean: clean
# 	rm -r $(VENV_PATH)
# 	rm -r data/output
# 
# lint:
# 	@source $(VENV_PATH)/bin/activate \
# 	&& flake8 . --extend-exclude .venv,llm_sdk,data \
# 	&& mypy . --warn-return-any --warn-unused-ignores \
# 		--ignore-missing-imports --disallow-untyped-defs \
# 		--check-untyped-defs --exclude .venv
# 
# lint-strict:
# 	@source $(VENV_PATH)/bin/activate \
# 	&& flake8 . --extend-exclude .venv,llm_sdk,data \
# 	&& mypy . --strict --extend-exclude .venv,llm_sdk,data

# Home Version

all: install run

re : fclean all

install:
	uv sync

run:
	clear
	uv run python -m src \
	--functions_definition data/input/functions_definition.json \
	--input data/input/function_calling_tests.json \
	--output data/output/function_calling_results.json

debug:
	uv run python -m pdb -m src \
	--functions_definition data/input/functions_definition.json \
	--input data/input/function_calling_tests.json \
	--output data/output/function_calling_results.json

clean:
	find . -name '__pycache__' -exec rm -rf {} +
	find . -name '.mypy_cache' -exec rm -rf {} +
	find . -name '.ruff_cache' -exec rm -rf {} +

fclean: clean
	rm -rf .venv
	rm -rf data/output

lint:
	uv run flake8 . --extend-exclude .venv,llm_sdk,data
	uv run mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs

lint-strict:
	uv run flake8 . --extend-exclude .venv,llm_sdk,data
	uv run mypy . --strict


.PHONY: all re install run debug clean fclean lint lint-strict moulinette moulinette2 moulinette3