"""Symbolic (z3) model of the latticework iCE40 netlist, for inversion."""
import os
import re
import z3

NET = os.environ.get('LATV', 'lat_sim.v')
TXT = open(NET).read().splitlines()

TOK = re.compile(r"\s*(1'b[01]|\d+|[A-Za-z_]\w*|[()!&|^?:])")


def tokenize(s):
    out = []
    i = 0
    while i < len(s):
        m = TOK.match(s, i)
        if not m:
            if not s[i:].strip():
                break
            raise SyntaxError("bad expr %r at %d" % (s, i))
        out.append(m.group(1))
        i = m.end()
    return out


class P:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def eat(self, want=None):
        v = self.t[self.i]
        self.i += 1
        if want is not None and v != want:
            raise SyntaxError("want %r got %r" % (want, v))
        return v

    def parse(self):
        c = self.p_or()
        if self.peek() == '?':
            self.eat('?')
            a = self.parse()
            self.eat(':')
            b = self.parse()
            return ('?', c, a, b)
        return c

    def p_or(self):
        a = self.p_xor()
        while self.peek() == '|':
            self.eat()
            a = ('|', a, self.p_xor())
        return a

    def p_xor(self):
        a = self.p_and()
        while self.peek() == '^':
            self.eat()
            a = ('^', a, self.p_and())
        return a

    def p_and(self):
        a = self.p_unary()
        while self.peek() == '&':
            self.eat()
            a = ('&', a, self.p_unary())
        return a

    def p_unary(self):
        if self.peek() == '!':
            self.eat()
            return ('!', self.p_unary())
        return self.p_atom()

    def p_atom(self):
        v = self.eat()
        if v == '(':
            e = self.parse()
            self.eat(')')
            return e
        return v


def parse_expr(s):
    return P(tokenize(s)).parse()


assigns = {}
ffs = []
ram_init = {}
ram_raddr = []
ram_rdata = []
ram_re = None

for line in TXT:
    line = re.sub(r'/\*.*?\*/', '', line).strip()
    m = re.match(r'assign\s+(\w+)\s*=\s*(.+);$', line)
    if m:
        assigns[m.group(1)] = parse_expr(m.group(2))
        continue
    m = re.match(r'always @\(posedge \w+\) if \((.+?)\) (\w+) <= (.+);$', line)
    if m:
        ffs.append((m.group(2), parse_expr(m.group(1)), parse_expr(m.group(3))))
        continue
    m = re.match(r"\.INIT_([0-9A-F])\(256'h([0-9a-fA-F]+)\)", line)
    if m:
        idx, val = int(m.group(1), 16), int(m.group(2), 16)
        for w in range(16):
            ram_init[idx * 16 + w] = (val >> (16 * (15 - w))) & 0xFFFF
        continue
    m = re.match(r'\.RADDR\(\{(.+)\}\)', line)
    if m:
        ram_raddr = [x.strip() for x in m.group(1).split(',')]
        continue
    m = re.match(r'\.RDATA\(\{(.+)\}\)', line)
    if m:
        ram_rdata = [x.strip() for x in m.group(1).split(',')]
        continue
    m = re.match(r'\.RE\((\w+)\)', line)
    if m:
        ram_re = m.group(1)

ff_names = [f[0] for f in ffs]
import sys as _sys
print('ffs', len(ff_names), 'assigns', len(assigns), 'ram_re', ram_re,
      'raddr', ram_raddr, 'rdata', len(ram_rdata), file=_sys.stderr)


def ev(ast, val):
    if isinstance(ast, str):
        if ast.startswith("1'b"):
            return z3.BoolVal(ast[-1] == '1')
        if ast.isdigit():
            return z3.BoolVal(int(ast) != 0)
        return val(ast)
    op = ast[0]
    if op == '!':
        return z3.Not(ev(ast[1], val))
    if op == '&':
        return z3.And(ev(ast[1], val), ev(ast[2], val))
    if op == '|':
        return z3.Or(ev(ast[1], val), ev(ast[2], val))
    if op == '^':
        return z3.Xor(ev(ast[1], val), ev(ast[2], val))
    if op == '?':
        return z3.If(ev(ast[1], val), ev(ast[2], val), ev(ast[3], val))
    raise ValueError(ast)


# ---- symbolic memory ----
def mem_word(addr_bits):
    """addr_bits: dict bit-index -> z3 Bool (little-endian bit k)."""
    consts = sorted(k for k in ram_init if ram_init[k] != 0)
    idx = z3.Sum([z3.If(addr_bits[k], 1, 0) * (1 << k) for k in range(6)])
    expr = z3.BitVecVal(ram_init[consts[-1]], 16)
    for k in reversed(consts[:-1]):
        expr = z3.If(idx == k, z3.BitVecVal(ram_init[k], 16), expr)
    zero = z3.BitVecVal(0, 16)
    out = z3.If(z3.Or([idx == k for k in consts]), expr, zero)
    return out


class Design:
    def __init__(self):
        # state
        self.ff = {n: z3.Bool('ff_%s_0' % n) for n in ff_names}
        self.rdata = z3.BitVec('rdata_0', 16)
        self.init_ff = dict(self.ff)
        self.init_rdata = self.rdata
        self.steps = 0

    def state_now(self):
        return dict(self.ff)

    def combinator(self, st, din=None, rdata=None, rst=None):
        cache = {}

        def val(name):
            if name in cache:
                return cache[name]
            if name.startswith("1'b"):
                return z3.BoolVal(name[-1] == '1')
            if name.isdigit():
                return z3.BoolVal(int(name) != 0)
            if name in st:
                r = st[name]
            elif name == 'io_0_12_0':
                r = din
            elif name == 'io_6_33_1':
                r = rst
            elif name in ram_rdata:
                i = ram_rdata.index(name)
                r = z3.Extract(15 - i, 15 - i, rdata) == 1
            elif name in assigns:
                r = ev(assigns[name], val)
            else:
                raise KeyError(name)
            cache[name] = r
            return r

        return val

    def step(self, rst, din):
        t = self.steps
        self.steps += 1
        val = self.combinator(self.ff, din, self.rdata, rst)
        # new rdata
        addr = {}
        n = len(ram_raddr) - 1
        # RADDR list is MSB-first over 11 bits; the last 6 entries are bits 5..0
        for j, nm in enumerate(reversed(ram_raddr)):
            if j < 6:
                addr[j] = val(nm) if not nm.startswith("1'b") else z3.BoolVal(nm[-1] == '1')
        word = mem_word(addr)
        re_en = val(ram_re)
        new_rdata = z3.If(re_en, word, self.rdata)
        # ffs
        new = {}
        for lhs, ce, d in ffs:
            nxt = z3.If(val(ce), z3.If(rst, ev(d[2], val), ev(d[3], val)), self.ff[lhs])
            new[lhs] = nxt
        # rename for next cycle
        sub = {}
        for k, v in new.items():
            pass
        self.ff = {k: z3.Bool('ff_%s_%d' % (k, t + 1)) for k in new}
        self.rdata = z3.BitVec('rdata_%d' % (t + 1), 16)
        self.trans = getattr(self, 'trans', [])
        self.trans.append([new[k] == self.ff[k] for k in new] + [new_rdata == self.rdata])
        return val

    def valid(self):
        return self.ff['io_33_14_1']
