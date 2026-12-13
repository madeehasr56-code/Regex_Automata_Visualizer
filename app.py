"""
Regex-to-Automata Visualizer  (Compiler Construction project)

Run with:   streamlit run app.py
"""

import pandas as pd
import streamlit as st

from algorithms.regex_parser import parse, RegexError, postfix_to_str, tokens_to_str
from algorithms.thompson_nfa import build_nfa, EPS
from algorithms.subset_dfa import build_dfa, epsilon_closure, fmt
from algorithms.string_simulator import simulate_dfa, simulate_nfa, dfa_path
from visualization.automata_graph import nfa_to_dot, dfa_to_dot

st.set_page_config(page_title="Regex → NFA → DFA", page_icon="🔁", layout="wide")

st.title("🔁 Regex-to-Automata Visualizer")
st.caption("Thompson's construction  →  subset construction  →  string testing. "
           "All algorithms are hand-written (no regex library used for conversion).")

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.header("Input")
    st.session_state.setdefault("regex", "(a|b)*abb")
    regex = st.text_input("Regular expression", key="regex")
    st.markdown(
        "**Operators**\n"
        "- `|` union, `*` star, `+` plus, `?` optional\n"
        "- `( )` grouping, concatenation is implicit\n"
        "- `ε` or `\\e` empty string\n"
        "- `\\x` escapes a special character, e.g. `\\*`"
    )
    st.header("Examples")
    for ex in ["(a|b)*abb", "a(b|c)*d", "(ab)+c?", "a*b*", "(0|1)*101"]:
        st.button(ex, width="stretch", key=f"ex_{ex}",
                  on_click=lambda e=ex: st.session_state.update(regex=e))

# ---------------------------------------------------------------- pipeline
try:
    tokens, postfix = parse(regex)
    nfa, nfa_steps = build_nfa(postfix)
    dfa, dfa_steps = build_dfa(nfa)
except RegexError as e:
    st.error(f"Invalid regular expression: {e}")
    st.stop()
except Exception as e:  # defensive: never show a raw traceback to the user
    st.error(f"Could not process this expression: {e}")
    st.stop()

tab_parse, tab_nfa, tab_dfa, tab_test = st.tabs(
    ["1. Parse", "2. NFA (Thompson)", "3. DFA (Subset)", "4. Test a string"])

# ---------------------------------------------------------------- tab 1
with tab_parse:
    st.subheader("Regular expression → postfix")
    c1, c2 = st.columns(2)
    c1.markdown("**Infix with explicit concatenation (`.`)**")
    c1.code(tokens_to_str(tokens))
    c2.markdown("**Postfix (shunting-yard)**")
    c2.code(postfix_to_str(postfix))
    st.caption("Precedence: `* + ?` > `.` (concat) > `|`")

# ---------------------------------------------------------------- tab 2
with tab_nfa:
    st.subheader("NFA built by Thompson's construction")
    m1, m2, m3 = st.columns(3)
    m1.metric("States", len(nfa.states))
    m2.metric("Start", f"q{nfa.start}")
    m3.metric("Accept", f"q{nfa.accept}")
    st.graphviz_chart(nfa_to_dot(nfa), width="stretch")

    with st.expander("Construction steps (postfix order)", expanded=True):
        for i, s in enumerate(nfa_steps, 1):
            st.markdown(f"{i}. {s}")

    with st.expander("Transition table"):
        alphabet = nfa.alphabet + [EPS]
        rows = []
        for s in sorted(nfa.states):
            row = {"State": f"q{s}" + (" (start)" if s == nfa.start else "")
                   + (" (accept)" if s == nfa.accept else "")}
            for a in alphabet:
                tgt = nfa.transitions.get(s, {}).get(a, set())
                row[a] = fmt(tgt) if tgt else "—"
            rows.append(row)
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

# ---------------------------------------------------------------- tab 3
with tab_dfa:
    st.subheader("DFA built by subset construction")
    m1, m2, m3 = st.columns(3)
    m1.metric("DFA states", len(dfa.states))
    m2.metric("Start", dfa.name(dfa.start))
    m3.metric("Accepting", ", ".join(dfa.name(s) for s in sorted(dfa.accepting)) or "none")
    st.graphviz_chart(dfa_to_dot(dfa), width="stretch")

    with st.expander("Construction steps (ε-closure and move)", expanded=True):
        for i, s in enumerate(dfa_steps, 1):
            st.markdown(f"{i}. {s}")

    with st.expander("DFA state ↔ NFA state sets"):
        rows = [{"DFA state": dfa.name(s),
                 "NFA states": fmt(dfa.state_sets[s]),
                 "Accepting": "yes" if s in dfa.accepting else "no"}
                for s in dfa.states]
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

    with st.expander("DFA transition table"):
        rows = []
        for s in dfa.states:
            row = {"State": dfa.name(s) + (" (start)" if s == dfa.start else "")
                   + (" (accept)" if s in dfa.accepting else "")}
            for a in dfa.alphabet:
                t = dfa.transitions.get(s, {}).get(a)
                row[a] = dfa.name(t) if t is not None else "—"
            rows.append(row)
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

# ---------------------------------------------------------------- tab 4
with tab_test:
    st.subheader("Test an input string")
    text = st.text_input("Input string (leave empty to test the empty string)", value="abb")
    accepted, trace = simulate_dfa(dfa, text)
    nfa_accepted = simulate_nfa(nfa, text)

    if accepted:
        st.success(f"ACCEPTED — the DFA accepts “{text}”.")
    else:
        st.error(f"REJECTED — the DFA does not accept “{text}”.")
    if accepted != nfa_accepted:  # should never happen; sanity check
        st.warning("Internal check failed: NFA and DFA disagree.")
    else:
        st.caption(f"Cross-check: NFA simulation also says "
                   f"{'accept' if nfa_accepted else 'reject'}.")

    st.markdown("**Trace**")
    st.dataframe(pd.DataFrame(trace), width="stretch", hide_index=True)

    path, _ = dfa_path(dfa, text)
    st.markdown("**DFA with the visited path highlighted (green)**")
    st.graphviz_chart(dfa_to_dot(dfa, path=path), width="stretch")
