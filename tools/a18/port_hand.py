"""print DP11 windows for sites the window search missed, and DP21 anchor occurrences, for hand matching. usage: port_hand.py W(dir with *.11 *.21) """
import sys, re
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM); W = '/tmp/a18port'
def dis(path):
    d = open(path, 'rb').read(); n = len(d) // 4 * 4
    return {i.address: f'{i.mnemonic} {i.op_str}' for i in md.disasm(d[:n], 0)}
def show(D, lo, hi): return '\n'.join(f'  {a:#x}: {D[a]}' for a in range(lo, hi, 4) if a in D)
def anchors(D, rx, ctx=6):
    for a in sorted(D):
        if re.search(rx, D[a]): print(f'--- {a:#x} {D[a]}\n' + show(D, a - ctx*4, a + (ctx+1)*4))
n11, n21 = dis(f'{W}/netd_updatable.11'), dis(f'{W}/netd_updatable.21')
for lo, hi, t in ((0x9e30, 0x9f70, 'gate 0x9e48/0x9f64'), (0xa2c8, 0xa2e0, 'target a2d4'), (0xc1f0, 0xc230, '0xc200'), (0xc700, 0xc730, '0xc718')):
    print(f'\n##### netd_updatable DP11 {t}\n' + show(n11, lo, hi))
print('\n##### netd_updatable DP21 occurrences of lsr wN,#0x12'); anchors(n21, r'^lsr w\d+, w\d+, #0x12$')
print('\n##### netd_updatable DP11 occurrences of lsr wN,#0x12 (for reference)'); anchors(n11, r'^lsr w\d+, w\d+, #0x12$', 2)
b11, b21 = dis(f'{W}/bluetooth.11'), dis(f'{W}/bluetooth.21')
for lo, hi, t in ((0xc49b90, 0xc49bf0, 'bt tbz1 0xc49bbc'), (0xc49f50, 0xc49fb0, 'bt tbz2 0xc49f7c'), (0xc4adb4 - 8, 0xc4adc8, 'fatal1'), (0xc4adec - 8, 0xc4ae00, 'fatal2')):
    print(f'\n##### bluetooth DP11 {t}\n' + show(b11, lo, hi))
print('\n##### bluetooth DP21 around exits 0xc7d670 / 0xc7dabc')
for lo, hi in ((0xc7d620, 0xc7d680), (0xc7da70, 0xc7dac8)): print(show(b21, lo, hi)); print()
print('\n##### bluetooth DP21 tbz w20,#0 inside 0xc7d000-0xc7e000')
for a in sorted(b21):
    if 0xc7d000 <= a < 0xc7e000 and re.match(r'^tbz w20, #0, ', b21[a]): print(f'  {a:#x}: {b21[a]}')
