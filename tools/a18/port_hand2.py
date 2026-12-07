import re, sys
exec(open('tools/a18/port_hand.py').read().split("n11, n21 =")[0])
n11, n21 = dis(f'{W}/netd_updatable.11'), dis(f'{W}/netd_updatable.21')
print('##### DP21 netd_updatable 0x9e30-0x9e50'); print(show(n21, 0x9e30, 0x9e50))
print('##### DP21 netd_updatable ldrb wN,[xM,#0x34] / [#0x30] / [#0x20] / [#0x24] followed within 2 by tbnz/tbz/cbz')
for a in n21:
    if re.match(r'^ldrb w\d+, \[x\d+, #0x(34|30|24|20)\]$', n21[a]) and any(re.match(r'^(tbnz|tbz|cbz|cbnz) ', n21[a + k*4]) for k in (1, 2)):
        print(f'--- {a:#x} {n21[a]}\n' + show(n21, a - 16, a + 24))
print('##### DP11 same scan'); 
for a in n11:
    if re.match(r'^ldrb w\d+, \[x\d+, #0x(34|30|24|20)\]$', n11[a]) and any(re.match(r'^(tbnz|tbz|cbz|cbnz) ', n11[a + k*4]) for k in (1, 2)): print(f'  {a:#x} {n11[a]} ; {n11[a+4]}')
b21 = dis(f'{W}/bluetooth.21')
print('##### DP21 bt fatal blocks'); print(show(b21, 0xc7e870, 0xc7e890)); print(show(b21, 0xc7e8a8, 0xc7e8c0))
print('##### DP21 bt ssp'); print(show(b21, 0xb0f880, 0xb0f8a0)); print(show(b21, 0xb0f970, 0xb0f980))
