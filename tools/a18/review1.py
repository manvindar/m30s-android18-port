import re, struct, sys
exec(open('tools/a18/port_hand.py').read().split("n11, n21 =")[0])
for v in ('11', '21'):
    D = dis(f'{W}/netbpfload.{v}')
    print(f'##### DP{v} netbpfload 0xa3f0-0xa530'); print(show(D, 0xa3f0, 0xa530))
    # function start: scan back from 0xa47c for paciasp/bti or stp x29
    s = 0xa47c
    while s > 0xa000 and not re.match(r'^(paciasp|bti c)', D[s]) : s -= 4
    print(f'--- function start guess {s:#x}')
    callers = [a for a in range(0x1000, 0x1b000, 4) if D[a] == f'bl #{s:#x}' or D[a] == f'b #{s:#x}']
    print('callers', [hex(a) for a in callers])
    for a in callers[:6]: print(f'--- caller {a:#x}\n' + show(D, a - 40, a + 28))
