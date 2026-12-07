"""sizeof(GraphicBuffer) as seen by callers: `mov w0,#N ; bl _Znwm ; ... bl GraphicBuffer ctor` in DP11 vs DP21 libs"""
import os, re, subprocess
from elftools.elf.elffile import ELFFile
W = '/tmp/a18port'
def scan(p):
    out = subprocess.run(['aarch64-linux-gnu-objdump', '-d', '--no-show-raw-insn', p], capture_output=True, text=True).stdout.split('\n')
    res = []
    for i, l in enumerate(out):
        if re.search(r'bl\s+\S+ <_Znw[mj]@plt>', l):
            win = out[i:i + 40]
            if any(re.search(r'bl\s+\S+ <_ZN7android13GraphicBufferC[12]E', w) for w in win):
                for k in range(i - 1, max(i - 6, 0), -1):
                    m = re.search(r'\bmov\s+[wx]0, #(0x[0-9a-f]+|\d+)', out[k])
                    if m: res.append(int(m.group(1), 0)); break
    return res
for v in ('11', '21'):
    d = f'{W}/L64_{v}'
    for n in ('libgui.so', 'libsurfaceflinger.so', 'libhwui.so', 'libandroid.so', 'libmediandk.so', 'libandroid_runtime.so', 'libEGL.so', 'libcamera_client.so', 'libmedia.so', 'libstagefright.so', 'libsurfaceflingerflinger.so', 'libcompositionengine.so', 'librenderengine.so'):
        p = next((os.path.join(r, n) for r, _, fs in os.walk(d) if n in fs and os.path.isfile(os.path.join(r, n))), None)
        print(f'DP{v} {n}:', 'found' if p else 'ABSENT') if not p else None
        if p:
            r = scan(p); print(f'DP{v} {n}: sizeof(GraphicBuffer) at `new` sites: {sorted(set(r))} ({len(r)} sites)')
