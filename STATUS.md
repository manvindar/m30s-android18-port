# Status (2026-12-07)
- Source verified: official Beta 1 GSI exists and is downloadable (evidence/SOURCES.md). No AOSP source for Beta 1.
- Local build blocked: only ~3 GiB free on the build Mac and a very slow link; work runs in this repo's GitHub Actions (private) instead.
- GitHub Actions artifact upload is blocked by the account-wide storage quota (HAG-51), so CI results are read from job logs, not artifacts.
- Nothing built, nothing flashed, nothing booted.

## GSI inspection (CI run 47863592214, success, 2026-12-07)
- SHA-256 of gsi.zip matched the pin (99bc845a...9ff1).
- system.img: ext2/ext4 raw, 2105049088 B, `shared_blocks` set (read-only image); raw sha256 3fed8525ea7403f2e99689e1ef57774b3ff9c3a4e13627dbfa434390b3dfe047.
- build.id DP21.261120.006, incremental 17058340, built 2026-11-29, security_patch 2026-11-05.
- **Version strings inside the image read release=17, codename=DEV, sdk=37, sdk_full=37.2, preview_sdk=3801.** The image does not self-identify as "Android 18". Treat "Android 18 Beta 1" as the programme/page label for DP21 only; the platform API level is 37.x, so the A17 patch library is the right starting point. Not independently verified what Google calls it internally.
- vintf matrices present: 202404, 202504, 202604 (+ 7, 8). No vndk-34 dir.
- Nothing built, patched, flashed or booted yet.

## Build inputs gap (2026-12-07)
- `check_patches.py` is referenced in A17-BUILD.md but is not in the m30s-pixel-port repo; not run.
- `tools/img/build_a17.py` needs, besides the GSI: a LineageOS 23.2 donor GSI (`--donor`), Android 14 VNDK v30 files (`--vndk-dir`), an `--a14fs` dir from `make_a14fs.py`, Android SDK build-tools and e2fsprogs. Those are multi-GB local inputs, not available to CI or the 3 GiB-free Mac.
- So no image has been built; the port is NOT started beyond source verification and GSI inspection.

## First CI build attempt (run 47895370850 in manvindar/m30s-pixel-port-private-archive, branch a18-beta1) - FAILED
- All downloads, vendor image and the donor/VNDK/a14fs steps passed with the DP21 GSI. The system-image step failed at patch step 3 (libc/linkers/libui...): `tablet/tools/framework/patch_services_jar.py` asserts `('handler pattern', 0)`, i.e. the dex byte pattern it patches in services.jar is absent in DP21. The A17 DP11 patch does not apply to Beta 1 as is.
- No image was produced. Nothing booted or flashed.
- Next: dump DP21 services.jar in CI, find the changed handler code, adapt the pattern, rerun; further patches may fail after it.

## Blocker: DP21 libui has no HIDL gralloc mapper (2026-12-07, CI run 47906387314)
- services.jar HintManagerService patch adapted (tools/a18/patch_services_jar.py in the private archive repo, branch a18-beta1); it ran through in build 47899290447.
- Same build then failed at `patch_libui.py`: no `cmp w0,#0x23 ; b.gt` hits. Inspection of DP21 /system/lib64/libui.so: strings show only Gralloc4Mapper (60 hits) and Gralloc5Mapper (49); Gralloc2Mapper, Gralloc3Mapper, IMapper@2/@3 and android_get_device_api_level are absent (0 hits).
- The M30s vendor (Samsung, Android 10 base) only has HIDL gralloc mapper 2.1. A byte patch cannot restore code that no longer exists; the port needs a compatibility layer (not a patch). Later patches were not reached.
- Not built, not tested, not booted.

## Experiment: DP11 libui swap (HAG-52 option 1, 2026-12-08, CI-only, UNTESTED, not device-safe)
Archive repo branch a18-beta1, build-image.yml run 47911140740 (rerun after a SourceForge donor-download cut), overlay `tools/a18/overlay_libui.py`.
- DP11 libui pinned from the A17 GSI (same URL/SHA as the A17 build, d735a3b1...). Hashes: lib64 31830cbf48ce534f78854296cdd37a2268b8438ee31562016427e18933aaeaab, lib a42097a7ef2cc42fef330bfc30471d3bd11bd4240b425bf70b1ddd746e1d7fc8.
- Passed with DP11 libui (both bitnesses, swcodec copies): patch_libui, libc/linkers, libprocessgroup_setup, libmeminfo, libbinder, netd spawn, services.jar.
- libandroid_runtime budget-watcher patch: DP21 trampolines changed (the only same-target pair is unrelated code). SKIPPED, original kept (only Maps-style listener crash, not boot-critical). Not verified.
- STOP: tethering apex `netbpfload` unknown build 7cd92bd4f85fb2b5. Patch tables are per build: ~19 kernel-4.9 gate/sysctl sites by hand-matched disassembly; netd_updatable, service_connectivity, bluetooth, netd.o need the same.
- Not checked: libui(DP11) vs DP21 libgui/SurfaceFlinger ABI (needs a device boot).
No image produced, nothing flashed/booted/published.

