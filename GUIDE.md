# Call me maybe — self-guided worksheet

*How to use this file:* work through the parts in order. Each part has
**questions to answer in your own words** (write your answers directly in
this file — they will become your README material later), a **checkpoint**
("you know it works when..."), and **hints** that describe *what to look
into* without giving you the code. If you can't explain a checkpoint to
a peer, don't move on.

---

*Companion file:* `GUIDE_EXAMPLES.md` holds concrete commands, sample
skeletons, and pointers to where to look for each part.

---

## The big picture (read first)

Your program turns natural language into function calls:

```
"What is the sum of 2 and 3?"   →   {"prompt": "...", "name": "fn_add_numbers",
                                     "parameters": {"a": 2, "b": 3}}
```

The output must be **valid JSON, always** — but a 0.6B model only does
that ~30% of the time when simply asked. The subject's answer to that is
**constrained decoding**: you don't hope the model produces JSON, you
*prevent* it from producing anything else, token by token.

Before touching any file, answer these (they map to your README's
"Algorithm explanation" later):

- Q1. In one sentence each: token, logits, constrained decoding.
- Q2. The SDK gives you `get_logits_from_input_ids(ids)`. What exactly
  does one entry of that returned list mean?
- Q3. If at some step you set all logits to `-inf` except the token `"`
  — what happens? What will the model output, and why doesn't the model
  get a say here... and yet why does it *still* get a say?
- Q4. Write out the exact template your output must match, with one
  concrete example filled in for `Greet john`.

---

## Part 0 — Feel the model (~1-2h)

**Goal:** run the SDK in a throwaway script (not `src/` yet) and see
what logits look like.

Do:

1. Load `Small_LLM_Model` and encode the prompt `Greet`.
2. Print `len(logits)` and the top 5 (id, value) pairs.
3. Use `decode()` on those top ids to see what text each candidate is.
4. Append your favourite candidate's id to the input ids and ask for
   logits again. Repeat 5 times. Print the text as it grows.

