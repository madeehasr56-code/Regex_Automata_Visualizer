"""
automata_graph.py
-----------------
Generates Graphviz DOT source for the NFA and DFA.

We only build DOT *text* here, so no Graphviz binary is needed to run the
algorithms. Streamlit renders DOT with st.graphviz_chart(), which works even
without installing the Graphviz application. (For exporting PNG/SVG you do need
the Graphviz app, but that part is optional.)
"""

from algorithms.thompson_nfa import EPS


def _esc(label):
    return str(label).replace('"', '\\"')


def nfa_to_dot(nfa, active=None):
    """active: optional set of NFA states to highlight."""
    active = active or set()
    lines = [
        'digraph NFA {',
        '  rankdir=LR;',
        '  node [shape=circle, fontname="Helvetica"];',
        '  edge [fontname="Helvetica"];',
        '  __start [shape=point, width=0.1];',
    ]
    for s in sorted(nfa.states):
        shape = 'doublecircle' if s == nfa.accept else 'circle'
        fill = ', style=filled, fillcolor="#FFE08A"' if s in active else ''
        lines.append(f'  q{s} [label="q{s}", shape={shape}{fill}];')
    lines.append(f'  __start -> q{nfa.start};')

    # merge parallel edges between the same pair into one labelled edge
    merged = {}
    for src, sym, dst in nfa.edges():
        merged.setdefault((src, dst), []).append(sym)
    for (src, dst), syms in merged.items():
        label = ", ".join(sorted(syms))
        style = ' style=dashed' if all(s == EPS for s in syms) else ''
        lines.append(f'  q{src} -> q{dst} [label="{_esc(label)}"{style}];')
    lines.append('}')
    return "\n".join(lines)


def dfa_to_dot(dfa, nfa=None, path=None, show_sets=True):
    """path: optional list of DFA state ids visited, highlighted in the graph."""
    path = path or []
    visited = set(path)
    lines = [
        'digraph DFA {',
        '  rankdir=LR;',
        '  node [shape=circle, fontname="Helvetica"];',
        '  edge [fontname="Helvetica"];',
        '  __start [shape=point, width=0.1];',
    ]
    for sid in dfa.states:
        shape = 'doublecircle' if sid in dfa.accepting else 'circle'
        label = dfa.name(sid)
        if show_sets:
            members = ",".join(f"q{x}" for x in sorted(dfa.state_sets[sid]))
            label = f"{dfa.name(sid)}\\n{{{members}}}"
        fill = ', style=filled, fillcolor="#9AE6B4"' if sid in visited else ''
        lines.append(f'  S{sid} [label="{_esc(label)}", shape={shape}{fill}];')
    lines.append(f'  __start -> S{dfa.start};')

    merged = {}
    for src, sym, dst in dfa.edges():
        merged.setdefault((src, dst), []).append(sym)
    for (src, dst), syms in merged.items():
        lines.append(f'  S{src} -> S{dst} [label="{_esc(", ".join(sorted(syms)))}"];')
    lines.append('}')
    return "\n".join(lines)
