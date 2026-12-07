"""HAG-52 static: what are GraphicBuffer 0x100/0x110 in DP21 libui, and do DP21 callers touch them via pointers passed to GB members."""
import os, re, subprocess, sys
exec(open('tools/a18/review5.py').read().split('# ---- Part A')[0])
f21, d21 = libfuncs(f'{W}/libui21'); f11, d11 = libfuncs(f'{W}/libui11')
HOT = re.compile(r'#(0x100|0x110|256|272)\]')
print('=== DP21 libui: context of 0x100/0x110 accesses in GraphicBuffer members')
for k, body in f21.items():
    if 'android::GraphicBuffer::' not in d21[k]: continue
    hit = [i for i, l in enumerate(body) if HOT.search(l)]
    if not hit: continue
    print('##', d21[k][:110], 'hits', len(hit))
    shown = set()
    for i in hit[:3]:
        for j in range(max(i - 6, 0), min(i + 4, len(body))):
            if j not in shown: shown.add(j); print('   ', body[j].strip()[:100])
        print('    ...')
print('=== DP21 libui: ALL functions (any class) with 0x100/0x110 off x0 alias, names')
for k, body in f21.items():
    o = accesses(body)
    if any(x[0] in (0x100, 0x110) for x in o) and 'GraphicBuffer' in d21[k]: print('  ', d21[k][:100], sorted((hex(a), b, c) for a, b, c in o if a in (0x100, 0x110)))
print('=== DP11 same members, any access >= 0xf8 and < 0xd20')
for k, body in f11.items():
    if 'android::GraphicBuffer::' in d11[k]:
        o = [x for x in accesses(body) if 0xf8 <= x[0] < 0xd20]
        if o: print('  ', d11[k][:100], o)
# caller scan: pointer passed as x0 to any GraphicBuffer member; track that reg for 0x100/0x110
out = f'{W}/B21b'; os.makedirs(out, exist_ok=True)
for d in ('/system/bin', '/system/lib64'): subprocess.run(['debugfs', '-R', f'rdump {d} {out}', f'{cwd}/s21.img'], capture_output=True)
CALL = re.compile(r'bl\s+\S+ <(_ZN?K?7android13GraphicBuffer[^>]*)>')
tot = {'libs': 0, 'calls': 0, 'tracked': 0}; hits = []
for r, _, fs in os.walk(out):
    for fn in fs:
        p = os.path.join(r, fn)
        try:
            if not os.path.isfile(p): continue
            raw = open(p, 'rb').read()
            if raw[:4] != b'\x7fELF' or b'android13GraphicBuffer' not in raw: continue
        except Exception: continue
        tot['libs'] += 1; F = funcs(dis(p))
        for name, body in F.items():
            for i, l in enumerate(body):
                m = CALL.search(l)
                if not m: continue
                tot['calls'] += 1
                reg = None
                for k in range(i - 1, max(i - 8, 0), -1):
                    s = body[k].split(';')[0].strip(); mm = re.search(r'\bmov\s+x0, (x\d+)$', s)
                    if mm: reg = mm.group(1); break
                    if re.search(r'\bx0\b', s.split('\t')[-1].split(',')[0]) and 'mov' not in s: break
                if not reg: continue
                tot['tracked'] += 1
                # accesses of reg in the whole function before and after (callee-saved regs)
                o = accesses(body, reg)
                for off, z, kd in o:
                    if off in (0x100, 0x110): hits.append((fn, name[:80], m.group(1)[:60], hex(off), z, kd))
print('callers:', tot)
print('hits at 0x100/0x110 on the pointer passed to a GraphicBuffer member:', len(hits)); [print('  ', h) for h in hits[:60]]
# crude broad net: every ldr/str [x,#0x100|0x110] in SF + libgui + libui users (not tied to GraphicBuffer), counted
for target in ('surfaceflinger', 'libgui.so', 'libsurfaceflinger.so'):
    for r, _, fs in os.walk(out):
        for fn in fs:
            if fn == target:
                n = [l for l in dis(os.path.join(r, fn)) if re.search(r'\b(ldr|str|ldrb|strb|ldp|stp)\s.*\[x\d+, #(0x100|0x110)\]', l)]
                print('broad-net', fn, 'accesses at 0x100/0x110 (any object):', len(n))
