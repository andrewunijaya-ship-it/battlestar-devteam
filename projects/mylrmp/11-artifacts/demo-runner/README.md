# MyLRMP scripted demo runner (Playwright)

Drives the local demo site `http://127.0.0.1:8000` through the RACUN flow with real clicks (no passwords typed: the
demo account buttons on the sign-in page are used). See `README.md` from the runner for the full text.

- `MULA-DEMO.cmd` (BM+EN), `MULA-DEMO-MELAYU.cmd`, `MULA-DEMO-ENGLISH.cmd`, `MULA-DEMO-CINA.cmd` (Chinese captions,
  UI untouched) — 23 steps, 23/23 passing in headless run.
- `MULA-DEMO-PEMBENTANG.cmd` — stops on each screen, Enter to continue.
- Flags: `--lang=ms|en|zh`, `--step`, `--dwell=ms`, `--peranan=<role>`, `--servis=daftar|kuiri|label|keputusan|fi|bayaran|audit|penuh`.
- `TUKAR-UI.cmd a|b|c|m` — switch the working copy to the ADMIN variant branch (m = mega + stepper) and open the module page.
- `ui-tiga.mjs` — screenshots the three ADMIN variants (used for `../admin-ui-tiga/`).

Desktop launcher: `BUKA-VARIAN-DEMO.cmd` (also at `C:\Users\Admin\Desktop\BUKA-VARIAN-DEMO.cmd`) auto-cds into the demo runner, shows the a/b/c/m variant menu with annotations, then runs `TUKAR-UI.cmd <choice> --no-open` and opens the ADMIN module page in the browser.

Requirements: Node 26, playwright ^1.66 (Chrome channel), `php artisan serve` on port 8000.
