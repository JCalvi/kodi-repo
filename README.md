# JCalvi Kodi Repository

Install and update ABC iView+ and MediaPortal PVR Standalone Client by JCalvi.

## Install in Kodi

Kodi 21 or later is recommended for [ABC iView+](https://github.com/JCalvi/plugin.video.abc_iviewjc).

1. Install the [SlyGuy repository](https://www.matthuisman.nz/2020/02/slyguy-kodi-repository.html) or make sure `script.module.slyguy` is already installed.
2. In Kodi, open **Settings → File manager → Add source**. Enter `https://jcalvi.github.io/kodi-repo/` and name it **JCalvi**.
3. Open **Add-ons → Install from zip file → JCalvi** and select the repository ZIP. Kodi requires **Unknown sources** for this one-time installation.
4. Open **Add-ons → Install from repository → JCalvi Kodi Repository → Video add-ons → ABC iView+** and select **Install**.
5. Open **ABC iView+** from **Video add-ons**.

You can also download the repository ZIP from the [JCalvi Kodi Repository page](https://jcalvi.github.io/kodi-repo/) and select it from local storage in step 3.

## MediaPortal PVR Standalone Client

For Windows x64 on Kodi 21 Omega or Kodi 22 Piers, install repository version 1.1.0 or newer, then choose **Install from repository → JCalvi Kodi Repository → PVR clients → MediaPortal PVR Standalone Client**. SlyGuy is not required for this PVR add-on. The repository selects the appropriate binary for your Kodi major version.

Version 1.0.9 fixes automatic private .NET 10 Core and Desktop Runtime provisioning and removes unused private copies when system-wide .NET is available. Back up your existing profile before upgrading; optional Setup TV live preview requires compatible x64 DirectShow decoders. See the [user guide, release notes and corresponding source](https://github.com/JCalvi/pvr.mediaportal.standalone) for setup. Stop any other TV server using the same tuner. Existing MediaPortal 2.5 users can follow the [MediaPortal migration guide](https://github.com/JCalvi/pvr.mediaportal.standalone/blob/main/GUIDE.md#moving-from-mediaportal-25).

## Automatic updates

In Kodi, set **Settings → System → Add-ons → Updates** to **Install updates automatically**. Once a new version is available in the JCalvi Kodi Repository, Kodi can install it during its regular update checks.

To check immediately, open **Add-ons**, press **Left** to open the sidebar, and choose **Check for updates**. If Kodi still shows the previous version, open **ABC iView+ → Information → Versions** and select the version from **JCalvi Kodi Repository** if it is listed. If the repository refresh fails, retry later and check Kodi’s log for `repository.jcalvi` or `jcalvi.github.io` errors.

See the [ABC iView+ documentation](https://github.com/JCalvi/plugin.video.abc_iviewjc#account-linking) for account linking, Watchlist, Continue Watching and Library Integration, and the [release notes](https://github.com/JCalvi/plugin.video.abc_iviewjc/releases) for version changes.

## Publishing

The GitHub Pages workflow rebuilds the catalog on pushes to this repository’s `main` branch and can also be run manually via **Publish Kodi repository**. There is no scheduled polling.

ABC iView+ requests a catalog refresh after the release workflow verifies the stable release ZIP. In the [ABC iView+ repository’s Actions secrets](https://github.com/JCalvi/plugin.video.abc_iviewjc/settings/secrets/actions), set `KODI_CATALOG_DISPATCH_TOKEN` to a fine-grained GitHub token limited to **JCalvi/kodi-repo** with **Actions: Read and write**. To test or retry the handoff without releasing a new version, run **Kodi release** on the ABC iView+ repository’s `main` branch and check the **Publish Kodi repository** run here. For add-ons without a dispatch setup, use **Publish Kodi repository** manually.

To add a future add-on, register its Kodi ID and its JCalvi GitHub repository in `addons.json`. For Windows binary add-ons, supply `kodi_versions` and assets named `<addon-id>-<version>-Kodi21-windows-x64.zip` and `<addon-id>-<version>-Kodi22-windows-x64.zip`. The standalone client also requires the corresponding source archive and matching source revision in its package. The upstream release needs a tag that matches the version in its `addon.xml` (an optional `v` prefix is accepted), plus an attached Kodi ZIP named `<addon-id>-<version>.zip`. The workflow verifies the GitHub asset digest and the ZIP manifest before deploying the catalog.
