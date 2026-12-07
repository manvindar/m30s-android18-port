# Android 18 Beta 1: pinned official sources (checked 2026-12-07)

Android 18 Beta 1 exists. Google ships it as **binaries only**; no AOSP source branch or tag for it exists yet.

## Evidence
- Release notes: https://developer.android.com/about/versions/18/release-notes ("Android 18 Beta 1 (December 2026)", API level 38)
- GSI page: https://developer.android.com/about/versions/18/gsi-release-notes (build DP21.261120.006, 2026-12-03, security patch 2026-11)
- Pixel factory images: https://developer.android.com/about/versions/18/download (same build)
- AOSP manifest (`git ls-remote https://android.googlesource.com/platform/manifest`): newest release branches are `android-17.0.0_r2` and `android17-qpr2-release`; there is no `android-18*` branch or tag.

## Pinned input used for the port (non-GMS GSI)
| Item | Value |
| --- | --- |
| File | aosp_arm64-exp-DP21.261120.006-17058340-99bc845a.zip |
| URL | https://dl.google.com/developers/android/daifuku/images/gsi/aosp_arm64-exp-DP21.261120.006-17058340-99bc845a.zip |
| SHA-256 (Google) | 99bc845a703ec20671bf2281b60d9b7197eb87d30f045ea7312cb2fc7c069ff1 |
| Size | 1175761602 bytes |

Not used: the GMS GSI (`gsi_gms_arm64-*`, Early Access GMS licence). The GSI download page carries a click-through licence; the owner should confirm the terms are acceptable before any redistribution (this repo redistributes nothing).

## Pixel factory images (not used yet)
Same build DP21.261120.006, e.g. akita (Pixel 8a) 3995117439 bytes, SHA-256 48d4dbeefe96abf1b09f077fd7f79d627d400587ca1cbe802e58743b641f5d9c. Useful later as a Pixel-layer donor, as in the Android 17 work.
