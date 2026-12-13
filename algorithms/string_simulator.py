"""
string_simulator.py
-------------------
Step 4: run an input string through the DFA (and optionally the NFA)
and record every step so the UI can show the trace.
"""

from .subset_dfa import epsilon_closure, move, fmt


def simulate_dfa(dfa, text):
    """
    Returns (accepted: bool, trace: list[dict]).
    Each trace row: {step, symbol, from, to, note}
    """
    trace = []
    state = dfa.start
    trace.append({"step": 0, "symbol": "—", "from": "—",
                  "to": dfa.name(state), "note": "start state"})
    for i, ch in enumerate(text, start=1):
        nxt = dfa.transitions.get(state, {}).get(ch)
        if nxt is None:
            reason = ("symbol not in alphabet"
                      if ch not in dfa.alphabet else "no transition defined")
            trace.append({"step": i, "symbol": ch, "from": dfa.name(state),
                          "to": "✗", "note": f"stuck: {reason} → REJECT"})
            return False, trace
        trace.append({"step": i, "symbol": ch, "from": dfa.name(state),
                      "to": dfa.name(nxt), "note": ""})
        state = nxt
    accepted = state in dfa.accepting
    trace.append({"step": len(text) + 1, "symbol": "—", "from": dfa.name(state),
                  "to": "—",
                  "note": ("end of input in accepting state → ACCEPT"
                           if accepted else
                           "end of input in non-accepting state → REJECT")})
    return accepted, trace


def simulate_nfa(nfa, text):
    """Direct NFA simulation (used to cross-check the DFA)."""
    current = epsilon_closure(nfa, {nfa.start})
    for ch in text:
        current = epsilon_closure(nfa, move(nfa, current, ch))
        if not current:
            return False
    return nfa.accept in current


def dfa_path(dfa, text):
    """Sequence of DFA states visited (for highlighting). None if stuck."""
    state = dfa.start
    path = [state]
    for ch in text:
        nxt = dfa.transitions.get(state, {}).get(ch)
        if nxt is None:
            return path, False
        state = nxt
        path.append(state)
    return path, True
