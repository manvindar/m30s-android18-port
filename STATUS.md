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
