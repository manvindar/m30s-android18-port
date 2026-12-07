import re, sys
exec(open('tools/a18/port_hand.py').read().split("n11, n21 =")[0])
n11, n21 = dis(f'{W}/netd_updatable.11'), dis(f'{W}/netd_updatable.21')
def cs(v, a):
    d = open(f'{W}/netd_updatable.{v}', 'rb').read(); return d[a:d.index(b'\0', a)][:160]
print('##### strings DP11'); [print(hex(a), cs('11', a)) for a in (0x3308,)]
print('##### strings DP21'); [print(hex(a), cs('21', a)) for a in (0x33b7, 0x31c5, 0x3b7 + 0x3000, 0x3000 + 0x1c5)]
print('##### DP21 0xa2d4-0xa380'); print(show(n21, 0xa2d4, 0xa380))
print('##### DP21 0xa2e8-0xa300 target, 0xa300-0xa330'); print(show(n21, 0xa300, 0xa330))
print('##### DP21 0xc124-0xc180'); print(show(n21, 0xc124, 0xc184))
