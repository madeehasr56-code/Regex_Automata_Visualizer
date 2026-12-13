stream lit link: https://regexautomatavisualizer-ecmvyrj8vqranyvzmjquvj.streamlit.app/
# Regex-to-Automata Visualizer

A Compiler Construction project that converts a regular expression into an NFA (Thompson's construction), then into a DFA (subset construction), and tests strings against it. All algorithms are hand-written; no regex library is used for conversion.

## How to Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

To run the tests:

```bash
python -m tests.test_cases
```

## Project Structure

```
Regex_Automata_Visualizer/
│
├── app.py
├── requirements.txt
│
├── algorithms/
│   ├── __init__.py
│   ├── regex_parser.py
│   ├── thompson_nfa.py
│   ├── subset_dfa.py
│   └── string_simulator.py
│
├── visualization/
│   ├── __init__.py
│   └── automata_graph.py
│
└── tests/
    ├── __init__.py
    └── test_cases.py
```

## Root Files

| File | Purpose |
|------|---------|
| `app.py` | Main Streamlit app. Takes the regex input and shows four tabs: Parse, NFA, DFA, and Test String. |
| `requirements.txt` | Python dependencies (streamlit, pandas). |

## algorithms/ (core compiler logic)

| File | Purpose |
|------|---------|
| `__init__.py` | Marks the folder as a Python package (empty). |
| `regex_parser.py` | Tokenizes the regex, validates syntax, inserts explicit concatenation, and converts to postfix using the shunting-yard algorithm. |
| `thompson_nfa.py` | Builds the NFA from postfix using Thompson's construction (symbol, ε, concatenation, union, `*`, `+`, `?`). Also logs each construction step. |
| `subset_dfa.py` | Converts the NFA to a DFA using ε-closure, move, and subset construction. Also logs each step and tracks which NFA states form each DFA state. |
| `string_simulator.py` | Runs an input string through the DFA with a step-by-step trace, and through the NFA as a cross-check. |

## visualization/ (diagram generation)

| File | Purpose |
|------|---------|
| `__init__.py` | Marks the folder as a Python package (empty). |
| `automata_graph.py` | Generates Graphviz DOT code for the NFA and DFA. Marks start and accepting states and highlights the visited path for a tested string. |

## tests/ (verification)

| File | Purpose |
|------|---------|
| `__init__.py` | Marks the folder as a Python package (empty). |
| `test_cases.py` | Compares the NFA and DFA results against Python's built-in `re` module on thousands of strings, and checks that invalid regexes are rejected. `re` is used only as a test checker. |

## Supported Syntax

| Symbol | Meaning |
|--------|---------|
| `a`, `b`, `0`, `1` ... | Literal symbols |
| `\|` | Union |
| `*` | Zero or more |
| `+` | One or more |
| `?` | Zero or one |
| `( )` | Grouping |
| `ε` or `\e` | Empty string |
| `\x` | Escape a special character (e.g. `\*`) |

## Pipeline

```
Regex → Tokens → Postfix → NFA (Thompson) → DFA (Subset Construction) → String Testing
```

## How It Works

**1. Parsing** (`regex_parser.py`)
The regex is tokenized, explicit concatenation (`.`) is inserted, and the result is converted to postfix with the shunting-yard algorithm. Precedence: `* + ?` > `.` > `|`.

**2. Thompson's Construction** (`thompson_nfa.py`)
Each postfix token builds an NFA fragment with one start and one accept state. Fragments are combined using ε-transitions:

| Operator | Construction |
|----------|--------------|
| Symbol `a` | `start --a--> accept` |
| Concatenation | Accept of first fragment `--ε-->` start of second |
| Union `\|` | New start branches to both fragments, both rejoin at a new accept |
| Star `*` | New start and accept, skip edge, and loop-back edge |
| Plus `+` | Same as star but without the skip edge |
| Optional `?` | New start and accept, with a skip edge |

**3. Subset Construction** (`subset_dfa.py`)
- ε-closure(T): all NFA states reachable from T using only ε-transitions
- move(T, a): all NFA states reachable from T on symbol a
- Each DFA state is a set of NFA states, built as ε-closure(move(T, a))
- A DFA state is accepting if it contains the NFA accept state

**4. String Testing** (`string_simulator.py`)
The input is run through the DFA one symbol at a time. It is accepted only if the final state is accepting. The NFA is also simulated directly as a cross-check.

## Example

Input: `(a|b)*abb`

| Stage | Result |
|-------|--------|
| Postfix | `ab|*a.b.b.` |
| NFA | 14 states |
| DFA | 5 states |
| `babb` | Accepted |
| `abba` | Rejected |

## App Tabs

| Tab | Shows |
|-----|-------|
| 1. Parse | Infix with explicit concatenation, and postfix form |
| 2. NFA | Diagram, step-by-step construction log, transition table |
| 3. DFA | Diagram, ε-closure/move steps, NFA-set mapping, transition table |
| 4. Test a string | Accept/reject result, step trace, DFA with the visited path highlighted |

## Limitations

- No dead (trap) state: a missing transition means reject
- No DFA minimization
- No character classes (`[a-z]`), anchors, or `{n,m}` repetition
Regex → Tokens → Postfix → NFA (Thompson) → DFA (Subset Construction) → String Testing]]]