Checkpoint:
- [ ] You can say what one forward pass gives you, and what it does NOT
  give you (no plan, no future tokens — it's one token at a time).
- [ ] You noticed the returned text tokens often have a leading space
  baked in. Where does that come from?

Q5 (answer in file): why can we ignore the last token of the logits
matrix... i.e., why do we only care about the logits produced *after*
the last input token?

> Hint if stuck: search "greedy decoding loop pytorch" — then realize
> you already have all the pieces but no `generate()`, and the SDK docs
> list exactly 4 methods you may use.

---

## Part 1 — Domesticate the vocabulary (~2-3h)

**Goal:** be able to answer, for any token id, "what real text does this
token represent?"

Open the file path from `get_path_to_vocab_file()`. Look at raw keys.

- Q6. What do `Ġ` and `Ċ` stand for? Why does vocab.json need to encode
  them that way at all?
- Q7. Are the keys of vocab.json readable text for *your* comparison
  against your template? Explain in one sentence.

Now the task: write a module (suggest: `src/vocab.py`) that

1. loads vocab.json,
2. converts each key to real text,
3. filters out unusable entries,
4. exposes lookups you'll need later: `id → text` and `text → ids`.

Checkpoint:
- [ ] `id → text` for the token containing `ĠWhat` gives ` What`.
- [ ] Keys like `<|im_end|>` and tokens containing newline/other control
  characters are gone. Name the filter rule you chose and justify it
  (what breaks if you keep them?).

Q8. Qwen uses the *same* byte↔unicode alphabet as GPT-2. Search
"GPT-2 bytes_to_unicode". What is this table's purpose, what are its
inputs/outputs, and how would you get the inverse mapping for decoding?
(You may implement it by hand — ~10 lines, zero imports. Being able to
draw the table on the board is great defense material.)

Q9 (trap check): two different ids can produce the same real text.
Why must your `text → ids` structure handle that?

- [ ] Unit-test checkpoint: assert the decoded text of a few known ids.
  Pick ids yourself from the top-logits output of Part 0.

---

## Part 2 — The masking loop, dumb version (~2-3h)

**Goal:** make the model emit a *fixed* string you choose, e.g.:

```
{"name":"
```

Do not build any state machine yet. In a loop:

1. compute logits for the current input ids;
2. compute the set of ids you allow at this step;
3. mask everything else (neg infinity) and take the argmax;
4. append the chosen id, repeat until your string is complete, stop.

- Q10. What is your "allow" rule at a step whose remaining forced text
  is, say, `"parameters\":{`? Write the rule in words, then decide: may
  a token span the end of this chunk and continue into what comes next
  (e.g. a token `,"parameters":{` + more)? What do you choose, and what
  does each choice cost you?
- Q11. What guarantee do you have that the "allow" set is never empty?
  Think: what does a byte-level BPE vocab always contain?

Checkpoint:
- [ ] Your scratch program prints your forced string, and if you print
  per-step results you see the model "choosing" among allowed prefixes.
- [ ] If you deliberately corrupt the allow rule (e.g. allow only
  2-char prefixes), you get an exception or empty argmax — which means
  you now know where your error handling must be.

Q12. Where should the loop *stop* in the full project — at a special
EOS token, or somewhere else? Which one makes your output
deterministically complete, and why is the other one fragile?

---

## Part 3 — Template state machine (~4-6h, core of the project)

**Goal:** a class that knows where we are in the output template and can
answer two questions at any step:

- "which token ids are legal now?", and
- "apply this token id" — advancing its internal state.

Suggested API shape (rename freely): `allowed_ids() -> set[int]`,
`consume(id)`, `is_complete() -> bool`.

Build the states **one at a time**, testing each without the model
(fake/constrained logits in a test are enough):

1. Forced-literal state (from Part 2, now as a reusable phase).
2. Function-name phase: model may continue along the *prefix tree* of
   the real function names from `functions_definition.json`, and close
   with `"`.
3. Parameters phase: for each parameter in definition order, force the
   literal `"<param>":`, then hand over to a value phase, then either
   `,` + next param or `}}`.
4. Value phases (see Part 4).

Questions to settle in writing **before** coding this part:

- Q13. The model writes the name `fn_add` — but `fn_add_numbers` also
  starts with that. When is closing the name with `"` allowed? What
  does that resolve?
- Q14. How does the model "choose" between two available functions?
  Trace one concrete step for `Greet john` vs `What is the sum of 2 and
  3?`: which tokens compete in your allowed set, and who decides?
- Q15. What is your source of truth for the final result: parsing the
  generated string (e.g. with `json.loads`) or the state machine's own
  records of what it consumed? Write one argument for each, then pick
  one. (Heads-up for Part 4: there is a *string* case where parsing the
  generated text can be *invalid* JSON on purpose — you'll see why.)

Checkpoint:
- [ ] A test that, given a fixed prompt's logits (can be synthetic),
  walks your machine and yields exactly one call for `Greet john`.
- [ ] Another test that the machine *refuses* a token that would break
  the template (e.g. feed it an id whose text is `oops`) — what should
  happen? Decide: exception, or "such ids are simply never in the
  allowed set"?

---

## Part 4 — Typed values (~2-4h)

Each value type is its own free-choice phase.

- Q16. `number`: after emitting `2`, is the value finished? Why is `2`
  alone *and* `26` a continuation both legal right now? Define (with
  regexes in words or symbols) when a "number-composing" token is
  allowed, and when the *follow-up structure* (`,` or `}`) becomes
  allowed.
- Q17. `string`: any text is possible, so what is your allow rule?
  Name at least two characters you must ban inside string content and
  why. Then the trap: a user asks for a regex substitution and the
  value should be something like `\d+`. Trace what your rule does to
  the backslash, and what `json.loads` would do to the generated
  string. Does this settle Q15 or force a more careful design?
- Q18. `boolean`: how do you reuse your "choices" mechanism from names?
- Q19. Empty string: your rules make `"name":""` reachable. Should you
  forbid it, and is there any prompt where the *correct* value is the
  empty string? (The subject explicitly mentions empty strings as an
  edge case to test.)

Checkpoint:
- [ ] For one prompt from the test file, print the per-step allowed
  *texts* during a number phase — you should see digits, then the
  terminator appear once the number is complete.
- [ ] The final `}}` completes the state machine with no special token
  involved.

---

## Part 5 — Making it a program (~2-3h)

**Goal:** the exact CLI from the subject:

```
uv run python -m src [--functions_definition <file>] [--input <file>]
[--output <file>]
```

Checklist (all subject requirements — verify each against Chapter 4/5):

- [ ] argparse with the three flags, defaults to `data/input/…` files
  and `data/output/function_calling_results.json`.
- [ ] Input files are validated with pydantic models — *all* classes in
  the project use pydantic where validation happens.
- [ ] Every failure mode of the inputs produces a clean message and a
  non-crash exit. Enumerate in `src/parsing.py` tests at least:
  missing file, unreadable file, syntax-broken JSON, wrong schema,
  empty function list, duplicate function names.
- [ ] Per-prompt resilience: one prompt failing (e.g. generation error)
  must not stop the whole run — decide between "skip with a message"
  and "abort"; justify your choice in README.
- [ ] Output written as JSON, created in a directory that may not exist
  yet.
- [ ] `--functions_definition` is required per the subject usage line
  — is it optional or mandatory in your CLI? Check the usage text.

Q20. What progress information do you print while 11 prompts process
for minutes? Design something you could read while distracted.

---

## Part 6 — Test before the peer does (~2-4h)

The reviewer may swap in *different* function definitions and prompts,
possibly invalid ones. Your defense checklist:

- [ ] Run with a functions definition you invent (different names, a
  boolean parameter, a function with zero parameters, a function with
  4+ parameters). Zero-parameter functions: what does the template look
  like — `,"parameters":{}}`? Did you handle it?
- [ ] Prompts with: empty string answers, huge numbers, floats
  (`3.14`), negative numbers, special characters and `"` inside a
  desired string, ambiguous prompts where two functions could fit.
- [ ] `make lint` green, and ideally `mypy --strict` (your Makefile
  already has `lint-strict`).
- [ ] Timing of the full test file — subject budget is 5 minutes;
  measure, don't guess. If slow, profile whether it's the model calls
  or your per-step allow-set computation.

Q21. What are your three likeliest accuracy weaknesses (not JSON
validity — that's solved by construction)? E.g. model picks the wrong
function, or a wrong string value. For each, name one cheap mitigation.

---

## Part 7 — README (the graded document)

Write these sections *from this worksheet's Q-answers*, in your own
words:

- Description, Instructions (install/run/usage)
- **Algorithm explanation** — your constrained decoding state machine:
  the template, phases, allow rules, stopping condition
- Design decisions — e.g. spanning tokens policy, source of truth for
  results, per-prompt failure policy
- Performance analysis — tokens/step cost, timing, accuracy numbers
- Challenges faced — the `Ġ`/`Ċ` alphabet is a guaranteed story
- Testing strategy — your invented function sets, edge cases
- Example usage — real console session

Also required (Ch. 6): first line italic with your login(s), a
**Resources** section that includes *how AI was used, for which tasks*
— keep honest notes now, you'll thank yourself at defense.

---

## Suggested order & commits

| # | Part | commit message idea |
|---|------|---------------------|
| 1 | Part 0 scratch exploration | `explore: logits and token loop` |
| 2 | Part 1 vocab module + tests | `vocab: byte-alphabet decoding and lookups` |
| 3 | Part 2 forced-literal loop | `decoding: masked generation loop` |
| 4 | Parts 3+4 state machine + tests | `decoding: template state machine` |
| 5 | Part 5 CLI + validation | `cli: argparse, parsing, error handling` |
| 6 | Part 6 hardening | `tests: edge cases, lint` |
| 7 | Part 7 README | `docs: readme` |

Do not let total runtime exceed ~30 min per prompt before optimizing;
the budget for *all* prompts is 5 minutes on standard hardware — your
machine is faster than the eval machine only in good luck, so measure
on the Mac and leave margin.

## Rules of engagement with AI (for your own defense)

- Use AI to explain concepts (what is BPE, why -inf masking), to review
  *your* code after you wrote it, and to brainstorm test cases.
- Never paste a solution state machine you can't re-derive on the
  whiteboard: the review can ask you to modify it live.
- Keep a log of what AI was used for — it belongs in README/Resources.
