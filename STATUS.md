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
