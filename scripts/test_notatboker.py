"""Kjører alle notatbøkene på den bygde siden i en ekte nettleser.

Skriptet starter en lokal webserver for den bygde siden, åpner hver
notatbok i JupyterLite, kjører alle cellene og melder fra om celler som
gir feil. Det brukes av GitHub Actions etter hvert bygg:

    python scripts/test_notatboker.py --side dist --innhold content

Krever Playwright:  pip install playwright && python -m playwright install chromium
"""

import argparse
import asyncio
import functools
import http.server
import json
import os
import sys
import threading
import time
from pathlib import Path
from urllib.parse import quote

from playwright.async_api import async_playwright

PORT = 8765

KJOR_ALLE = """
async () => {
  const app = window.jupyterapp;
  const panel = app.shell.currentWidget;
  await panel.context.ready;
  await panel.sessionContext.ready;
  const start = performance.now();
  const kernel = panel.sessionContext.session && panel.sessionContext.session.kernel;
  const kjerne = kernel ? kernel.name : null;
  await app.commands.execute('notebook:run-all-cells');
  const sekunder = (performance.now() - start) / 1000;
  const feil = [];
  const typer = {};
  panel.content.widgets.forEach((celle, i) => {
    if (celle.model.type !== 'code') return;
    for (const ut of celle.model.outputs.toJSON()) {
      if (ut.output_type === 'error') {
        feil.push({celle: i, navn: ut.ename, verdi: ut.evalue});
      }
      for (const mime of Object.keys(ut.data || {})) {
        typer[mime] = (typer[mime] || 0) + 1;
      }
      if (ut.output_type === 'stream') {
        typer['stream:' + ut.name] = (typer['stream:' + ut.name] || 0) + 1;
      }
    }
  });
  return {kjerne, sekunder, feil, typer};
}
"""

DOM_SJEKK = """
() => ({
  bilder: document.querySelectorAll('.jp-OutputArea-output img').length,
  glidebrytere: document.querySelectorAll('.widget-slider, .jupyter-widgets.widget-slider').length,
  lerret_3d: document.querySelectorAll('.jp-OutputArea-output canvas').length,
})
"""


class StilleHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def start_server(mappe):
    handler = functools.partial(StilleHandler, directory=str(mappe))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def gjor_appen_tilgjengelig(side):
    """Lar testen styre JupyterLite. Endrer bare kopien som testes."""
    sti = side / "jupyter-lite.json"
    config = json.loads(sti.read_text(encoding="utf-8"))
    config.setdefault("jupyter-config-data", {})["exposeAppInBrowser"] = "true"
    sti.write_text(json.dumps(config, indent=2), encoding="utf-8")


async def test_en(nettleser, url, rel):
    side = await nettleser.new_page(viewport={"width": 1200, "height": 900})
    konsoll = []
    side.on("console", lambda m: konsoll.append(m.text) if m.type == "error" else None)
    t0 = time.time()
    await side.goto(url + "notebooks/index.html?path=" + quote(rel))
    await side.wait_for_function(
        "() => window.jupyterapp && window.jupyterapp.shell.currentWidget"
        " && window.jupyterapp.shell.currentWidget.sessionContext",
        timeout=120_000,
    )
    resultat = await side.evaluate(KJOR_ALLE)
    await side.wait_for_timeout(3000)  # gi widgets og 3D-visning tid til å tegne
    resultat["dom"] = await side.evaluate(DOM_SJEKK)
    resultat["totalt"] = round(time.time() - t0, 1)
    resultat["konsollfeil"] = konsoll[:5]
    await side.close()
    return resultat


async def main(side, innhold):
    notatboker = sorted(
        p.relative_to(innhold).as_posix()
        for p in innhold.rglob("*.ipynb")
        if not any(d.startswith(".") for d in p.relative_to(innhold).parts)
    )
    gjor_appen_tilgjengelig(side)
    server = start_server(side)
    url = f"http://127.0.0.1:{PORT}/"
    antall_feil = 0
    async with async_playwright() as p:
        chrome = os.environ.get("CHROME_PATH")
        nettleser = await p.chromium.launch(executable_path=chrome) if chrome else await p.chromium.launch()
        for rel in notatboker:
            try:
                r = await test_en(nettleser, url, rel)
            except Exception as e:  # tidsavbrudd o.l.
                antall_feil += 1
                print(f"FEIL  {rel}: {type(e).__name__}: {str(e)[:300]}")
                continue
            status = "OK  " if not r["feil"] else "FEIL"
            print(f"{status}  {rel}  (kjerne: {r['kjerne']}, kjøring: {r['sekunder']:.1f} s, totalt: {r['totalt']} s)")
            print(f"      utdata: {r['typer']}")
            print(f"      på siden: {r['dom']}")
            for f in r["feil"]:
                print(f"      celle {f['celle']}: {f['navn']}: {f['verdi']}")
            if r["konsollfeil"]:
                print(f"      konsollfeil: {r['konsollfeil']}")
            antall_feil += len(r["feil"])
        await nettleser.close()
    server.shutdown()
    print()
    print("Alle notatbøker kjørte uten feil." if antall_feil == 0 else f"{antall_feil} feil funnet.")
    return antall_feil


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--side", default="dist", type=Path)
    parser.add_argument("--innhold", default="content", type=Path)
    args = parser.parse_args()
    sys.exit(1 if asyncio.run(main(args.side, args.innhold)) else 0)
