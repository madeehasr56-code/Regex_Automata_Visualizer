"""
subset_dfa.py
-------------
Step 3: subset construction (NFA -> DFA).

    ε-closure(T)  : all NFA states reachable from T using only ε-transitions
    move(T, a)    : all NFA states reachable from T on symbol a
    DFA state     : a set of NFA states, built as ε-closure(move(T, a))

A dead (trap) state is NOT added; missing transitions simply mean "reject".
The step log records every closure/move so it can be shown in the UI.
"""

from collections import deque
from .thompson_nfa import EPS


def epsilon_closure(nfa, states):
    closure = set(states)
    stack = list(states)
    while stack:
        s = stack.pop()
        for nxt in nfa.transitions.get(s, {}).get(EPS, ()):
            if nxt not in closure:
                closure.add(nxt)
                stack.append(nxt)
    return frozenset(closure)


def move(nfa, states, symbol):
    result = set()
    for s in states:
        result.update(nfa.transitions.get(s, {}).get(symbol, ()))
    return result


def fmt(states):
    return "{" + ", ".join(f"q{s}" for s in sorted(states)) + "}"


class DFA:
    def __init__(self):
        self.start = None
        self.accepting = set()
        self.transitions = {}   # transitions[state_id][symbol] = state_id
        self.state_sets = {}    # state_id -> frozenset of NFA states
        self.alphabet = []

    @property
    def states(self):
        return sorted(self.state_sets)

    def name(self, sid):
        return chr(ord('A') + sid) if sid < 26 else f"S{sid}"

    def edges(self):
        out = []
        for s in sorted(self.transitions):
            for sym in sorted(self.transitions[s]):
                out.append((s, sym, self.transitions[s][sym]))
        return out


def build_dfa(nfa):
    """Returns (dfa, steps)."""
    dfa = DFA()
    dfa.alphabet = nfa.alphabet
    steps = []

    start_set = epsilon_closure(nfa, {nfa.start})
    ids = {start_set: 0}
    dfa.state_sets[0] = start_set
    dfa.start = 0
    steps.append(
        f"Start: ε-closure({{q{nfa.start}}}) = {fmt(start_set)}  →  DFA state "
        f"{dfa.name(0)}")

    queue = deque([start_set])
    while queue:
        current = queue.popleft()
        cid = ids[current]
        dfa.transitions.setdefault(cid, {})
        if nfa.accept in current:
            dfa.accepting.add(cid)

        for sym in dfa.alphabet:
            moved = move(nfa, current, sym)
            if not moved:
                steps.append(
                    f"{dfa.name(cid)} on '{sym}': move = ∅ → no transition")
                continue
            target = epsilon_closure(nfa, moved)
            new = target not in ids
            if new:
                ids[target] = len(ids)
                dfa.state_sets[ids[target]] = target
                queue.append(target)
            tid = ids[target]
            dfa.transitions[cid][sym] = tid
            steps.append(
                f"{dfa.name(cid)} on '{sym}': move = {fmt(moved)}, "
                f"ε-closure = {fmt(target)} → "
                f"{'NEW ' if new else ''}DFA state {dfa.name(tid)}")

    steps.append(
        f"Done: {len(dfa.state_sets)} DFA states; accepting = "
        f"{{{', '.join(dfa.name(s) for s in sorted(dfa.accepting))}}} "
        f"(contain NFA accept state q{nfa.accept}).")
    return dfa, steps
