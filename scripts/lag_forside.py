"""Lager forsiden (index.html) for JupyterLite-nettstedet.

Skriptet leser alle notatbøkene i innholdsmappen og lager en side med én
lenke per notatbok. Tittelen hentes fra første overskrift (# ...) i
notatboken, og beskrivelsen fra første avsnitt under overskriften.
Teksten på siden styres av forside.json.

Kjøres av GitHub Actions etter "jupyter lite build":

    python scripts/lag_forside.py --innhold content --ut dist
"""

import argparse
import html
import json
import os
import re
from pathlib import Path
from urllib.parse import quote


def les_innstillinger(sti):
    standard = {
        "tittel": "Python i nettleseren",
        "undertittel": "",
        "mapper": {"": "Notatbøker"},
        "skjul_mapper": [],
    }
    if sti.exists():
        standard.update(json.loads(sti.read_text(encoding="utf-8")))
    return standard


def rens_markdown(tekst):
    tekst = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", tekst)        # bilder
    tekst = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", tekst)    # lenker
    tekst = re.sub(r"<[^>]+>", "", tekst)                     # html-tagger
    tekst = re.sub(r"[*_`]", "", tekst)
    tekst = re.sub(r"\$([^$]*)\$", r"\1", tekst)              # enkel LaTeX
    return " ".join(tekst.split())


def kort_ned(tekst, maks=200):
    if len(tekst) <= maks:
        return tekst
    kuttet = tekst[:maks].rsplit(" ", 1)[0]
    return kuttet.rstrip(".,;:") + " …"


