# Windows PVR feeds

Use an entry with `"format": "windows-x64-pvr"` in addons.json only after the source repository and stable release assets are public and cleared for distribution. Leave shared add-ons unchanged.

The builder expects two release assets named `<id>-<version>-Kodi21-windows-x64.zip` and `<id>-<version>-Kodi22-windows-x64.zip` on the same tag. The tag may start with v. The builder verifies the GitHub digest, add-on ID, version, Windows x64 platform, library path and PVR API. Each version-specific directory serves the standard `<id>-<version>.zip` name.

Run `python -m unittest -v test_pvr_feeds` for offline checks. Test a fresh install and an upgrade of the repository add-on on both Kodi versions before promoting the branch. The repository add-on must be updated to 1.1.0 to discover these directories.
