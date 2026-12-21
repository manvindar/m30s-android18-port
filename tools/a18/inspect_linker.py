"""For B2: dump the 8 bionic binaries build_a17 patches with patch_libc.py, run the pinned patcher on each, show the MADV_WIPEONFORK windows. usage: inspect_linker.py B1.img B2.img TABLET"""
import sys, struct, subprocess, hashlib, os, io, zipfile
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM, CS_ARCH_ARM, CS_MODE_THUMB
a64 = Cs(CS_ARCH_ARM64, CS_MODE_ARM); a32 = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
TAB = sys.argv[3]
def dump(img, p, dst): subprocess.run(['debugfs', '-R', f'dump {p} {dst}', img], check=True, capture_output=True); return open(dst, 'rb').read()
def apex(img, inner, dst):
    a = dump(img, '/system/apex/com.android.runtime.apex', dst + '.apex'); z = zipfile.ZipFile(io.BytesIO(a))
    if 'original_apex' in z.namelist(): z = zipfile.ZipFile(io.BytesIO(z.read('original_apex')))
    open(dst + '.payload', 'wb').write(z.read('apex_payload.img')); return dump(dst + '.payload', inner, dst)
files = [('/system/lib64/bootstrap/libc.so', 0), ('/system/lib/bootstrap/libc.so', 0), ('/system/bin/bootstrap/linker64', 0), ('/system/bin/bootstrap/linker', 0),
         ('/lib64/bionic/libc.so', 1), ('/lib/bionic/libc.so', 1), ('/bin/linker64', 1), ('/bin/linker', 1)]
for tag, img in (('B1', sys.argv[1]), ('B2', sys.argv[2])):
    for p, ap in files:
        dst = f'/tmp/{tag}_{ap}_{os.path.basename(os.path.dirname(p))}_{os.path.basename(p)}'
        d = apex(img, p, dst) if ap else dump(img, p, dst)
        r = subprocess.run(['python3', '-I', f'{TAB}/tools/libc/patch_libc.py', dst, dst + '.p'], capture_output=True, text=True)
        print(f'== {tag} {"apex" if ap else "sys"} {p} {len(d)} sha {hashlib.sha256(d).hexdigest()[:16]} patch_libc rc={r.returncode} {r.stderr.strip().splitlines()[-1:] }')
        if tag == 'B2' and r.returncode:
            if d[4] == 2:
                for i in range(0, len(d) - 40, 4):
                    if struct.unpack_from('<I', d, i)[0] == 0x52800242:
                        print(f'  -- mov w2,#18 at {i:#x}')
                        for j in range(-2, 12):
                            x = next(a64.disasm(d[i + 4*j:i + 4*j + 4], i + 4*j), None); print(f'     {i+4*j:#x}: {x.mnemonic + " " + x.op_str if x else "?"}')
            else:
                for i in range(0, len(d) - 12, 2):
                    if d[i:i + 2] == b'\x12\x22':
                        print(f'  -- movs r2,#0x12 at {i:#x}: ' + ' | '.join(f'{x.mnemonic} {x.op_str}' for x in a32.disasm(d[i - 4:i + 20], i - 4)))
