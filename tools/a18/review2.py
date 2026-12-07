import os, re, subprocess, sys
from elftools.elf.elffile import ELFFile
W = '/tmp/a18port'
def syms(p, undef=False):
    e = ELFFile(open(p, 'rb')); s = e.get_section_by_name('.dynsym'); out = {}
    for x in s.iter_symbols():
        if not x.name: continue
        if (x['st_shndx'] == 'SHN_UNDEF') == undef: out[x.name] = (x['st_info']['type'], x['st_size'])
    return out
a, b = syms(f'{W}/libui11'), syms(f'{W}/libui21')
print('##### libui exported OBJECT symbols (vtables, typeinfo, statics) whose size differs DP11 vs DP21')
for n in sorted(set(a) & set(b)):
    if a[n][0] == 'STT_OBJECT' and a[n][1] != b[n][1]: print('  ', n, a[n][1], '->', b[n][1])
print('##### only in DP21 libui:'); [print('  ', n, b[n]) for n in sorted(set(b) - set(a))]
print('##### only in DP11 libui (%d):' % len(set(a) - set(b))); [print('  ', n) for n in sorted(set(a) - set(b))]
print('##### FUNC symbols in both libui with different size (code changed), count/sample')
d = [(n, a[n][1], b[n][1]) for n in sorted(set(a) & set(b)) if a[n][0] == 'STT_FUNC' and a[n][1] != b[n][1]]
print(len(d), 'of', sum(1 for n in set(a) & set(b) if a[n][0] == 'STT_FUNC')); [print('  ', *x) for x in d if 'GraphicBuffer' in x[0] or 'Mapper' in x[0]][:0]
for x in d:
    if re.search(r'GraphicBuffer(C|D|Init|init|unflatten|flatten|lock|unlock|from)|Mapper(C|D|get|lock|unlock|import|free|alloc)', x[0]): print('  ', *x)
