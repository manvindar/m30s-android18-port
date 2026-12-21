"""Print MADV_WIPEONFORK (mov w2,#18) call-site windows in the bootstrap linker64/libc of two GSIs. usage: inspect_linker.py B1.img B2.img"""
import sys, struct, subprocess, hashlib, os
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
for tag, img in (('B1', sys.argv[1]), ('B2', sys.argv[2])):
    for p in ('/system/bin/bootstrap/linker64', '/system/lib64/bootstrap/libc.so'):
        dst = f'/tmp/{tag}_{os.path.basename(p)}'
        subprocess.run(['debugfs', '-R', f'dump {p} {dst}', img], check=True, capture_output=True)
        d = open(dst, 'rb').read(); print(f'== {tag} {p} size {len(d)} sha {hashlib.sha256(d).hexdigest()[:16]}')
        n = 0
        for i in range(0, len(d) - 40, 4):
            if struct.unpack_from('<I', d, i)[0] == 0x52800242:
                n += 1; print(f' -- mov w2,#18 at {i:#x}')
                for j in range(-2, 8):
                    x = next(md.disasm(d[i + 4*j:i + 4*j + 4], i + 4*j), None); print(f'    {i+4*j:#x}: {x.mnemonic + " " + x.op_str if x else "?"}')
        print(' count', n)
