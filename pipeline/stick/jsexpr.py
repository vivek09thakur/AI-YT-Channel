#!/usr/bin/env python3
"""Work out the small JavaScript expressions a stickman scene uses for places and timing, so the layout checks can say
where a prop is at a given frame: `470 - 400 * p`, `interpolate(f, [0, 40], [520, 300], clamp)`, `t < 12.4 ? 300 : 120`,
with the scene's own `const p = ramp(f, 8, dur - 8);`.

Not a JavaScript engine: numbers, strings, arrays, arithmetic, comparisons, && || !, the ternary, the kit's helpers and
Math. Anything else makes the value unknown (None). Nothing is executed: the expression is parsed and walked here.
"""
import math, re

FPS = 30
TOKEN = re.compile(r'(\d+\.?\d*|\.\d+)|([A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*)|(\'[^\']*\'|"[^"]*")|(===|!==|==|!=|<=|>=|&&|\|\||[-+*/%()<>?:,\[\]!])')
OPTIONS = object()   # stands for an options object: `clamp`, a spring config, `{ extrapolateRight: 'clamp' }`


class Unknown(Exception):
    pass


def tokens(src):
    out, i = [], 0
    while i < len(src):
        if src[i].isspace():
            i += 1
        elif src[i] == '{':                 # an object literal is opaque
            depth, j = 0, i
            while j < len(src):
                depth += (src[j] == '{') - (src[j] == '}')
                j += 1
                if depth == 0:
                    break
            out.append(('obj', None))
            i = j
        else:
            m = TOKEN.match(src, i)
            if not m:
                raise Unknown(src[i:i + 12])
            num, name, string, op = m.groups()
            out.append(('num', float(num)) if num is not None else ('name', name) if name is not None
                       else ('str', string[1:-1]) if string is not None else ('op', op))
            i = m.end()
    return out


def _add(a, b):
    return f'{a}{b}' if isinstance(a, str) or isinstance(b, str) else a + b


APPLY = {'||': lambda a, b: a or b, '&&': lambda a, b: a and b, '===': lambda a, b: a == b, '==': lambda a, b: a == b,
         '!==': lambda a, b: a != b, '!=': lambda a, b: a != b, '<': lambda a, b: a < b, '>': lambda a, b: a > b,
         '<=': lambda a, b: a <= b, '>=': lambda a, b: a >= b, '+': _add, '-': lambda a, b: a - b, '*': lambda a, b: a * b,
         '/': lambda a, b: a / b, '%': lambda a, b: math.fmod(a, b)}
LEVELS = (('||',), ('&&',), ('===', '!==', '==', '!='), ('<=', '>=', '<', '>'), ('+', '-'), ('*', '/', '%'))


class _Parser:
    def __init__(self, toks, scope):
        self.toks, self.i, self.scope = toks, 0, scope

    def op(self, *ops):
        if self.i < len(self.toks) and self.toks[self.i][0] == 'op' and self.toks[self.i][1] in ops:
            self.i += 1
            return self.toks[self.i - 1][1]
        return None

    def need(self, op):
        if not self.op(op):
            raise Unknown(f'expected {op}')

    def expr(self):
        cond = self.binary(0)
        if self.op('?'):
            a = self.expr()
            self.need(':')
            b = self.expr()
            return a if cond else b
        return cond

    def binary(self, level):
        if level == len(LEVELS):
            return self.unary()
        left = self.binary(level + 1)
        while True:
            op = self.op(*LEVELS[level])
            if not op:
                return left
            left = APPLY[op](left, self.binary(level + 1))

    def unary(self):
        op = self.op('-', '+', '!')
        if op:
            v = self.unary()
            return (not v) if op == '!' else -v if op == '-' else +v
        return self.postfix()

    def items(self, close):
        out = []
        if not self.op(close):
            while True:
                out.append(self.expr())
                if self.op(close):
                    break
                self.need(',')
        return out

    def postfix(self):
        v = self.primary()
        while True:
            if self.op('('):
                args = self.items(')')
                if not callable(v):
                    raise Unknown('not a function')
                v = v(*args)
            elif self.op('['):
                i = self.expr()
                self.need(']')
                v = v[int(i)]
            else:
                return v

    def primary(self):
        if self.i >= len(self.toks):
            raise Unknown('end')
        kind, val = self.toks[self.i]
        self.i += 1
        if kind in ('num', 'str'):
            return val
        if kind == 'obj':
            return OPTIONS
        if kind == 'name':
            return self.scope.lookup(val)
        if val == '(':
            v = self.expr()
            self.need(')')
            return v
        if val == '[':
            return self.items(']')
        raise Unknown(val)