## Static port analysis and CI build (HAG-52 option (a), 2026-12-08). UNTESTED, never booted, not device-safe
Workflow `port-sites.yml` (this repo, runs 47916880971..47925592576; scripts in `tools/a18/`, reference tools pinned from tb-x606v-android17@44cde4e under `tablet/`). No images were uploaded; builds ran in the private archive repo (branch `a18-beta1`).

### Exact input hashes (SHA-256, extracted from the pinned GSIs)
| binary | DP11.261016.003 (A17 tables matched) | DP21.261120.006 |
|---|---|---|
| netbpfload | ca1b12368362d4f1e990b5e8b1faf0386ba8c38bf6e8749ceab07b34e4f1ea44 | 7cd92bd4f85fb2b5e0aaa0f8bcc82ddd821ccb6087d4c3a5e0607f5779f7168e |
| libnetd_updatable.so | 686162d9cdb634f362a84a203a14e5c410c8c49e6727e5a7f6b16e6d47d482e4 | e9c32b2622e80054cd4cbc8ac8a2ef0b4111c2f3e642a87c5076de7e79e65042 |
| libservice-connectivity.so | 9d6de5cc8419c5f289d5d69d9c5c01ebdbfc93c1e3f3ae468b679f50b56b6f19 | 8b5a8f488942c86119f76e89eb6fc570ca166986c6b7380e15ead991cfff034b |
| libbluetooth_jni.so | e0ae3969c6dc2d606d384ebf5beed735e2ddd5f0ff6d1da674329fff1bee64e8 | c7914353d7a822510addf6864c66fbc9fe5f234e6b5814433fbeb829d0373dfe |
| netd.o | 1b2bb136a4de20830e92ed78d915edf0245f886a4c111526fdf63b6c1c798fa1 | 90e5f8ddc7ec06e348f42e727d5aa2b8c59daf35a5a1a5766560d57f66453848 |
The DP11 hashes matched the A17 patch tables, which confirms the extraction is faithful.

### Patch sites mapped DP11 -> DP21 (instruction windows with masked immediates, then read by hand; every declared branch target is asserted at patch time)
- netbpfload: 19 sites. 18 at identical addresses, 1 moved (0xaf10 -> 0xaf1c, identical 8-instruction context). No new kernel strings in this binary.
- libnetd_updatable: DP21 adds 3 kernel gates that throw "unsupported" (25Q4+ kernel < 5.10 at 0xa2e8, 26Q3+ < 5.15 at 0xa310, 27Q2+ < 6.1 at 0xa354, strings confirmed). Table: 0x99e4 nop, 0x9e48 and 0x9f64 skip as in A17, plus the 3 new gates skipped, 0xc12c and 0xc418 nop (the flag moved from offset 0x34 to 0x40). New gates are patched by analogy with the A17 gates; their behaviour on 4.9 is unverified.
- libservice-connectivity: 1 site (0xbdac), same shape as A17.
- libbluetooth_jni: 2 tbz pairs (0xc7d644/0xc7da04) and the SSP check (0xb0f894); targets verified.
- netd.o: pattern-based patch, ran without error in CI (no addresses).
Patch tools: `tools/a18/patch_binaries.py`, `patch_bluetooth.py` (archive repo), overlaid by the build workflow. Unknown hashes still stop the build (fail closed).
Not understood: netbpfload has a new kernel-version predicate near 0xa47c (accepts 4.9.0 and 4.14 explicitly). No gate was identified in it, but it was not read in full.

