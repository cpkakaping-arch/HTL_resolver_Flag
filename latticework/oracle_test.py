import socket, sys, time

HOST = sys.argv[2] if len(sys.argv) > 2 else '127.0.0.1'
PORT = int(sys.argv[3]) if len(sys.argv) > 3 else 5001
bits = open(sys.argv[1]).read().strip()

s = socket.create_connection((HOST, PORT), timeout=30)
s.settimeout(30)

cmds = ['reset']
for b in bits:
    cmds.append('in %s' % b)
    cmds.append('step')
cmds.append('valid')
payload = '\n'.join(cmds) + '\n'
s.sendall(payload.encode())

buf = b''
need = 1 + 2 * len(bits) + 1
lines = []
while len(lines) < need:
    d = s.recv(65536)
    if not d:
        break
    buf += d
    lines = buf.decode(errors='replace').split('\n')
if len(lines) < need:
    print('short read', len(lines), 'of', need, lines[-3:])
valid_lines = [l for l in lines if l.startswith('valid')]
print('steps seen', len(lines) - 2, 'last valid:', valid_lines[-1] if valid_lines else None)
print('any valid 1:', any(l.strip() == 'valid 1' for l in valid_lines))
print('first/last lines', lines[0], lines[1], lines[-2])
s.close()
