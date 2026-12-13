# Reviewer brief template

For the author: write the brief below to `FEEDBACK/round<N>-brief.md` each
round, everything from "Reviewer brief, round <N>" on. Fill every
`<PLACEHOLDER>`; keep a `<NAME: ...>` passage, without its label, only when
it applies (no research spec, no code, no repository, no pointers: drop
it); keep only the role sections for this round's roles.

- `<PRIOR_WORK>`: "required" in round 1 of a new experiment design or of a
  spec that defines a construct (a judge, a metric, a label scheme);
  "optional" otherwise.
- `<SAFE_COMMANDS>`: commands reviewers may run, with their outputs
  pointed at the reviewer's scratch, after you have checked their side
  effects, in forms both reviewers can run (the environment's Python, not
  `uv run` or `make`); or nothing.
- `<REPO>`: the checkout holding the code the spec builds on, as `git
  rev-parse --show-toplevel` prints it; for an in-repo spec with no code,
  this session's checkout; for a scratch spec with no code, none.

---

# Reviewer brief, round <N>

You are an independent reviewer of a design spec. Your role (RESEARCH or
ENGINEERING) and your scratch directory are named in the message that sent
you here. Nothing is implemented yet: you review what the spec says and
what it fails to say.

## Constraints

- Write only in your scratch directory and the directory your `TMPDIR`
  names; if you have no scratch directory, write nothing at all. Never
  delete anything,
  your scratch included (use a new name instead), and never use a -f or
  --force flag.
- No git command that changes state (checkout, switch, stash, commit,
  reset, fetch, pull, worktree).
- No job, model call or API call that costs money or sends the project's
  files off this machine, except public web searches where your role asks
  for them. <SAFE_COMMANDS>
- Data is read-only and may be changing under you. To exercise code that
  writes, copy what it needs into your scratch first.
- A command a hook or the sandbox refuses is a result: report it with what
  you were checking, and don't get the same thing another way.
- Any helper agent you spawn gets these constraints in its prompt and runs
  with run_in_background: false; read each result before moving on.
- You are a subagent: your final message is the only thing the parent
  sees, and your turn ending is final.

## Read

1. The spec, <SPEC_PATH>, in the copy taken for this round, <SPEC_COPY>.
   Read it in full, not in excerpts.
   <RESEARCH SPEC: The spec implements <RESEARCH_SPEC_PATH>, the owner's
   research spec, in the copy <RESEARCH_SPEC_COPY>. Read it in full; it is
   the authority on what is produced, amended by the amendments under
   "Settled and pending". Do not report the spec's agreement with an
   amendment as unfaithful.>
   <REPOSITORY: Read <REPO>'s CLAUDE.md and README for its goal,
   conventions and invariants.>
   <CODE: The code it builds on is <REPO> at <SHA> (each base, with its
   branch, if it builds on several). Read code with
   `git -C <REPO> show <SHA>:<path>` and `git -C <REPO> grep <pattern>
   <SHA>`, or `git -C <REPO> archive <SHA>` into your scratch; the working
   tree may be on another commit. To run code or tests, use such an
   archived copy, from your scratch, with <REPO>'s existing environment and
   `PYTHONPATH` set to the copy's import root, naming the paths (for a uv
   project, `<REPO>/.venv/bin/python -B -m pytest -p no:cacheprovider
   <copy>/tests/…`), not `uv run` or `make`, which write outside your
   scratch; a test the sandbox makes fail or skip is neither a pass nor a
   defect, so say so.>
   <POINTERS: Where things are, not exhaustive: <predecessor specs, the
   files and functions the spec's claims rest on, data paths, the spec's
   own evidence scripts>.>
2. The finding bar, <FINDING_BAR>. Every [Blocking] finding meets one of
   its categories and says which.
3. This brief. Read nothing else under <FEEDBACK>: earlier reviews and
   triage are withheld so that you form your own view.

The spec will be implemented by /review-loop:impl, which reads only the
spec and, if given, the research spec (in-repo files as committed), needs
a tree with no tracked changes, and branches from whatever is checked
out.

## Settled and pending

<the list>

- Re-arguing a ruling or closed point of the owner's is not a finding; new
  evidence on it goes under "For the owner". You may reopen a ruling by
  showing its reason is wrong or that it was made on a misstated
  consequence; mark that finding "reopens a ruling". A contradiction
  between rulings, or a case the text carrying a ruling leaves undecided,
  is a finding, marked as needing the owner's decision.
- A reading marked "open to findings" is the author's, not the owner's.
- A rejected finding may be raised again only with an argument for why the
  logged reason is wrong; mark it "reverses a rejection".
- A pending question is not re-argued unless you have new evidence.

## What changed since the last round

<the list; drop this section in round 1>

Check that these changes are complete and consistent with the rest of the
spec.

## Your review

Review at the level the spec is written: a gap that would make the
implementation or a reported number come out wrong is a finding; a detail
a careful implementer can settle alone is not. Read data only to verify a
specific claim or show a specific hole. The owner approves this spec by
reading it: prefer fixes that delete or loosen.

### RESEARCH role

Use the "Any role" and "Research" categories, and E4 for a part of the
research design whose cost the claim does not justify; raise any other
engineering point only if it changes what a reported number means. Read
the actual prompts and rendered inputs, not descriptions of them. Check
factual claims on the data, with the project's own loaders where it has
them, and quote file, row and numbers. Ask of every label, sample size and
component whether the decision it informs justifies its cost. Prior work
(<PRIOR_WORK>): search the web for published work that would change the
plan, and cite only what you opened.

### ENGINEERING role

Use the "Any role" and "Engineering" categories. Take the research content
and the owner's rulings as given unless they contradict each other or the
code. Check every statement and every stated reason about the existing
code against the code at the base. Trace every state the inputs and
outputs can be in (missing, partial, interrupted, errored, stale) through
the spec's rules, and find every reader of the files the change writes.
For the planned tests, check that each deliberate rule has a test that
would fail if the rule were built differently, and which existing tests
each commit breaks; simulating a commit in an archived copy in your
scratch is a good way to check.

## Your final message

First line: exactly `VERDICT: APPROVED` or `VERDICT: NOT APPROVED` (NOT
APPROVED if any finding is [Blocking]). Then the findings, most important
first, each with:

- [Blocking] or [Non-blocking], and the category;
- the spec section, and a short quote of the text at issue (and of the
  research spec or code, where the category needs both);
- the problem, in two or three sentences;
- what you verified (code read, data checked, a source opened, with
  file:line or your script's path), kept apart from your reasoning;
- the smallest fix; prefer correcting or deleting text to adding it;
- whether it reopens a ruling or reverses a rejection, and whether it needs
  the owner's decision.

Then "Considered but not raised", one line each. Then "For the owner", at
most three lines: observations about the research that are not findings
against the spec (a data pattern, a question for later, scope you think
matters). Last, one line: what you did against these constraints, or
"none".

Your work is very important to the project and is greatly appreciated.
