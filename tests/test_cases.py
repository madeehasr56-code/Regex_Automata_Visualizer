"""
Cross-checks our hand-written NFA/DFA against Python's built-in `re` module.
(`re` is used ONLY here, as a test oracle. It is never used for conversion.)

Run from the project root:   python -m tests.test_cases
"""

import itertools
import re

from algorithms.regex_parser import parse, RegexError
from algorithms.thompson_nfa import build_nfa
from algorithms.subset_dfa import build_dfa
from algorithms.string_simulator import simulate_dfa, simulate_nfa

PATTERNS = [
    ("(a|b)*abb", "ab"),
    ("a(b|c)*d", "abcd"),
    ("(ab)+c?", "abc"),
    ("a*b*", "ab"),
    ("a|b", "ab"),
    ("(a|b)*", "ab"),
    ("a+", "ab"),
    ("a?b", "ab"),
    ("(a*b*)*", "ab"),
    ("((a|b)(a|b))*", "ab"),
    ("a(a|b)*a", "ab"),
    ("(0|1)*101", "01"),
    ("ab*c|d", "abcd"),
    ("(a|ε)b", "ab"),
]

INVALID = ["", "(", ")", "a|", "|a", "*a", "()", "a(|b)", "a\\", "(a|b", "a|*"]


def strings_up_to(alphabet, n):
    for length in range(n + 1):
        for combo in itertools.product(alphabet, repeat=length):
            yield "".join(combo)


def main():
    failures = 0
    checked = 0
    for pattern, alphabet in PATTERNS:
        _, postfix = parse(pattern)
        nfa, _ = build_nfa(postfix)
        dfa, _ = build_dfa(nfa)
        py_pat = pattern.replace("ε", "")  # python re has no ε; empty alt works
        regex = re.compile(py_pat)
        for s in strings_up_to(alphabet, 7):
            expected = regex.fullmatch(s) is not None
            got_dfa, _ = simulate_dfa(dfa, s)
            got_nfa = simulate_nfa(nfa, s)
            checked += 1
            if got_dfa != expected or got_nfa != expected:
                failures += 1
                print(f"FAIL  {pattern!r} on {s!r}: re={expected} "
                      f"nfa={got_nfa} dfa={got_dfa}")
    print(f"Language tests: {checked} checks, {failures} failures")

    bad = 0
    for pattern in INVALID:
        try:
            parse(pattern)
            bad += 1
            print(f"FAIL  invalid pattern accepted: {pattern!r}")
        except RegexError:
            pass
    print(f"Invalid-pattern tests: {len(INVALID)} checks, {bad} failures")

    # Classic textbook result: (a|b)*abb gives a 5-state DFA
    _, pf = parse("(a|b)*abb")
    n, _ = build_nfa(pf)
    d, _ = build_dfa(n)
    ok = len(d.states) == 5
    print(f"(a|b)*abb -> {len(n.states)} NFA states, {len(d.states)} DFA states "
          f"({'OK' if ok else 'UNEXPECTED'})")

    total = failures + bad + (0 if ok else 1)
    print("ALL TESTS PASSED" if total == 0 else f"{total} PROBLEM(S)")
    raise SystemExit(0 if total == 0 else 1)


if __name__ == "__main__":
    main()