### libui (static, not a boot)
- DP21 libs needing libui.so: 28; symbols they use from DP21 libui that DP11 libui lacks: 0.
- DP11 libui (64-bit) undefined symbols: 223; 1 unresolved against DP21 libs (mapper@2.1 `IMapper::castFrom`). Cause: DP21 lacks `android.hardware.graphics.mapper@2.1.so` (64-bit) and, for 32-bit, allocator@2.0/3.0 and mapper@2.0/2.1/3.0. The build now adds these from the DP11 GSI (hashes in the CI log, run 47926269409).
- NOT checked: struct/vtable/field layout of GraphicBuffer, Fence, etc. between DP11 libui and DP21 libgui/SurfaceFlinger. Symbol presence does not prove ABI compatibility. Only a device boot can.

### CI builds (no upload; images discarded with the runner)
- Run 47922586722: all patches pass, system and vendor images built. e2fsck, size and sepolicy checks passed. system-a17-pixel.img 105cb14b0ff82a51f480154300fd427330a6851eb7ab2608e9c91df7926c6396.
- Run 47926269409 (with the added HIDL libs): same checks passed. system-a17-pixel.img 543b39899f8ab3e6e87875c56e55f1dec7f89e2c2bedf8c233b8166034c999ba, vendor-a17.img 06c601001dbe20e822cbd27326d5881a0c401adf55f698298cd73772410d668a. build.prop: ro.build.id=DP21.261120.006, sdk 37.
- The name `system-a17-pixel.img` is the A17 builder's file name, not a version claim.

### Skipped or substituted changes
- libandroid_runtime budget-watcher patch skipped (DP21 changed the natives): only affects apps that register a memory-budget listener.
- DP11 libui and its HIDL gralloc libs substituted for DP21's (experiment).
- No Pixel layer, kernel or publish step, as before.

## Static review of remaining risks (2026-12-08; workflow runs 47928226541, 47928717095, 47929202545, 47929801575). Static evidence only; says nothing about runtime
### netbpfload predicate near 0xa47c
It is a small function that reads the kernel major.minor (`ldrh [0x180f2]`, shifted left 16) and returns 1 when it is in a fixed list of long-term kernels, else 0. DP11 list: 4.4, 4.9, 4.14, 4.19, 5.4, 5.10, 5.15, 6.1, 6.6, 6.12, 6.18. DP21 list: the same plus 7.3 (`0x7030000`); the compare tree was only reshaped. 4.9 (`0x4090000`) is accepted in both builds (DP11 at 0xa500, DP21 at 0xa47c). So the diff adds no new rejection of 4.9. Not established: who consumes the return value (the callers I found call a different function at 0xa1dc).
### DP11 libui versus DP21 callers (symbols and sizes)
- 28 DP21 libs in /system/lib64 and the 5 DP21 /system/bin programs that load libui.so (surfaceflinger, cameraserver, virtual_camera, screencap, screenrecord) use no libui symbol that DP11 libui lacks (0 of 33).
- DP11 libui OBJECT symbols differ in size only for `com::android::graphics::libui::flags::flag_provider` vtable (48 -> 40 bytes); the GraphicBuffer, mapper and allocator vtables have equal sizes.
- Caller-side `new GraphicBuffer`: size 3376 at every site found in DP11 and DP21 libandroid and libandroid_runtime, and in DP21 surfaceflinger (surfaceflinger also shows a size-32 site that is a different object).
- Only in DP11 libui (45): all Gralloc2/3 mapper/allocator code, `Singleton<GraphicBufferAllocator>::getInstance`, an old Gralloc4/5 `lock` overload, the flag `require_gralloc4_or_newer`. Only in DP21 libui (2): new Gralloc4/5 `lock` overload. No DP21 caller references any of these.
- 140 of 474 shared functions have a different code size (GraphicBuffer ctor/dtor/reallocate/unflatten, GraphicBufferMapper, GraphicBufferAllocator, Gralloc5Mapper). That is DP21 behaviour that the DP11 build does not have: for example Gralloc5Mapper getters changed, GraphicBuffer destructor grew 648 -> 900 bytes.
### Unresolved
- Same symbol name does not mean same behaviour or same struct layout; field offsets inside GraphicBuffer used by inline caller code were not extracted. The equal 3376-byte size and equal vtable sizes are consistent with the same layout but do not prove it.
- Whether DP21 libgui/SurfaceFlinger call the DP11 libui in a way that works with the M30s HIDL mapper 2.1 is untested.
- libandroid_runtime budget patch skipped; netd_updatable's 3 new kernel gates patched by analogy.
### Practical next steps
1. Extract GraphicBuffer inline field offsets (e.g. mBufferMapper, mId, mGenerationNumber) from DP21 callers and DP11 libui to confirm layout (a few hours; still static).
2. Device boot by Pam with god's go: only way to test; needs a retrievable image, which the artifact quota blocks (a one-off approved download route would be needed, not decided here).
3. Otherwise stop and keep this as the evidence.

