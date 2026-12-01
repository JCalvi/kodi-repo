# JCalvi Kodi Repository

Install and update ABC iView+ and future Kodi add-ons by JCalvi.

## Install in Kodi

1. Open the [repository download page](https://jcalvi.github.io/kodi-repo/) and download the repository ZIP.
2. In Kodi, open **Add-ons → Install from zip file** and select the ZIP. Kodi requires **Unknown sources** for this one-time install.
3. Open **Install from repository → JCalvi Kodi Repository → Video add-ons → ABC iView+**. ABC iView+ also requires the [SlyGuy repository](https://www.matthuisman.nz/2020/02/slyguy-kodi-repository.html) or its `script.module.slyguy` dependency.
4. To have Kodi install future versions automatically, select **Install updates automatically** under **Settings → System → Add-ons → Updates**.

Use Kodi 21 or later for ABC iView+. If you previously installed ABC iView+ directly from a ZIP, select the version from JCalvi Kodi Repository in the add-on's information screen if Kodi does not pick up a future update automatically.

## Publishing

The GitHub Pages workflow rebuilds the catalog on pushes to this repository’s `main` branch. After publishing a release in an add-on repository, run **Publish Kodi repository** from the Actions tab to refresh the catalog.

To add a future add-on, register its Kodi ID and its JCalvi GitHub repository in `addons.json`. The upstream release needs a tag that matches the version in its `addon.xml` (an optional `v` prefix is accepted), plus an attached Kodi ZIP named `<addon-id>-<version>.zip`. The workflow verifies the GitHub asset digest and the ZIP manifest before deploying the catalog.
