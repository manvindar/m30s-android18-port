"""aligned diff of masked instruction streams DP11 vs DP21 (text segment only), prints changed hunks. usage: port_diff.py name lo hi"""
import sys, difflib, struct
sys.path.insert(0, 'tablet/tools/porting'); from sigmatch import norm, HINTS
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM); W = '/tmp/a18port'
name, lo, hi = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 16)
def load(p):
    d = open(p, 'rb').read(); out = []
    for a in range(lo, min(hi, len(d) - 3), 4):
        w = struct.unpack_from('<I', d, a)[0]
        if w in HINTS: continue
        i = next(md.disasm(d[a:a + 4], a), None); out.append((a, norm(w), f'{i.mnemonic} {i.op_str}' if i else '.word'))
    return out
a, b = load(f'{W}/{name}.11'), load(f'{W}/{name}.21')
sm = difflib.SequenceMatcher(None, [x[1] for x in a], [x[1] for x in b], autojunk=False)
n = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal': continue
    n += 1
    print(f'@@ {tag} DP11 {a[i1][0]:#x}..{(a[i2-1][0] if i2>i1 else a[i1][0]):#x} ({i2-i1}) -> DP21 {b[j1][0]:#x}..{(b[j2-1][0] if j2>j1 else b[j1][0]):#x} ({j2-j1})')
    for x in a[i1:min(i2, i1 + 14)]: print(f'   - {x[0]:#x} {x[2]}')
    for x in b[j1:min(j2, j1 + 14)]: print(f'   + {x[0]:#x} {x[2]}')
print('hunks', n, 'insns', len(a), len(b))
