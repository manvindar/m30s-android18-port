# Galaxy M30s Android 18 port

Experimental system port for Samsung Galaxy M30s SM-M307F, based on Google's Android 18 Beta 2 GSI, build DP21.261204.009. The same System image booted on one SM-M307F; Android Debug Bridge reported boot complete. Calls, data, Wi-Fi, camera, graphics and battery have not been systematically tested.

[Experimental Beta 2 release](https://github.com/manvindar/m30s-android18-port/releases/tag/v0.2-a18b2-experimental) contains a system-only installer limited to the exact boot and vendor hashes documented there. The revised installer itself has not been tested in recovery. The installed vendor's wider compatibility is unknown.

This port uses Android 17 compatibility components and has unreviewed graphics and security changes. The version property reports `17` despite the build ID matching Google's Android 18 Beta 2 release notes. Redistribution permissions for bundled components are unverified. See the release notes for constraints and checksums.

[STATUS.md](STATUS.md) contains historical Beta 1 investigation notes; its older statements about boot status refer to those earlier builds.
