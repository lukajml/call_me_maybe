# Call me maybe — worked examples & where to look

*A companion to GUIDE.md: for each part, the concrete commands, sample
scripts, search terms and reference locations to work with. Snippets are
skeletons — the interesting design work is deliberately left as TODO.*

Keep exploratory scripts in a `scratch/` directory and add it to
`.gitignore` (it is not part of the submission). Run everything with
`uv run python scratch/<script>.py` so your venv is used.

---

## Part 0 — Feel the model

First launch downloads the model (~1.2 GB, once) into:

```
~/.cache/huggingface/hub/models--Qwen--Qwen3-0.6B/
```

Skeleton for `scratch/explore_01.py` — four lines to fill in:

```python
from llm_sdk import Small_LLM_Model

model = Small_LLM_Model()          # auto-selects mps on this Mac
ids = model.encode("Greet")        # tensor shape (1, n)
logits = model.get_logits_from_input_ids(ids[0].tolist())
# TODO print: len(logits)  -> should be the full vocab size (~151k).
# TODO with numpy: ids of the 5 highest logit values, their values,
#      and model.decode([id]) for each — see what they read as.
```

Useful numpy one-liners for inspection (figure out *why* each does its
job):

```python
import numpy as np
order = np.argsort(logits)[::-1]      # ids ranked best-first
top = order[:5]
```

To read one candidate back, `decode` accepts a list of ids: try
`model.decode([int(top[0])])` and compare with `model.decode(ids[:])`.

Then grow the sequence in a loop: append the argmax id, recompute
logits, 5 times, printing `model.decode(ids)` each round — you should
watch a completion being built one token at a time.

Where to look in the SDK (`llm_sdk/llm_sdk/__init__.py` — allowed to
read, it is the public wrapper): `encode` returns ids with
`add_special_tokens=False`, `get_logits_from_input_ids` returns the
logits of the *last* position only, i.e. the next-token scores.

---

## Part 1 — Domesticate the vocabulary

Once the model is downloaded, inspect the vocab file directly:

```bash
ls ~/.cache/huggingface/hub/models--Qwen--Qwen3-0.6B/snapshots/*/
head -c 300 ~/.cache/huggingface/hub/models--Qwen--Qwen3-0.6B/snapshots/*/vocab.json
```

Or from a script: `print(model.get_path_to_vocab_file())`.

What you are looking at: a JSON object `{"<token string>": <id>, ...}`
where keys are written in the **GPT-2 byte-to-unicode alphabet**. Spot
check with keys such as:

| raw key in vocab.json | real text |
|---|---|
| `Ġ` | ` ` (single space) |
| `Ċ` | `\n` |
| `ĠWhat` | ` What` |
| `Hello` | `Hello` |

Search terms / references:

- `GPT-2 bytes_to_unicode` — canonical source is `src/encoder.py` of the
  `openai/gpt-2` repository on GitHub; the table is ~15 lines, pure
  Python, no imports. Write it yourself; drawing it on the board is an
  excellent defense answer.
- Rebuild the printable range yourself and note the two families: bytes
  that are directly printable map to themselves, the others map to
  `chr(256 + n)`. For *decoding* a key you need the inverse map
  (char → byte).

Skeleton for `scratch/explore_02.py`:

```python
import json
path = "<use model.get_path_to_vocab_file()>"
raw = json.load(open(path))
# TODO print 20 random keys and len(raw) (~151k).
# TODO for one known key with a Ġ inside, decode char-by-char with the
#      inverse table and print the real text.

def _is_usable(text: str) -> bool:
    """TODO: define your filter. Things to test against:"""
    # - empty text?
    # - contains '\n', '\r', '\t' or ord(c) < 32?
    # - special-token brackets '<|'?
    ...
```

Build two lookups and think about *how* (Q9: can two ids share a text?):

- `id_to_text: dict[int, str]`
- `text_to_ids: dict[str, list[int]]`

---

## Part 2 — The masking loop, dumb version

The core pattern of the whole project, reduced to its minimum:

```python
import numpy as np

allowed = {...}                      # set[int] — YOUR rule decides
arr = np.asarray(logits)
mask = np.full(arr.shape, -np.inf)
mask[list(allowed)] = arr[list(allowed)]
best = int(np.argmax(mask))          # always a legal token
```

For the fixed-string experiment the *rule* is: a token is allowed if
its real text exactly extends the remaining forced string. Sketch of
the loop logic in words, one step at a time:

1. `remaining = '{"name":"'`
2. compute logits, allow the ids of every token whose text is a prefix
   of `remaining` — look each prefix up in `text_to_ids`
3. argmax → append id, chop the token's text off `remaining`
4. stop when `remaining` is empty, print what you generated

Two experiments worth running (each teaches something you'll cite in
the README):

- Make the loop print the candidate texts at the step where the model
  must emit `{`. You will see several ids compete (`{`, `{"`, maybe
  `{"n`); argmax decides. That is constrained decoding choosing
  *syntax* while leaving *content* to the model.
- Deliberately break the rule once (allow only single-char tokens) and
  note the behavior: the output is still correct, just slower/less
  natural-looking. Good "design decisions" footnote.