def info_om_notatbok(sti):
    tittel = sti.stem.replace("_", " ")
    beskrivelse = ""
    try:
        nb = json.loads(sti.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return tittel, beskrivelse

    for celle in nb.get("cells", []):
        if celle.get("cell_type") != "markdown":
            continue
        kilde = celle.get("source", "")
        if isinstance(kilde, list):
            kilde = "".join(kilde)
        linjer = kilde.splitlines()
        avsnitt = []
        fant_tittel = False
        for linje in linjer:
            ren = linje.strip()
            if not fant_tittel and ren.startswith("# "):
                tittel = rens_markdown(ren[2:])
                fant_tittel = True
                continue
            if ren.startswith("#"):
                if avsnitt:
                    break
                continue
            if not ren:
                if avsnitt:
                    break
                continue
            if ren.startswith(("<div", "</div", ">")):
                if avsnitt:
                    break
                continue
            avsnitt.append(ren)
        if avsnitt:
            beskrivelse = kort_ned(rens_markdown(" ".join(avsnitt)))
        break
    return tittel, beskrivelse


def finn_notatboker(innhold, skjul):
    grupper = {}
    for sti in sorted(innhold.rglob("*.ipynb")):
        rel = sti.relative_to(innhold)
        if any(del_.startswith(".") for del_ in rel.parts):
            continue
        toppmappe = rel.parts[0] if len(rel.parts) > 1 else ""
        if toppmappe in skjul:
            continue
        grupper.setdefault(toppmappe, []).append(rel)
    return grupper


CSS = """
:root {
  --tekst: #1f2933;
  --dempet: #52606d;
  --kant: #d9e2ec;
  --flate: #ffffff;
  --bakgrunn: #f5f7fa;
  --aksent: #0b7a75;
  --aksent-mork: #075e5a;
  --varsel-flate: #fff8e6;
  --varsel-kant: #f0b429;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  color: var(--tekst);
  background: var(--bakgrunn);
  line-height: 1.5;
}
main { max-width: 760px; margin: 0 auto; padding: 2.5rem 1.25rem 3rem; }
h1 { font-size: 2rem; margin: 0 0 0.25rem; }
.undertittel { color: var(--dempet); margin: 0 0 1.75rem; font-size: 1.1rem; }
.varsel {
  background: var(--varsel-flate);
  border-left: 4px solid var(--varsel-kant);
  border-radius: 6px;
  padding: 0.9rem 1.1rem;
  margin-bottom: 2rem;
}
.varsel p { margin: 0.25rem 0; }
h2 { font-size: 1.2rem; margin: 2rem 0 0.75rem; color: var(--dempet); text-transform: uppercase; letter-spacing: 0.04em; }
ul.notatboker { list-style: none; padding: 0; margin: 0; display: grid; gap: 0.75rem; }
a.kort {
  display: block;
  background: var(--flate);
  border: 1px solid var(--kant);
  border-radius: 8px;
  padding: 1rem 1.2rem;
  text-decoration: none;
  color: inherit;
  transition: border-color 0.15s, box-shadow 0.15s;
}
a.kort:hover, a.kort:focus-visible {
  border-color: var(--aksent);
  box-shadow: 0 2px 8px rgba(11, 122, 117, 0.15);
  outline: none;
}
.kort .navn { font-weight: 600; font-size: 1.08rem; color: var(--aksent-mork); }
.kort .beskrivelse { color: var(--dempet); margin-top: 0.2rem; }
footer { margin-top: 2.5rem; padding-top: 1.25rem; border-top: 1px solid var(--kant); color: var(--dempet); font-size: 0.95rem; }
footer a { color: var(--aksent-mork); }
"""


def lag_html(innstillinger, grupper, repo_url):
    deler = []
    rekkefolge = [""] + sorted(m for m in grupper if m != "")
    mappenavn = innstillinger["mapper"]
    for mappe in rekkefolge:
        if mappe not in grupper:
            continue
        overskrift = mappenavn.get(mappe, mappe.replace("_", " ").capitalize())
        kort = []
        for rel in grupper[mappe]:
            tittel, beskrivelse = info_om_notatbok(INNHOLD / rel)
            lenke = "notebooks/index.html?path=" + quote(rel.as_posix())
            besk = f'<div class="beskrivelse">{html.escape(beskrivelse)}</div>' if beskrivelse else ""
            kort.append(
                f'<li><a class="kort" href="{lenke}">'
                f'<div class="navn">{html.escape(tittel)}</div>{besk}</a></li>'
            )
        deler.append(
            f"<h2>{html.escape(overskrift)}</h2>\n"
            f'<ul class="notatboker">\n' + "\n".join(kort) + "\n</ul>"
        )

    kildekode = f' · <a href="{html.escape(repo_url)}">Kildekode og lærerveiledning</a>' if repo_url else ""
    tittel = html.escape(innstillinger["tittel"])
    undertittel = html.escape(innstillinger["undertittel"])

    return f"""<!DOCTYPE html>
<html lang="nb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{tittel}</title>
<link rel="icon" href="icon-120x120.png">
<!-- JupyterLite leser denne konfigurasjonen fra forsiden. Ikke fjern den. -->
<script id="jupyter-config-data" type="application/json" data-jupyter-lite-root=".">
{{}}
</script>
<style>{CSS}</style>
</head>
<body>
<main>
<h1>{tittel}</h1>
<p class="undertittel">{undertittel}</p>
<div class="varsel">
<p><strong>Husk å laste ned arbeidet ditt.</strong> Det du skriver, lagres bare i denne nettleseren på denne maskinen.
Velg <strong>File → Download</strong> før du går.</p>
<p>Første gang du åpner en notatbok, tar det litt tid før Python er klar. Neste gang går det raskere.</p>
</div>
{chr(10).join(deler)}
<footer>
<a href="tree/index.html">Alle filer</a> · <a href="lab/index.html">Åpne i JupyterLab</a>{kildekode}
</footer>
</main>
</body>
</html>
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--innhold", default="content", type=Path)
    parser.add_argument("--ut", default="dist", type=Path)
    parser.add_argument("--innstillinger", default="forside.json", type=Path)
    args = parser.parse_args()

    INNHOLD = args.innhold
    innstillinger = les_innstillinger(args.innstillinger)
    grupper = finn_notatboker(INNHOLD, set(innstillinger["skjul_mapper"]))

    repo_url = ""
    if os.environ.get("GITHUB_REPOSITORY"):
        server = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
        repo_url = f"{server}/{os.environ['GITHUB_REPOSITORY']}#readme"

    side = lag_html(innstillinger, grupper, repo_url)
    (args.ut / "index.html").write_text(side, encoding="utf-8")
    antall = sum(len(v) for v in grupper.values())
    print(f"Skrev {args.ut / 'index.html'} med {antall} notatbøker.")
