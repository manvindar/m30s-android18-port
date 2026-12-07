import os, re, subprocess
from elftools.elf.elffile import ELFFile
W = '/tmp/a18port'; cwd = os.getcwd()
out = f'{W}/B21'; os.makedirs(out, exist_ok=True)
subprocess.run(['debugfs', '-R', f'rdump /system/bin {out}', f'{cwd}/s21.img'], capture_output=True)
def exp(p):
    e = ELFFile(open(p, 'rb')); s = e.get_section_by_name('.dynsym'); return {x.name for x in s.iter_symbols() if x['st_shndx'] != 'SHN_UNDEF' and x.name}
e11, e21 = exp(f'{W}/libui11'), exp(f'{W}/libui21')
users = 0; bad = {}; sf = None
for r, _, fs in os.walk(out):
    for f in fs:
        p = os.path.join(r, f)
        try:
            if not os.path.isfile(p) or open(p, 'rb').read(4) != b'\x7fELF': continue
            e = ELFFile(open(p, 'rb')); dyn = e.get_section_by_name('.dynamic')
            if dyn is None or not any(t.entry.d_tag == 'DT_NEEDED' and t.needed == 'libui.so' for t in dyn.iter_tags()): continue
            users += 1; s = e.get_section_by_name('.dynsym')
            und = {x.name for x in s.iter_symbols() if x['st_shndx'] == 'SHN_UNDEF' and x.name}
            miss = sorted((und & e21) - e11)
            print('  bin', f, 'undefined symbols resolved by libui (DP21):', len(und & e21), '; missing from DP11 libui:', len(miss))
            if miss: bad[f] = miss
            if f == 'surfaceflinger': sf = p
        except Exception as ex: print('  skip', f, repr(ex)[:80])
print('DP21 /system/bin ELFs needing libui.so:', users, '; with symbols absent from DP11 libui:', len(bad)); [print('   ', k, v[:10]) for k, v in bad.items()]
if sf:
    o = subprocess.run(['aarch64-linux-gnu-objdump', '-d', '--no-show-raw-insn', sf], capture_output=True, text=True).stdout.split('\n'); res = []
    for i, l in enumerate(o):
        if re.search(r'bl\s+\S+ <_Znw[mj]@plt>', l) and any(re.search(r'bl\s+\S+ <_ZN7android13GraphicBufferC[12]E', w) for w in o[i:i + 40]):
            for k in range(i - 1, max(i - 6, 0), -1):
                m = re.search(r'\bmov\s+[wx]0, #(0x[0-9a-f]+|\d+)', o[k])
                if m: res.append(int(m.group(1), 0)); break
    print('DP21 surfaceflinger: sizeof(GraphicBuffer) at new sites:', sorted(set(res)), len(res), 'sites')
