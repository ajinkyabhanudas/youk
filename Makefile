# youk: the commands you'll actually run. `make` on its own lists them.
#
# The hunt steps take a few variables:
#   REPO    path to the checkout you're hunting (e.g. ../your-app)
#   TESTS   how to run one test file; {files} is its path
#   AGENT   how to run your coding agent on one task; {task} is the file (optional)
#   BEFORE  a date a few months back, for `make bar`
#   DIR     the working folder hunt keeps its record in (default: hunt)

DIR    ?= hunt
REPO   ?=
TESTS  ?= python -m pytest -q {files}
AGENT  ?=
SETUP  ?=
BEFORE ?=

HUNT    = cd next/hunt && python3 hunt.py --dir $(DIR)
MEASURE = cd next/hunt && python3 measure.py
BENCH   = cd next/hunt && python3 benchmark.py

.DEFAULT_GOAL := help
.PHONY: help lint test doctor hunt take again rank bar list measure raise benchmark-build benchmark eval

help:  ## list these commands
	@grep -hE '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*## "}{printf "  make %-16s %s\n", $$1, $$2}'

lint:  ## ruff over the code
	uv run ruff check next/hunt next/proof tests

test:  ## run the tests
	uv run pytest tests/

doctor:  ## preflight: make doctor REPO=../app [SETUP="..."] -- does a clean copy build and do the tests behave?
	$(HUNT) doctor --repo $(REPO) --tests "$(TESTS)" $(if $(SETUP),--setup "$(SETUP)",)

hunt:  ## start a hunt: make hunt REPO=../app [AGENT="agent --task {task}"] [SETUP="..."]
	$(HUNT) start --repo $(REPO) --tests "$(TESTS)" $(if $(AGENT),--agent "$(AGENT)",) $(if $(SETUP),--setup "$(SETUP)",)

take:  ## keep only faults whose test fails twice on a clean copy
	$(HUNT) take

again:  ## re-run on today's code and find the team's own later fix
	$(HUNT) again

rank:  ## weigh each fault, worst first (ASK=1 lets a model answer)
	$(HUNT) rank $(if $(ASK),--ask,)

bar:  ## learn the team's escalation bar: make bar REPO=../app BEFORE=2025-06-01
	$(HUNT) bar --repo $(REPO) --before $(BEFORE)

list:  ## write found.md with the bar and floor flags
	$(HUNT) list

measure:  ## score hunt against the team's own later fixes
	$(MEASURE) score --dir $(DIR) $(if $(RAISED),--raised $(RAISED),)

raise:  ## record findings as surfaced: make raise ID="aa bb" [DAY=2026-01-01]
	$(MEASURE) raise --dir $(DIR) --id $(ID) $(if $(DAY),--day $(DAY),)

benchmark-build:  ## freeze the held-out bar benchmark: make benchmark-build REPO=../app BEFORE=.. UNTIL=..
	$(BENCH) build --dir $(DIR) --repo $(REPO) --train-before $(BEFORE) --test-until $(UNTIL)

benchmark:  ## score a proposed bar against the frozen benchmark
	$(BENCH) run --dir $(DIR) $(if $(PROPOSED_MIN_ESC),--proposed-min-esc $(PROPOSED_MIN_ESC),)

eval:  ## recompute the note's field-test scores from the published marks
	cd next/eval/field && python3 score.py
