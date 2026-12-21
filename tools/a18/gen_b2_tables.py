"""Beta 1 (DP21.261120.006) -> Beta 2 (DP21.261204.009) patch-site mapping. Static, no device.
usage: gen_b2_tables.py B1_system.img B2_system.img TABLET_DIR
Maps every Beta 1 patch site (and each declared branch target) by instruction-window matching, asserts the same mnemonic, that the branch target of the
mapped instruction equals the mapped target, then prints ready-to-paste table entries. Any failure exits non-zero (fail closed)."""
import sys, os, zipfile, subprocess, hashlib, importlib.util, io, struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
img1, img2, TAB = sys.argv[1:4]
sys.path.insert(0, TAB + '/tools/porting'); sys.argv = ['x']
from sigmatch import stream, locate
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
W = '/tmp/a18b2'; os.makedirs(W, exist_ok=True)
def dump(img, path, dst): subprocess.run(['debugfs', '-R', f'dump {path} {dst}', img], check=True, capture_output=True); return os.path.getsize(dst) > 0
def apex_file(img, apex, inner, dst, tag):
    a = f'{W}/{tag}.apex'; assert dump(img, apex, a)
    z = zipfile.ZipFile(a)
    if 'original_apex' in z.namelist(): z = zipfile.ZipFile(io.BytesIO(z.read('original_apex')))
    p = f'{W}/{tag}.payload'; open(p, 'wb').write(z.read('apex_payload.img')); assert dump(p, inner, dst)
spec = {'netbpfload': ('/system/apex/com.android.tethering.capex', '/bin/netbpfload'),
 'netd_updatable': ('/system/apex/com.android.tethering.capex', '/lib64/libnetd_updatable.so'),
 'service_connectivity': ('/system/apex/com.android.tethering.capex', '/lib64/libservice-connectivity.so'),
 'bluetooth': ('/system/apex/com.android.bt.capex', '/lib64/libbluetooth_jni.so')}
for ver, img in (('b1', img1), ('b2', img2)):
    for n, (ap, inner) in spec.items():
        apex_file(img, ap, inner, f'{W}/{n}.{ver}', f'{n}{ver}')
        print(f'{ver} {n} sha256 {hashlib.sha256(open(f"{W}/{n}.{ver}", "rb").read()).hexdigest()}')
spec_ld = importlib.util.spec_from_file_location('pb', 'tools/a18/patch_binaries.py')
src = open('tools/a18/patch_binaries.py').read().replace('\nmain()\n', '\n')   # import tables without running main
ns_ = {}; exec(compile(src, 'pb', 'exec'), ns_)
def raw(d, a): return struct.unpack_from('<I', d, a)[0]
def insn(d, a):
    i = next(md.disasm(d[a:a + 4], a), None); return (i.mnemonic, i.op_str) if i else ('?', '')
bad = []
def mapper(name):
    old, new = open(f'{W}/{name}.b1', 'rb').read(), open(f'{W}/{name}.b2', 'rb').read()
    os_, ns = stream(old, len(old) // 4 * 4), stream(new, len(new) // 4 * 4)
    def m(a):
        r, _ = locate(old, new, a, 8, os_, ns)
        if r is None: bad.append((name, hex(a), 'NOT FOUND')); return None
        if insn(old, a)[0] != insn(new, r)[0]: bad.append((name, hex(a), hex(r), 'mnemonic', insn(old, a), insn(new, r)))
        return r
    return old, new, m
def table(name, tab, key):
    old, new, m = mapper(name); out = []
    for e in tab[key]:
        a, kind = e[0], e[1]; tgt = e[2] if len(e) > 2 else None
        r = m(a)
        if r is None: continue
        if tgt is None: out.append((r, kind)); continue
        rt = m(tgt); nt = ns_['btarget'](raw(new, r), r)
        if rt != nt: bad.append((name, hex(a), 'target mismatch', hex(nt), rt and hex(rt)))
        out.append((r, kind, nt))
    print(f'TABLE {name} b2 =', '[' + ', '.join(f"({x[0]:#x}, '{x[1]}'" + (f', {x[2]:#x}' if len(x) > 2 else '') + ')' for x in out) + ']')
table('netbpfload', ns_['NETBPFLOAD'], '7cd92bd4f85fb2b5')
table('netd_updatable', ns_['NETD_UPDATABLE'], 'e9c32b2622e80054')
table('service_connectivity', ns_['SERVICE_CONNECTIVITY'], '8b5a8f488942c861')
# bluetooth: ((tbz, fatal, exit) x2, (ssp, ssp_fatal)) from patch_bluetooth.py 'dp21'
old, new, m = mapper('bluetooth')
pairs = ((0xc7d644, 0xc7e870, 0xc7d670), (0xc7da04, 0xc7e8a8, 0xc7dabc)); ssp = (0xb0f894, 0xb0f970); res = []
for a, t, x in pairs:
    ra, rt, rx = m(a), m(t), m(x)
    if None in (ra, rt, rx): continue
    if ns_['btarget'](raw(new, ra), ra) != rt: bad.append(('bluetooth', hex(a), 'fatal target mismatch'))
    res.append((ra, rt, rx))
ra, rt = m(ssp[0]), m(ssp[1])
if ra is not None and rt is not None and ns_['btarget'](raw(new, ra), ra) != rt: bad.append(('bluetooth', 'ssp', 'target mismatch'))
rs = m(ssp[0]); print('SSP tbz b1', hex(ssp[0]), 'maps to', rs and hex(rs))
def win(d, a, n=6): return ' | '.join(f'{a+k*4:#x}:{" ".join(insn(d, a+k*4))}' for k in range(-n, n + 1))
print('SSP b1 window', win(old, ssp[0])); 
if rs: print('SSP b2 window', win(new, rs)); print('SSP b2 tbz raw', hex(raw(new, rs)), 'target', hex(ns_['btarget'](raw(new, rs), rs)) if (raw(new, rs) >> 24) in (0x36,0x37) else 'notbz')
print('TABLE bluetooth b2 =', 'pairs', [tuple(hex(v) for v in p) for p in res], 'ssp', (hex(ra), hex(rt)) if ra and rt else None)
print('PROBLEMS:', bad)
sys.exit(1 if bad else 0)
