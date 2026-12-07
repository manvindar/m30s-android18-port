"""HAG-52 static: GraphicBuffer field offsets, DP11 libui vs DP21 libui + DP21 callers. Host-only, no runtime claims."""
import os, re, subprocess, sys
from collections import defaultdict
W = '/tmp/a18port'; cwd = os.getcwd(); OD = 'aarch64-linux-gnu-objdump'
def dis(p):
    return subprocess.run([OD, '-d', '--no-show-raw-insn', p], capture_output=True, text=True).stdout.split('\n')
def funcs(lines):
    f = {}; cur = None
    for l in lines:
        m = re.match(r'^[0-9a-f]+ <(.+)>:$', l)
        if m: cur = m.group(1); f[cur] = []
        elif cur and l.strip(): f[cur].append(l)
    return f
def dem(names):
    if not names: return {}
    o = subprocess.run(['c++filt'], input='\n'.join(names), capture_output=True, text=True).stdout.split('\n')
    return dict(zip(names, o))
MEM = re.compile(r'^\s*[0-9a-f]+:\s+(\w+)\s+(.*)$')
ACC = re.compile(r'\[(x\d+|sp)(?:, #(-?0x[0-9a-f]+|-?\d+))?\]')
def sz(mn, ops):
    if mn.endswith('b') and mn[:-1] in ('ldr', 'str', 'ldur', 'stur'): return 1
    if mn.endswith('h') and mn[:-1] in ('ldr', 'str', 'ldur', 'stur'): return 2
    if mn in ('ldrsw', 'ldursw'): return 4
    if mn in ('ldrb', 'strb', 'ldrsb'): return 1
    r = ops.split(',')[0].strip()
    if mn in ('ldp', 'stp'): return {'w': 8, 'x': 16, 'q': 32}.get(r[0], 0) if r[0] in 'wx' else 32
    return {'w': 4, 'x': 8, 's': 4, 'd': 8, 'q': 16}.get(r[0], 0)
def accesses(body, start_reg='x0', maxn=100000):
    """offsets used off the object pointer (x0 at entry or given reg), following mov aliases."""
    al = {start_reg}; out = set()
    for l in body[:maxn]:
        m = MEM.match(l)
        if not m: continue
        mn, ops = m.groups(); ops = ops.split(';')[0].strip()
        if mn == 'mov':
            a = [x.strip() for x in ops.split(',')]
            if len(a) == 2 and a[1] in al: al.add(a[0]); continue
        a = ACC.search(ops)
        if a and a.group(1) in al and mn.startswith(('ld', 'st')):
            off = int(a.group(2), 0) if a.group(2) else 0
            out.add((off, sz(mn, ops), 'r' if mn.startswith('ld') else 'w')); continue
        if mn.startswith(('ld', 'mov', 'add', 'sub', 'adr', 'and', 'orr', 'eor', 'csel', 'cset', 'ubfx', 'lsl', 'lsr', 'mul', 'eon', 'neg')):
            d = ops.split(',')[0].strip()
            if d in al and not (mn == 'add' and False): al.discard(d)
    return out
def libfuncs(p):
    f = funcs(dis(p)); d = dem(list(f)); return f, d

# ---- Part A: libui GraphicBuffer / ANativeWindowBuffer-touching members, DP11 vs DP21
f11, d11 = libfuncs(f'{W}/libui11'); f21, d21 = libfuncs(f'{W}/libui21')
byname11 = {d11[k]: k for k in f11 if 'android::GraphicBuffer::' in d11[k]}
byname21 = {d21[k]: k for k in f21 if 'android::GraphicBuffer::' in d21[k]}
common = sorted(set(byname11) & set(byname21)); print('GraphicBuffer members: DP11', len(byname11), 'DP21', len(byname21), 'shared', len(common))
print('only DP11:', sorted(set(byname11) - set(byname21))[:40]); print('only DP21:', sorted(set(byname21) - set(byname11))[:40])
same = diff = 0; allo11 = set(); allo21 = set(); diffs = []
for n in common:
    a, b = accesses(f11[byname11[n]]), accesses(f21[byname21[n]]); allo11 |= {x[0] for x in a}; allo21 |= {x[0] for x in b}
    if a == b: same += 1
    else: diff += 1; diffs.append((n, sorted(a - b), sorted(b - a)))
print('shared members with identical this-offset access sets:', same, ' differing:', diff)
for n, a, b in diffs[:60]: print('  DIFF', n[:90], '| only DP11:', [(hex(o), s, k) for o, s, k in a][:8], '| only DP21:', [(hex(o), s, k) for o, s, k in b][:8])
print('GraphicBuffer-member offsets accessed, union DP11:', sorted(map(hex, allo11))); print('                                        union DP21:', sorted(map(hex, allo21)))
print('offsets only in DP11:', sorted(map(hex, allo11 - allo21)), ' only in DP21:', sorted(map(hex, allo21 - allo11)))
# constructors: stores of this-relative initialisers
for key in ('GraphicBuffer::GraphicBuffer(unsigned int, unsigned int, int, unsigned int, unsigned long, std::__1::basic_string', 'GraphicBuffer::~GraphicBuffer'):
    for tag, by, f in (('DP11', byname11, f11), ('DP21', byname21, f21)):
        for n, s in by.items():
            if key in n: print(' ', tag, n[:100], 'offsets', sorted((hex(o), z, k) for o, z, k in accesses(f[s]))[:40]); break

# ---- Part B: DP21 callers - inline field accesses on a freshly constructed GraphicBuffer
import glob
out = f'{W}/B21b'; os.makedirs(out, exist_ok=True)
for d in ('/system/bin', '/system/lib64'): subprocess.run(['debugfs', '-R', f'rdump {d} {out}', f'{cwd}/s21.img'], capture_output=True)
CTOR = re.compile(r'bl\s+\S+ <(_ZN7android13GraphicBufferC[12]E[^>]*)>')
res = defaultdict(set); sites = 0; libs = 0
for r, _, fs in os.walk(out):
    for fn in fs:
        p = os.path.join(r, fn)
        try:
            if not os.path.isfile(p) or open(p, 'rb').read(4) != b'\x7fELF': continue
            if b'_ZN7android13GraphicBufferC' not in open(p, 'rb').read(): continue
        except Exception: continue
        libs += 1; F = funcs(dis(p))
        for name, body in F.items():
            for i, l in enumerate(body):
                m = CTOR.search(l)
                if not m: continue
                # this pointer passed in x0: find the mov xK, x0 (alias) or use x0 chain before the call
                reg = None
                for k in range(i - 1, max(i - 12, 0), -1):
                    mm = re.search(r'\bmov\s+(x\d+), x0$', body[k].split(';')[0].strip())
                    if mm: reg = mm.group(1); break
                if reg is None:
                    continue
                sites += 1
                # accesses off reg after the ctor returns, until the function ends or reg is clobbered
                o = accesses(body[i + 1:i + 400], reg)
                for off, z, kd in o: res[(off, z, kd)].add(fn)
print('callers scanned (libs/bins containing GraphicBuffer ctor refs):', libs, 'ctor call sites with object reg tracked:', sites)
print('inline field offsets used by DP21 callers right after ctor (offset,size,r/w): users')
for k in sorted(res): print('  ', hex(k[0]), k[1], k[2], sorted(res[k])[:6], '-> in DP21 libui members? ', 'yes' if k[0] in allo21 else 'NO', '| DP11?', 'yes' if k[0] in allo11 else 'NO')