## Static check: GraphicBuffer field offsets (CI run 47930896997, tools/a18/review5.py; host-only, no device)
Inputs: DP11 libui (GSI d735a3b1...) vs DP21 libui and DP21 system image (GSI 99bc845a...). Method: objdump of every `android::GraphicBuffer::*` member in both libui builds; collect loads/stores off `this` (x0 + mov aliases). Caller side: DP21 binaries/libs with a GraphicBuffer ctor call, offsets used off the new object after the ctor.
- Members: DP11 48, DP21 49 (the extra one is only a PLT stub), 48 shared.
- 38 of 48 shared members touch identical `this` offsets/sizes. 10 differ: default ctor, AllocationRequest ctor, 5-arg ctor (DP11 only 0xc8 store), addDeathCallback (DP11 reads 0x28), flatten, initWithHandle, lockAsync, lockAsyncYCbCr, reallocate (DP21 writes 0x70), unflatten (DP21 inlines more init).
- NEW in DP21 only: accesses at 0x100 (byte read, 8-byte read, 16-byte write) and 0x110 (8-byte write), in default ctor, AllocationRequest ctor and unflatten. DP11 libui never touches 0x100/0x110. sizeof stays 3376 (offsets 0xd20/0xd28 are used by both), so DP21 put new state into space that DP11 treats as unused or part of something else. A DP21 binary that reads or writes 0x100/0x110 inline would see uninitialised data from DP11 libui ctors.
- DP11-only offset: -0x20 (flatten, a stack/frame read, not a layout difference).
- Caller side coverage: 20 binaries/libs reference the ctor; only 24 ctor call sites had a trackable object register. Inline offsets seen: 0x0, 0x8, 0xc (libandroid_servers, writes) and 0x70 (libandroid_preapex, read). All four offsets are also accessed by DP11 libui. None of the callers touched 0x100 or 0x110 in the scanned window (400 instructions after the ctor).
- NOT verified: inline accesses to GraphicBuffer reached through pointers that did not come from a ctor call in the same function (most of SurfaceFlinger/libgui use); what 0x100/0x110 hold (looks like an optional/flag plus a pointer or handle); whether any DP21 caller reads them; whether DP11 ctor/unflatten leave them zero (heap `new` does not zero). Instruction-pairing differences (ldp/stp widths) explain some of the diffs in the default ctor (0x10/0x20/0x30/0x40), not all were resolved by hand.

## Static trace: GraphicBuffer 0x100/0x110 (CI run 47931579457, tools/a18/review6.py; host-only)
- DP21 libui: 0x100..0x117 is one new 24-byte member, shaped like a libc++ std::string: ctor/default ctor/unflatten store 16+8 bytes at 0x100/0x110 after a helper call (Gralloc4Mapper::bufferDumpHelper path); the destructor tests bit 0 of the byte at 0x100 and frees through the pointer at 0x110. Only 4 libui functions touch it (default ctor, AllocationRequest ctor, unflatten, destructor).
- DP11 libui: no GraphicBuffer member touches any offset in 0xf8..0xd20 at all, so DP11 treats 0x100..0x117 as unused. Objects are still allocated at 3376 bytes by DP21 callers, so there is no overflow.
- Callers: 698 calls to GraphicBuffer members in 25 DP21 binaries/libs; the pointer register was traceable at 159 of them; 0 accessed 0x100/0x110. Broad net (any object, any ldr/str/ldp/stp with immediate #0x100 or #0x110): 0 in surfaceflinger, 0 in libgui.so (libsurfaceflinger.so not present as a separate file).
- Conclusion: no demonstrable mismatch for this field. DP21 code never touches it; DP11 libui never initialises or destroys it, which is harmless unless something reads it. No correction proposed.
- Limits: offsets reached through a computed base (add x,x,#0x100 or register offsets), accesses in the 539 untracked call sites, other libraries outside /system/bin and /system/lib64 (vendor, apex copies), and behaviour differences in the 10 differing members (wire format of unflatten/flatten, lock paths) remain unverified. Only a device boot can close this.
