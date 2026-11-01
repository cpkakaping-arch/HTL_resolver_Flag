"""Invert the validator with the correct SB_RAM40_4K INIT mapping.

Yosys' cells_sim.v loads the block RAM as

    memory[16*k + i] = INIT_k[16*i +: 16]

(least significant word of each INIT constant first).  The netlist simulator
used the opposite order, which shifted every ROM word and made the z3 solution
unusable on the oracle.  This solver rebuilds ram_init accordingly.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('LATV', os.path.join(HERE, 'lat_sim.v'))
sys.path.insert(0, HERE)

import z3
import netlist_z3 as L

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1360
RST = 4

# Official mapping from lat_sim.v INIT_* parameters.
init = {}
for m in re.finditer(r"\.INIT_([0-9A-F])\(256'h([0-9a-fA-F]+)\)", open(os.path.join(HERE, 'lat_sim.v')).read()):
    init[int(m.group(1), 16)] = int(m.group(2), 16)
words = [((init[i // 16] >> (16 * (i % 16))) & 0xFFFF) for i in range(17)]
L.ram_init = {i: w for i, w in enumerate(words) if w}
print('official ROM:', ' '.join('%04x' % w for w in words), flush=True)

d = L.Design()
S = z3.Solver()
S.set('timeout', 1000 * 60 * 30)
dins = []
for _ in range(RST):
    d.step(z3.BoolVal(True), z3.BoolVal(False))
for _ in range(N - RST):
    v = z3.Bool('din_%d' % len(dins))
    dins.append(v)
    d.step(z3.BoolVal(False), v)

for c in d.trans:
    S.add(c)
for v in d.init_ff.values():
    S.add(v == False)
S.add(d.init_rdata == z3.BitVecVal(0, 16))
S.add(d.ff['io_33_14_1'] == True)

print('assertions', len(S.assertions()), flush=True)
r = S.check()
print('result', r, flush=True)
if r == z3.sat:
    m = S.model()
    bits = ''.join('1' if z3.is_true(m.eval(v, model_completion=True)) else '0' for v in dins)
    with open(os.path.join(HERE, 'stream_official.txt'), 'w') as fh:
        fh.write(bits + '\n')
    print(bits, flush=True)
    print('wrote stream_official.txt', flush=True)