def interpolate(v, ins, outs, options=None):
    """Remotion's interpolate; clamped when options are given (the kit always passes `clamp`), a straight line beyond the ends otherwise."""
    if len(ins) != len(outs) or len(ins) < 2:
        raise Unknown('interpolate ranges')
    if options is not None:
        v = max(ins[0], min(ins[-1], v))
    i = next((n for n in range(len(ins) - 1) if v <= ins[n + 1]), len(ins) - 2)
    return outs[i] + (outs[i + 1] - outs[i]) * ((v - ins[i]) / (ins[i + 1] - ins[i]) if ins[i + 1] != ins[i] else 0)


def ramp(f, a, b):
    return max(0, min(1, (f - a) / max(1, b - a)))


def shake(f, at, amp=8):
    d = f - at
    return 0 if d < 0 or d > 18 else math.sin(d * 2.1) * amp * (1 - d / 18)


def pop(f, at=0, config=None):
    """The kit's spring from 0 to 1, near enough: there after about a quarter of a second."""
    return max(0, min(1, (f - at) / 8))


class Scope:
    """What the names of a scene stand for at its local frame `f`; the scene starts at second `t0` and lasts `frames`.
    `consts` are its own `const name = expression` (see declared), worked out when they are asked for."""

    def __init__(self, f, t0, frames, consts=None):
        self.consts, self.busy, self.known = consts or {}, set(), {}
        self.base = {'f': f, 't': t0 + f / FPS, 't0': t0, 'dur': frames, 'GROUND': 620, 'FPS': FPS, 'true': True, 'false': False,
                     'clamp': OPTIONS, 'SPRING': OPTIONS, 'BOUNCY': OPTIONS, 'SOFT': OPTIONS,
                     'Math.PI': math.pi, 'Math.sin': math.sin, 'Math.cos': math.cos, 'Math.abs': abs, 'Math.min': min, 'Math.max': max,
                     'Math.floor': math.floor, 'Math.ceil': math.ceil, 'Math.round': lambda x: math.floor(x + 0.5), 'Math.sqrt': math.sqrt,
                     'Math.pow': math.pow, 'interpolate': interpolate, 'ramp': ramp, 'shake': shake, 'pop': pop,
                     'sp': lambda frame, config=None: pop(frame), 'breathe': lambda f, a=1.5, p=22: math.sin(f / p) * a,
                     'lf': lambda s: math.floor((s - t0) * FPS + 0.5), 'T': lambda s: math.floor(s * FPS + 0.5)}

    def lookup(self, name):
        if name in self.base:
            return self.base[name]
        if name in self.known:
            return self.known[name]
        if name in self.consts and name not in self.busy:
            self.busy.add(name)
            try:
                v = evaluate(self.consts[name], self)
            finally:
                self.busy.discard(name)
            if v is None:
                raise Unknown(name)
            self.known[name] = v
            return v
        if name.startswith('C.'):
            return name                     # a colour: only ever compared or passed on
        raise Unknown(name)


def evaluate(src, scope):
    """The value of the expression `src` in `scope`; None when it uses anything this does not know."""
    try:
        p = _Parser(tokens(src), scope)
        v = p.expr()
        if p.i != len(p.toks):
            raise Unknown('trailing')
        return v
    except (Unknown, TypeError, ValueError, ZeroDivisionError, IndexError, KeyError, RecursionError, OverflowError):
        return None


def declared(body):
    """name -> expression for every `const a = ..., b = ...;` of a scene. Destructuring (`const { f, t } = useT(t0)`) is skipped."""
    out = {}
    for m in re.finditer(r'\b(?:const|let)\s+(?![{\[])(.*?);', body, re.S):
        depth, part, parts = 0, '', []
        for ch in m.group(1):
            depth += (ch in '([{') - (ch in ')]}')
            if ch == ',' and depth == 0:
                parts.append(part)
                part = ''
            else:
                part += ch
        for p in parts + [part]:
            name, eq, expr = p.partition('=')
            head = re.fullmatch(r'\s*([A-Za-z_$][\w$]*)\s*(?::[^=]*)?', name)
            if eq and head and not expr.startswith('>'):
                out[head.group(1)] = expr.strip()
    return out
