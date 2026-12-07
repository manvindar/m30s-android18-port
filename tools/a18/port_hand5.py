"""static check: can the DP11 libui.so (64-bit) resolve against the DP21 system libs? symbols + NEEDED only; says nothing about struct/vtable layout."""
import os, subprocess
from elftools.elf.elffile import ELFFile
W = '/tmp/a18port'; L = f'{W}/lib64_21'
def info(p):
    e = ELFFile(open(p, 'rb')); s = e.get_section_by_name('.dynsym'); dyn = e.get_section_by_name('.dynamic')
    need = [t.needed for t in dyn.iter_tags() if t.entry.d_tag == 'DT_NEEDED']
    und = {x.name for x in s.iter_symbols() if x['st_shndx'] == 'SHN_UNDEF' and x.name and x['st_info']['bind'] != 'STB_WEAK'}
    exp = {x.name for x in s.iter_symbols() if x['st_shndx'] != 'SHN_UNDEF' and x.name}
    return need, und, exp
need, und, _ = info(f'{W}/libui11')
need21, und21, _ = info(f'{W}/libui21')
print('DP11 libui NEEDED:', len(need)); [print('  ', x) for x in need]; print('DP21 libui NEEDED:', len(need21)); [print('  ', x) for x in need21]
print('NEEDED only DP11:', sorted(set(need) - set(need21)), '; only DP21:', sorted(set(need21) - set(need)))
def find(n):
    for root, _, fs in os.walk(L):
        if n in fs and os.path.isfile(os.path.join(root, n)): return os.path.join(root, n)
exps = {}; missing_lib = []
for n in need:
    p = find(n)
    if not p: missing_lib.append(n); continue
    try: exps[n] = info(p)[2]
    except Exception as ex: missing_lib.append(n + ' (unreadable)')
print('NEEDED libs absent from DP21 /system/lib64:', missing_lib, '(may be in apex/vndk/vendor, not checked)')
allexp = set().union(*exps.values()) if exps else set()
unres = sorted(u for u in und if u not in allexp)
print('DP11 libui undefined symbols:', len(und), '; not found in its NEEDED libs of DP21:', len(unres))
for u in unres[:60]: print('  ', u)
