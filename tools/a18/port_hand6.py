"""closure of NEEDED for DP11 libui against DP21 /system/lib64 and /system/lib; libs missing in DP21 are looked up in DP11 and their own NEEDED followed."""
import os, subprocess, glob, hashlib
from elftools.elf.elffile import ELFFile
W = '/tmp/a18port'
def dump(img, d, out):
    os.makedirs(out, exist_ok=True); subprocess.run(['debugfs', '-R', f'rdump {d} {out}', img], capture_output=True)
for bits, d in (('64', '/system/lib64'), ('32', '/system/lib')):
    for v in ('11', '21'): dump(f'/work/s{v}.img' if False else f'{os.getcwd()}/s{v}.img', d, f'{W}/L{bits}_{v}')
def idx(root):
    m = {}
    for r, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(r, f)
            if os.path.isfile(p) and f not in m: m[f] = p
    return m
def needed(p):
    e = ELFFile(open(p, 'rb')); dyn = e.get_section_by_name('.dynamic')
    return [t.needed for t in dyn.iter_tags() if t.entry.d_tag == 'DT_NEEDED'] if dyn else []
for bits in ('64', '32'):
    i11, i21 = idx(f'{W}/L{bits}_11'), idx(f'{W}/L{bits}_21')
    seen, todo, missing = set(), ['libui.so'], {}
    while todo:
        n = todo.pop()
        if n in seen: continue
        seen.add(n)
        p = i11.get(n)
        if not p: continue
        for x in needed(p):
            if x in i21: todo.append(x)          # present in DP21: assume DP21's own copy is used (its deps are DP21's business)
            else: missing[x] = i11.get(x); todo.append(x)
    print(f'##### {bits}-bit: libs the DP11 libui closure needs that DP21 /system/lib{"64" if bits=="64" else ""} lacks:', sorted(missing))
    for x, p in sorted(missing.items()):
        print('   ', x, 'in DP11:', bool(p), hashlib.sha256(open(p, 'rb').read()).hexdigest() if p else '')
    both = [n for n in seen if n in i11 and n in i21]
    print(f'    closure size {len(seen)}; present in both DP11 and DP21: {len(both)}')
