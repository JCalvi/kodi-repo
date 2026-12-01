# JCalvi Kodi Repository

Install and update ABC iView+ and future Kodi add-ons by JCalvi.

## Install in Kodi

Kodi 21 or later is recommended for [ABC iView+](https://github.com/JCalvi/plugin.video.abc_iviewjc).

1. Install the [SlyGuy repository](https://www.matthuisman.nz/2020/02/slyguy-kodi-repository.html) or make sure `script.module.slyguy` is already installed.
2. Download the repository ZIP from the [JCalvi Kodi Repository](https://jcalvi.github.io/kodi-repo/) page.
3. In Kodi, open **Add-ons → Install from zip file** and select the downloaded repository ZIP. Kodi requires **Unknown sources** for this one-time installation.
4. Open **Add-ons → Install from repository → JCalvi Kodi Repository → Video add-ons → ABC iView+** and select **Install**.
5. Open **ABC iView+** from **Video add-ons**.

## Automatic updates

In Kodi, set **Settings → System → Add-ons → Updates** to **Install updates automatically**. Once a new version is available in the JCalvi Kodi Repository, Kodi can install it during its regular update checks.

If you previously installed ABC iView+ directly from a ZIP and Kodi does not pick up a future update, open the add-on’s information screen and select the version from **JCalvi Kodi Repository**.

## Publishing

The GitHub Pages workflow rebuilds the catalog on pushes to this repository’s `main` branch. After publishing a release in an add-on repository, run **Publish Kodi repository** from the Actions tab to refresh the catalog.

To add a future add-on, register its Kodi ID and its JCalvi GitHub repository in `addons.json`. The upstream release needs a tag that matches the version in its `addon.xml` (an optional `v` prefix is accepted), plus an attached Kodi ZIP named `<addon-id>-<version>.zip`. The workflow verifies the GitHub asset digest and the ZIP manifest before deploying the catalog.
