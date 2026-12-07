"""HAG-52 static analysis (no device): extract DP11 and DP21 tethering/bluetooth binaries, check DP11 hashes against the A17 patch tables,
map every patch site DP11 -> DP21 (find_site.py windows) and print disassembly of both for hand validation; then check libui ABI statically.
usage: port_sites.py DP11_system.img DP21_system.img TABLET_DIR"""
import sys, os, zipfile, subprocess, hashlib, importlib.util, io
from elftools.elf.elffile import ELFFile
from elftools.elf.dynamic import DynamicSection
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
img11, img21, TAB = sys.argv[1:4]
sys.path.insert(0, TAB + '/tools/porting'); sys.argv = ['x']
from sigmatch import stream, locate
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
W = '/tmp/a18port'; os.makedirs(W, exist_ok=True)
def dump(img, path, dst):
    subprocess.run(['debugfs', '-R', f'dump {path} {dst}', img], check=True, capture_output=True)
    return os.path.exists(dst) and os.path.getsize(dst) > 0
def apex_file(img, apex, inner, dst, tag):
    a = f'{W}/{tag}.apex'
    assert dump(img, apex, a), apex
    z = zipfile.ZipFile(a)
    if 'original_apex' in z.namelist(): z = zipfile.ZipFile(io.BytesIO(z.read('original_apex')))
    p = f'{W}/{tag}.payload'; open(p, 'wb').write(z.read('apex_payload.img'))
    assert dump(p, inner, dst), (apex, inner)
spec = {  # name: (apex, inner)
 'netbpfload': ('/system/apex/com.android.tethering.capex', '/bin/netbpfload'),
 'netd_updatable': ('/system/apex/com.android.tethering.capex', '/lib64/libnetd_updatable.so'),
 'service_connectivity': ('/system/apex/com.android.tethering.capex', '/lib64/libservice-connectivity.so'),
 'bluetooth': ('/system/apex/com.android.bt.capex', '/lib64/libbluetooth_jni.so'),
 'netd.o': ('/system/apex/com.android.tethering.capex', '/etc/bpf/mainline/netd.o'),
}
for ver, img in (('11', img11), ('21', img21)):
    for n, (ap, inner) in spec.items():
        try: apex_file(img, ap, inner, f'{W}/{n}.{ver}', f'{n}{ver}')
        except Exception as e: print('EXTRACT FAIL', ver, n, repr(e)); continue
        print('DP%s %-22s sha256 %s' % (ver, n, hashlib.sha256(open(f'{W}/{n}.{ver}', 'rb').read()).hexdigest()))
pb = type('pb', (), {}); _src = open(TAB + '/tools/bpf/patch_binaries.py').read(); _ns = {}; exec(_src[:_src.index('def main')], _ns); [setattr(pb, k, v) for k, v in _ns.items()]
def insn(d, a):
    i = next(md.disasm(d[a:a + 4], a), None); return f'{i.mnemonic} {i.op_str}' if i else '?'
def win(d, a, n=4): return '\n'.join(('  => ' if k == 0 else '     ') + f'{a + k*4:#x}: {insn(d, a + k*4)}' for k in range(-n, n + 1))
def port(name, table, extra=()):
    old, new = open(f'{W}/{name}.11', 'rb').read(), open(f'{W}/{name}.21', 'rb').read()
    key = hashlib.sha256(old).hexdigest()[:16]
    print(f'\n##### {name}: DP11 input hash prefix {key} in A17 table: {key in table}')
    if key not in table: return
    os_, ns = stream(old, len(old) // 4 * 4), stream(new, len(new) // 4 * 4)
    addrs = []
    for e in table[key]:
        addrs.append((e[0], e[1] if len(e) > 1 else '')); 
        if len(e) > 2 and e[2] is not None and isinstance(e[2], int): addrs.append((e[2], 'target'))
    for a, kind in addrs:
        r, _ = locate(old, new, a, 8, os_, ns)
        print(f'\n[{name}] DP11 {a:#x} ({kind}) {insn(old, a)}  ->  DP21 {hex(r) if r else "NOT FOUND"}' + (f' {insn(new, r)}' if r else ''))
        print('DP11:\n' + win(old, a)); 
        if r: print('DP21:\n' + win(new, r))
port('netbpfload', pb.NETBPFLOAD); port('netd_updatable', pb.NETD_UPDATABLE)
port('service_connectivity', {k: [(v[0][0], v[0][1])] for k, v in pb.SERVICE_CONNECTIVITY.items()})
# bluetooth: tables live inside patch_bluetooth.py
bt = {'e0ae3969c6dc2d60': [(0xc49bbc, 'tbz'), (0xc4adb4, 'fatal'), (0xc49be8, 'exit'), (0xc49f7c, 'tbz'), (0xc4adec, 'fatal'), (0xc4a034, 'exit'), (0xae047c, 'ssp'), (0xae0558, 'ssp-fatal')]}
port('bluetooth', bt)
# ---- libui static ABI: DP21 libs that need libui.so, undefined symbols DP21 libui exports; are they exported by DP11 libui?
def exports(p):
    e = ELFFile(open(p, 'rb')); s = e.get_section_by_name('.dynsym')
    return {x.name for x in s.iter_symbols() if x['st_shndx'] != 'SHN_UNDEF' and x.name}
dump(img11, '/system/lib64/libui.so', f'{W}/libui11'); dump(img21, '/system/lib64/libui.so', f'{W}/libui21')
e11, e21 = exports(f'{W}/libui11'), exports(f'{W}/libui21')
print('\n##### libui exports: DP11', len(e11), 'DP21', len(e21), 'only-DP21', len(e21 - e11), 'only-DP11', len(e11 - e21))
import tempfile
libdir = f'{W}/lib64_21'; os.makedirs(libdir, exist_ok=True)
subprocess.run(['debugfs', '-R', f'rdump /system/lib64 {libdir}', img21], capture_output=True)
miss = {}; users = 0
for root, _, fs in os.walk(libdir):
    for f in fs:
        p = os.path.join(root, f)
        try:
            if not f.endswith('.so') and 'bin' not in root: continue
            e = ELFFile(open(p, 'rb')); dyn = e.get_section_by_name('.dynamic')
            if dyn is None or not any(t.entry.d_tag == 'DT_NEEDED' and t.needed == 'libui.so' for t in dyn.iter_tags()): continue
            users += 1; s = e.get_section_by_name('.dynsym')
            need = {x.name for x in s.iter_symbols() if x['st_shndx'] == 'SHN_UNDEF' and x.name} & e21
            gone = need - e11
            if gone: miss[f] = sorted(gone)
        except Exception: pass
print('DP21 libs needing libui.so:', users, '; of them using a symbol DP21 libui exports but DP11 libui does NOT:', len(miss))
allm = sorted({s for v in miss.values() for s in v}); print('distinct missing symbols:', len(allm))
for f, v in sorted(miss.items()): print(' ', f, len(v), v[:6])
print('first 40 missing:', allm[:40])
