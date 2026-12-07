PYTHON ?= python3

.DEFAULT_GOAL := help

PRACTICE_1_TARGETS := $(addprefix p1-,01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20 21)
PRACTICE_2_TARGETS := $(addprefix p2-,01 02 03 04 05)

.PHONY: help $(PRACTICE_1_TARGETS) $(PRACTICE_2_TARGETS) p3-calculator test

help:
	@echo "make p1-01 ... make p1-21 - задания первой практической"
	@echo "make p2-01 ... make p2-05 - задания второй практической"
	@echo "make p1-14 ARGS=report.pdf - расширение файла"
	@echo "make p3-calculator - калькулятор со всеми дополнениями"
	@echo "make p3-calculator ARGS=--no-journal - запуск без журнала CSV"
	@echo "make test - проверка ядра, модулей и приложения"
	@echo "Форматы ввода каждой программы описаны в README.md."

$(PRACTICE_1_TARGETS):
	$(PYTHON) -B practice_1/task_$(patsubst p1-%,%,$@)/main.py $(ARGS)

$(PRACTICE_2_TARGETS):
	$(PYTHON) -B practice_2/task_$(patsubst p2-%,%,$@)/main.py

p3-calculator:
	$(PYTHON) -B -m practice_3.calculator $(ARGS)

test:
	$(PYTHON) -B -m unittest discover -s practice_3/calculator -p 'test_*.py' -v
