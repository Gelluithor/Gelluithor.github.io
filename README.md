# gelluithor.dev

Website of the projects by Gelluithor: https://gelluithor.dev

- [CARACAL](https://gelluithor.dev/caracal/) – digital signage for Raspberry Pi 4/5 and PCs
- [CARACAL Fleet](https://gelluithor.dev/fleet/) – central management of CARACAL screens
- [Elenvar](https://gelluithor.dev/elenvar/) – management and monitoring of Hikvision NVRs and cameras
- [Tirnix](https://gelluithor.dev/tirnix/) – terminal UI for monitoring and diagnosing Linux systems
- [Mirian](https://gelluithor.dev/mirian/) – self-hosted panel for your own Bitcoin node (Bitcoin Core + electrs), also as Mirian OS

Static HTML, no build step. Demo videos (`media/`) are made from the GIFs in each project's repository; the fonts in `fonts/` are licensed under the SIL Open Font License.

Guides are in `guides/`. The version numbers on all pages, the list in `news/` and the RSS feed come from the GitHub releases: `.github/workflows/releases.yml` runs `tools/update.py` every day and commits the changes. To publish a new release on the site at once, run the workflow by hand (*Actions → Versions and news from releases → Run workflow*).