Where to find things: `text_to_ids` lookups never return an empty set
for single characters *because* byte-level BPE keeps one token per
byte (see Q11 / the tokenizer article under "BPE, byte-level" — Karpa-
thy's *minbpe* repo is a readable reference for why).

---

## Part 3 — Template state machine

Draw the state diagram on paper first — this is the deliverable you
defend:

```
START
  └─ force '{"name":"'
      └─ NAME (free choice along prefixes of real function names, close '"')
          └─ force ',"parameters":{'
              └─ per parameter: force '"<param>":'
                  └─ VALUE (typed, Part 4)
                      ├─ more params? force ',' → next '"<param>":'
                      └─ last? force '}}' → DONE
```

Testing **without the model** is your main tool here. A unit harness
doesn't need logits at all — it can drive the machine with fabricated
choices. Skeleton for `scratch/test_machine.py` (or a `tests/` folder):

```python
from src.<your module> import <YourStateMachine>

# fake vocab table for tests: build a tiny dict[str, list[int]]
#   {"{" : [1], "\"" : [2], "fn" : [3], ...}

def test_name_choice():
    m = MyMachine(functions, fake_vocab)
    walk(m, ['{', '"', '"...', 'fn_greet', '"', ...])   # ids you control
    assert m.is_complete()
```

If you want real pytest: `uv add --dev pytest`, files in `tests/`,
run `uv run pytest`. Also worth wiring a `make test` target in the
Makefile (not required by the subject, saves typing).

Debugging technique that pays off: a `debug` hook printing, per step,
`state → allowed texts (top 10 by logit) → chosen`. Run it on 2–3
prompts only, read the traces, fix, rerun.

---

## Part 4 — Typed values

References to read before coding:

- JSON number grammar: the "number" sidebar on json.org — note it
  disallows a lone leading `-`, `.5`, and that your "is this number
  finished?" question is exactly the difference between the grammar's
  *partial* and *complete* forms.
- For `\d` inside regex string values: think through Q17 with an
  actual trace. Print what the machine generates for
  `Replace all numbers in "Hello 34 I'm 233 years old" with NUMBERS` —
  the desired `regex` parameter contains a backslash. Decide *first*,
  document in README (Design decisions).

Test-file prompts that exercise each type live in
`data/input/function_calling_tests.json`; map each of its 11 prompts
to the phases it should hit as a checklist.

Edge-case files to invent in `scratch/` (load them with
`--functions_definition` / `--input`):

- a function with a `boolean` parameter,
- a function with **zero** parameters, one with **four+**,
- two functions whose names share a long prefix (stress-tests the
  name/closing-quote ambiguity),
- a prompt designed to give an empty string answer.

---

## Part 5 — Making it a program

Boilerplate pointers (adapt, don't paste):

- argparse: `sub`-less CLI, three `--`-flags with defaults — see the
  stdlib tutorial argparse section ("how-to argparse"). The usage line
  in the subject (4.3.2) is the spec: check whether
  `--functions_definition` is required there.
- pydantic v2: models with `Literal` types and `RootModel` for
  "JSON document is an array" files (docs: "Models", "RootModel");
  note `pyproject.toml` already enables the pydantic mypy plugin.
- Error-handling shape that survives review questions about crashes:

```python
try:
    functions = load_functions_definition(args.functions_definition)
except InputFileError as exc:
    print(f"Error: {exc}")          # clean message, non-zero exit
    raise SystemExit(1)
```

- Read the SDK's model-construction cost: instantiate it **once** per
  run, not per prompt (Part 5 checklist).
- Timing: `python -m cProfile -s cumulative uv run ...`? — simpler:
  time.perf_counter around per-prompt generation and print a total at
  the end; the 5-minute budget is measured against the whole file.

---

## Part 6 — Testing & hardening

- `make lint` after every milestone, not at the end; flake8 default
  line length is 79 — run `flake8 <file>` on the file you are editing.
- mypy: try `make lint-strict` early; converting your own annotations
  is far easier in small modules. `--warn-return-any` complains about
  SDK calls — document any `# type: ignore[code]` you keep (subject
  has `--warn-unused-ignores`, so unused ones fail).
- Manual failure drills (run each, expect clean message, no traceback):

```bash
uv run python -m src --input does_not_exist.json
echo 'broken' > scratch/bad.json && uv run python -m src --input scratch/bad.json
uv run python -m src --input <(echo '[]')        # empty prompt list
```

- Timing run for the 5-min budget:

```bash
time uv run python -m src
```

---

## Part 7 — README

- Sources for the Resources section while you work (collect links as
  you go, they double as defense material):
  - GPT-2 encoder (`openai/gpt-2` → `src/encoder.py`) — byte alphabet
  - Karpathy's **minbpe** — why byte-level BPE has every byte as token
  - HF tokenizer docs — `Ġ`/`Ċ` explanation
  - json.org — the number/string grammar your mask enforces
  - The constrained-decoding overview articles (search: "guided
    generation", "grammar-constrained decoding", e.g. the outlines
    blog posts and the XGrammar paper — reading only, their tools are
    banned)
- The AI-usage disclosure: keep a running list — what you asked AI,
  what you changed/verified as a result. Honest list > impressive list.
