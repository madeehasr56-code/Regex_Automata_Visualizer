r"""
regex_parser.py
---------------
Step 1 of the pipeline: turn the regex string into a postfix token list.

Supported syntax
    a-z A-Z 0-9 ...   literal symbols
    |                 union
    *  +  ?           Kleene star, plus, optional
    ( )               grouping
    ε  or  \e         the empty string (epsilon)
    \x                escape: treat x as a literal (e.g. \* \( \| )

Pipeline:
    raw string --tokenize--> tokens --insert_concat--> tokens with explicit '.'
    --shunting-yard--> postfix tokens

Tokens are tuples:  ('SYM', 'a')  ('EPS', 'ε')  ('OP', '|')  ('OP', '.')
                    ('OP', '*')   ('OP', '+')   ('OP', '?')
                    ('LP', '(')   ('RP', ')')
"""


class RegexError(Exception):
    """Raised when the regular expression is invalid."""


# Operator precedence (higher binds tighter) and arity
PRECEDENCE = {'|': 1, '.': 2, '*': 3, '+': 3, '?': 3}
UNARY_POSTFIX = {'*', '+', '?'}


def tokenize(regex):
    tokens = []
    i = 0
    while i < len(regex):
        c = regex[i]
        if c == '\\':
            if i + 1 >= len(regex):
                raise RegexError("Pattern ends with a dangling backslash '\\'.")
            nxt = regex[i + 1]
            if nxt == 'e':
                tokens.append(('EPS', 'ε'))
            else:
                tokens.append(('SYM', nxt))
            i += 2
            continue
        if c == 'ε':
            tokens.append(('EPS', 'ε'))
        elif c == '(':
            tokens.append(('LP', c))
        elif c == ')':
            tokens.append(('RP', c))
        elif c in '|*+?':
            tokens.append(('OP', c))
        elif c.isspace():
            pass  # ignore whitespace
        else:
            tokens.append(('SYM', c))
        i += 1
    return tokens


def _is_operand_end(tok):
    """Can this token end an operand? (so a concatenation may follow)"""
    kind, val = tok
    return kind in ('SYM', 'EPS', 'RP') or (kind == 'OP' and val in UNARY_POSTFIX)


def _is_operand_start(tok):
    kind, _ = tok
    return kind in ('SYM', 'EPS', 'LP')


def insert_concat(tokens):
    """Insert explicit concatenation operator '.' where it is implied."""
    out = []
    for i, tok in enumerate(tokens):
        out.append(tok)
        if i + 1 < len(tokens):
            if _is_operand_end(tok) and _is_operand_start(tokens[i + 1]):
                out.append(('OP', '.'))
    return out


def validate(tokens):
    """Basic syntax validation with helpful error messages."""
    if not tokens:
        raise RegexError("The regular expression is empty.")

    depth = 0
    prev = None  # previous token
    for pos, tok in enumerate(tokens):
        kind, val = tok
        if kind == 'LP':
            depth += 1
        elif kind == 'RP':
            depth -= 1
            if depth < 0:
                raise RegexError("Unmatched ')' in the pattern.")
            if prev is not None and prev[0] == 'LP':
                raise RegexError("Empty group '()' is not allowed (use ε for the empty string).")
            if prev is not None and prev == ('OP', '|'):
                raise RegexError("Missing operand before ')' after '|'.")
        elif kind == 'OP' and val in UNARY_POSTFIX:
            if prev is None or prev[0] in ('LP',) or prev == ('OP', '|'):
                raise RegexError(f"Operator '{val}' has nothing to repeat.")
        elif kind == 'OP' and val == '|':
            if prev is None or prev[0] == 'LP' or prev == ('OP', '|'):
                raise RegexError("Operator '|' is missing its left operand.")
        prev = tok

    if depth != 0:
        raise RegexError("Unmatched '(' in the pattern.")
    if tokens[-1] == ('OP', '|'):
        raise RegexError("Operator '|' is missing its right operand.")


def to_postfix(tokens):
    """Shunting-yard algorithm -> postfix list of tokens."""
    output = []
    stack = []
    for tok in tokens:
        kind, val = tok
        if kind in ('SYM', 'EPS'):
            output.append(tok)
        elif kind == 'LP':
            stack.append(tok)
        elif kind == 'RP':
            while stack and stack[-1][0] != 'LP':
                output.append(stack.pop())
            stack.pop()  # discard '('
        elif kind == 'OP':
            if val in UNARY_POSTFIX:
                # postfix unary operators go straight to output
                output.append(tok)
            else:
                while (stack and stack[-1][0] == 'OP'
                       and PRECEDENCE[stack[-1][1]] >= PRECEDENCE[val]):
                    output.append(stack.pop())
                stack.append(tok)
    while stack:
        output.append(stack.pop())
    return output


def parse(regex):
    """Full pipeline. Returns (tokens_with_concat, postfix_tokens)."""
    tokens = tokenize(regex)
    validate(tokens)
    with_concat = insert_concat(tokens)
    postfix = to_postfix(with_concat)
    return with_concat, postfix


def tokens_to_str(tokens):
    return ' '.join(v for _, v in tokens)


def postfix_to_str(postfix):
    """Compact postfix string for display, e.g.  ab|*a.b.b."""
    return ''.join(v for _, v in postfix)
