import re, sys, struct
exec(open('tools/a18/port_hand.py').read().split("n11, n21 =")[0])
def strs(p):
    d = open(p, 'rb').read(); return {m.group().decode('latin1') for m in re.finditer(rb'[\x20-\x7e]{12,}', d)}
for n in ('netbpfload', 'netd_updatable', 'service_connectivity'):
    a, b = strs(f'{W}/{n}.11'), strs(f'{W}/{n}.21')
    k = re.compile(r'kernel|unsupported|not supported|requires|platform|version', re.I)
    print(f'##### {n}: strings only in DP21 matching kernel/platform/unsupported'); [print('  +', s[:150]) for s in sorted(b - a) if k.search(s)]
    print(f'##### {n}: strings only in DP11'); [print('  -', s[:150]) for s in sorted(a - b) if k.search(s)]
n21 = dis(f'{W}/netd_updatable.21')
d = open(f'{W}/netd_updatable.21', 'rb').read()
print('##### str 0x30a0:', d[0x30a0:d.index(b'\0', 0x30a0)][:150])
print('##### DP21 netd_updatable 0xf004-0xf0b0'); print(show(n21, 0xf004, 0xf0b0))
