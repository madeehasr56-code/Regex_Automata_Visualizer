"""
thompson_nfa.py
---------------
Step 2: Thompson's construction.

Each postfix token builds a small NFA fragment with exactly one start state
and one accept state. Fragments are combined with the rules below.

    symbol a      ->  (s) --a--> (f)
    epsilon       ->  (s) --ε--> (f)
    R1 . R2       ->  f1 --ε--> s2           (start = s1, accept = f2)
    R1 | R2       ->  new s --ε--> s1, s2 ;  f1, f2 --ε--> new f
    R*            ->  new s --ε--> s1, new f ;  f1 --ε--> s1, new f
    R+            ->  new s --ε--> s1 ;  f1 --ε--> s1, new f
    R?            ->  new s --ε--> s1, new f ;  f1 --ε--> new f

A step log is recorded so the UI can explain every state that was created.
"""

EPS = 'ε'


class NFA:
    def __init__(self):
        self.start = None
        self.accept = None
        # transitions[state][symbol] = set(next_states);  symbol may be EPS
        self.transitions = {}
        self.states = set()

    def add_state(self, state):
        self.states.add(state)
        self.transitions.setdefault(state, {})

    def add_transition(self, src, symbol, dst):
        self.add_state(src)
        self.add_state(dst)
        self.transitions[src].setdefault(symbol, set()).add(dst)

    @property
    def alphabet(self):
        syms = set()
        for moves in self.transitions.values():
            syms.update(s for s in moves if s != EPS)
        return sorted(syms)

    def edges(self):
        """Flat list of (src, symbol, dst) sorted for stable output."""
        out = []
        for s in sorted(self.transitions):
            for sym in sorted(self.transitions[s]):
                for d in sorted(self.transitions[s][sym]):
                    out.append((s, sym, d))
        return out


class _Fragment:
    """A partial NFA piece: (start, accept) plus the edges it owns."""
    def __init__(self, start, accept, edges):
        self.start = start
        self.accept = accept
        self.edges = edges  # list of (src, sym, dst)


class _Counter:
    def __init__(self):
        self.n = 0

    def new(self):
        s = self.n
        self.n += 1
        return s


def build_nfa(postfix):
    """
    Build an NFA from a postfix token list.
    Returns (nfa, steps) where steps is a list of human readable strings.
    """
    counter = _Counter()
    stack = []
    steps = []

    for kind, val in postfix:
        if kind in ('SYM', 'EPS'):
            sym = EPS if kind == 'EPS' else val
            s, f = counter.new(), counter.new()
            stack.append(_Fragment(s, f, [(s, sym, f)]))
            steps.append(f"Symbol '{sym}': created q{s} --{sym}--> q{f}")

        elif val == '.':
            f2 = stack.pop()
            f1 = stack.pop()
            edges = f1.edges + f2.edges + [(f1.accept, EPS, f2.start)]
            stack.append(_Fragment(f1.start, f2.accept, edges))
            steps.append(
                f"Concatenation: linked q{f1.accept} --ε--> q{f2.start} "
                f"(fragment now q{f1.start} → q{f2.accept})")

        elif val == '|':
            f2 = stack.pop()
            f1 = stack.pop()
            s, f = counter.new(), counter.new()
            edges = f1.edges + f2.edges + [
                (s, EPS, f1.start), (s, EPS, f2.start),
                (f1.accept, EPS, f), (f2.accept, EPS, f)]
            stack.append(_Fragment(s, f, edges))
            steps.append(
                f"Union: new start q{s} --ε--> q{f1.start}, q{f2.start}; "
                f"q{f1.accept}, q{f2.accept} --ε--> new accept q{f}")

        elif val == '*':
            f1 = stack.pop()
            s, f = counter.new(), counter.new()
            edges = f1.edges + [
                (s, EPS, f1.start), (s, EPS, f),
                (f1.accept, EPS, f1.start), (f1.accept, EPS, f)]
            stack.append(_Fragment(s, f, edges))
            steps.append(
                f"Kleene star: new start q{s}, new accept q{f}; "
                f"skip edge q{s} --ε--> q{f}, loop edge q{f1.accept} --ε--> q{f1.start}")

        elif val == '+':
            f1 = stack.pop()
            s, f = counter.new(), counter.new()
            edges = f1.edges + [
                (s, EPS, f1.start),
                (f1.accept, EPS, f1.start), (f1.accept, EPS, f)]
            stack.append(_Fragment(s, f, edges))
            steps.append(
                f"Plus: new start q{s}, new accept q{f}; "
                f"loop edge q{f1.accept} --ε--> q{f1.start} (no skip edge: at least one repeat)")

        elif val == '?':
            f1 = stack.pop()
            s, f = counter.new(), counter.new()
            edges = f1.edges + [
                (s, EPS, f1.start), (s, EPS, f),
                (f1.accept, EPS, f)]
            stack.append(_Fragment(s, f, edges))
            steps.append(
                f"Optional: new start q{s}, new accept q{f}; "
                f"skip edge q{s} --ε--> q{f}")

    if len(stack) != 1:
        raise ValueError("Malformed expression: could not reduce to a single NFA.")

    frag = stack.pop()
    nfa = NFA()
    nfa.start = frag.start
    nfa.accept = frag.accept
    nfa.add_state(frag.start)
    nfa.add_state(frag.accept)
    for src, sym, dst in frag.edges:
        nfa.add_transition(src, sym, dst)

    steps.append(f"Done: start state = q{nfa.start}, accept state = q{nfa.accept}, "
                 f"{len(nfa.states)} states.")
    return nfa, steps
