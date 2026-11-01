import sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import z3
import netlist_z3 as L

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1360
RST = 4

d = L.Design()
S = z3.Solver()
S.set('timeout', 1000 * 60 * 30)

dins = []

for i in range(RST):
    d.step(z3.BoolVal(True), z3.BoolVal(False))
for i in range(N - RST):
    v = z3.Bool('din_%d' % i)
    dins.append(v)
    d.step(z3.BoolVal(False), v)

for c in d.trans:
    S.add(c)
for v in d.init_ff.values():
    S.add(v == False)
S.add(d.init_rdata == z3.BitVecVal(0, 16))
S.add(d.ff['io_33_14_1'] == True)
print('vars', len(S.assertions()), flush=True)
r = S.check()
print('result', r, flush=True)
if r == z3.sat:
    m = S.model()
    bits = [1 if z3.is_true(m.eval(v, model_completion=True)) else 0 for v in dins]
    print(''.join(map(str, bits)), flush=True)
    with open('/tmp/lat_sol.txt', 'w') as f:
        f.write(''.join(map(str, bits)) + '\n')
