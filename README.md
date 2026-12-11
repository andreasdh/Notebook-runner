# Notebook-runner: Jupyter i nettleseren

**Elevlenke: <https://andreasdh.github.io/Notebook-runner/>**

Dette er en JupyterLite-side der Python kjører rett i nettleseren til eleven. Elevene trenger ingen installasjon, ingen konto og ingen innlogging. Det finnes ingen server som kjører koden. Nettstedet er bare statiske filer på GitHub Pages, og Python lastes ned og kjøres i nettleseren med WebAssembly.

Ferdig installert: numpy, scipy, matplotlib, pandas (med Excel-støtte), sympy, ipywidgets, RDKit og py3Dmol.

## For elever

1. Åpne lenken over og klikk på en notatbok.
2. Klikk i en kodecelle og trykk **Shift + Enter** for å kjøre den.
3. **Last ned arbeidet før du går:** File → Download. Det du gjør, lagres bare i nettleseren på maskinen du sitter på.

## For lærere

### Legge til en notatbok

1. Gå til mappen [`content`](content) her på GitHub.
2. Velg **Add file → Upload files** og dra inn .ipynb-filen.
3. Trykk **Commit changes**.

GitHub bygger siden på nytt automatisk. Følg med under fanen **Actions**. Når jobben **deploy** har grønn hake, er den nye notatboken ute.

Samtidig kjører jobben **test** alle notatbøkene i en nettleser. Blir den rød, gir minst én celle feil. Klikk på jobben og se under «Kjør alle notatbøkene» for å finne hvilken. Siden publiseres uansett, så en rød test stopper ikke elevene. Oppgaveceller som elevene skal fylle ut, gir ingen feil så lenge de bare inneholder kommentarer.

Forsiden lages automatisk:

- Første overskrift (`# ...`) i notatboken blir tittelen på forsiden.
- Første avsnitt under overskriften blir beskrivelsen.
- Notatbøkene sorteres etter filnavn. Start filnavnene med tall (`05_...`) for å styre rekkefølgen.
- Forsiden har tre seksjoner. Notatbøker som ligger rett i `content`, kommer under **Kjemiske beregninger**. Notatbøker i [`content/eksperimenter`](content/eksperimenter) kommer under **Eksperimenter**, og de i `content/laerer` under **For lærere**. Last opp notatboken til riktig mappe for å få den i riktig seksjon.
- Lager du en ny undermappe, blir den en ny seksjon. Navnet på seksjonen settes i [`forside.json`](forside.json). Der endrer du også tittelen og undertittelen på forsiden.

Notatbøker laget i vanlig Jupyter fungerer som de er. Du trenger ikke endre kjernen.

### Tom notatbok til egne data

[`tom_notatbok.ipynb`](content/tom_notatbok.ipynb) er en tom notatbok der elevene kan analysere egne måledata. Den har bibliotekene importert og nyttige kodebiter nederst: lese CSV fra norsk Excel (semikolon og desimalkomma), lese Excel-filer, plotte, tilpasse en rett linje og regne gjennomsnitt og standardavvik.

Elevene laster opp sin egen fil via *Alle filer → Upload* på forsiden. Filen havner i samme mappe som den tomme notatboken, så den leses med bare filnavnet, for eksempel `pd.read_csv("malinger.csv", sep=";", decimal=",")`. Elevene bør bruke **File → Save Notebook As…** først, slik at den tomme notatboken blir liggende urørt.

Direkte lenke: <https://andreasdh.github.io/Notebook-runner/notebooks/index.html?path=tom_notatbok.ipynb>

### Titrering med egne målinger

[`eksperimenter/titrering.ipynb`](content/eksperimenter/titrering.ipynb) er laget for å analysere en titrering klassen har gjort selv. Elevene skriver inn konsentrasjonen av natronluten, volumet av syren, en liste med endepunkter (én verdi per parallell) og eventuelt lister med volum og målt pH. Notatboken regner ut gjennomsnittlig endepunkt, standardavvik og konsentrasjonen av syren, tegner titrerkurven og finner det bratteste punktet på kurven. Tallene som står der, er eksempeltall som elevene bytter ut.

Direkte lenke: <https://andreasdh.github.io/Notebook-runner/notebooks/index.html?path=eksperimenter/titrering.ipynb>

### Datafiler

Legg datafiler i [`content/data`](content/data). En notatbok i `content` leser dem med en relativ sti, for eksempel `pd.read_csv("data/minfil.csv")`. En notatbok i en undermappe, som `eksperimenter`, må gå én mappe opp først: `pd.read_csv("../data/minfil.csv")`. Se [`03_reaksjonsfart.ipynb`](content/03_reaksjonsfart.ipynb).

### Lenke rett til én notatbok

Bytt ut filnavnet på slutten:

```
https://andreasdh.github.io/Notebook-runner/notebooks/index.html?path=02_titrerkurve.ipynb
```

For en notatbok i en undermappe: `?path=laerer/test_av_pakker.ipynb`.

### Test før timen

Åpne **Test at alt virker** (`content/laerer/test_av_pakker.ipynb`) og kjør alle cellene. Hver celle skal skrive OK.

### Legge til flere Python-pakker

Pakkene står i [`environment.yml`](environment.yml).

- **Pakker som er kompilert for nettleseren** (de fleste vitenskapelige pakker) må finnes i kanalen [emscripten-forge 6x](https://prefix.dev/channels/@emscripten-forge/6x). Rene Python-pakker fra [conda-forge](https://conda-forge.org/packages/) fungerer også. Legg dem til under `dependencies`.
- **Rene Python-pakker som bare finnes på PyPI** legges under `pip:`. Pip-pakkenes avhengigheter installeres ikke automatisk, så de må stå under `dependencies`.

Hver pakke gjør at elevene må laste ned mer første gang de åpner en notatbok. Loggen fra bygget på GitHub (Actions → siste kjøring → build → «Vis hvor mye elevene må laste ned») viser hvor stor siden er.

Hvis bygget feiler etter at du har lagt til en pakke, finnes den sannsynligvis ikke for nettleseren. Fjern den igjen.

## Begrensninger og ting å vite

- **Lagring.** Filene elevene endrer, lagres i nettleserens lokale lagring (IndexedDB). De følger ikke med til en annen maskin eller en annen nettleser, og de forsvinner hvis nettleserdata slettes eller eleven bruker privat vindu. Be elevene laste ned notatboken på slutten av økten.
- **Når du oppdaterer en notatbok.** En elev som allerede har åpnet og lagret notatboken, ser sin egen lagrede kopi. Eleven får den nye versjonen ved å slette kopien sin under *Alle filer* på forsiden. Lager du en ny versjon midt i et opplegg, er det tryggest å gi den et nytt filnavn.
- **Første oppstart tar tid.** Python og alle pakkene er omtrent 70 MB, og alt lastes ned første gang en notatbok åpnes. De største er Python selv (ca. 22 MB), SciPy (ca. 10 MB), RDKit (ca. 8 MB) og matplotlib (ca. 7 MB). Etterpå ligger filene i nettleserens hurtigbuffer, og neste notatbok starter på noen sekunder. Hvis en hel klasse åpner siden samtidig på samme nett, kan det gå tregt. La elevene åpne lenken helt i starten av timen.
- **Ytelse.** Python i nettleseren er tregere enn på en vanlig installasjon. For beregninger på vgs-nivå merkes det sjelden.
- **Internett fra Python.** Kode som henter data fra nettet (for eksempel PubChemPy) virker som regel ikke, fordi nettleseren ikke gir Python vanlig nettverkstilgang.
- **3D-visning.** py3Dmol henter visningsprogrammet 3Dmol.js fra et åpent CDN. Det krever internett, men ingen innlogging.
- **Nettlesere.** Nyere versjoner av Chrome, Edge, Firefox og Safari fungerer. Det går på iPad, men det er tungvint å skrive kode der.
- **Personvern.** Koden og filene elevene lager, blir i nettleseren og sendes ikke til noen server. GitHub Pages leverer bare de statiske filene, og GitHub registrerer IP-adresser slik alle nettsteder gjør.

## Slik er det bygget

| Fil | Hva den gjør |
|---|---|
| `content/` | Notatbøkene og datafilene elevene ser |
| `environment.yml` | Python-pakkene elevene får i nettleseren |
| `forside.json` | Tekstene på forsiden |
| `scripts/lag_forside.py` | Lager forsiden ut fra notatbøkene i `content` |
| `scripts/test_notatboker.py` | Kjører alle notatbøkene i en nettleser og melder fra om feil |
| `jupyter-lite.json`, `overrides.json` | Innstillinger for JupyterLite (navn, linjenumre i kodeceller) |
| `.github/build-environment.yml` | Verktøyene som bygger siden (ikke det elevene får) |
| `.github/workflows/deploy.yml` | Bygger og publiserer siden ved hver endring |

Siden bygges med [JupyterLite](https://jupyterlite.readthedocs.io/) og Python-kjernen [xeus-python](https://github.com/jupyter-xeus/xeus-python) via [jupyterlite-xeus](https://jupyterlite-xeus.readthedocs.io/). Oppsettet bygger på malen [jupyterlite/xeus-lite-demo](https://github.com/jupyterlite/xeus-lite-demo) (BSD-3-Clause).

### Bygge lokalt (valgfritt)

Krever [micromamba](https://mamba.readthedocs.io/en/latest/installation/micromamba-installation.html).

```bash
micromamba create -f .github/build-environment.yml
micromamba activate build-env
jupyter lite build --contents content --output-dir dist
python scripts/lag_forside.py --innhold content --ut dist
cd dist && python -m http.server
```

Åpne <http://localhost:8000>.

### Første gangs oppsett av repoet

GitHub Pages må være satt opp til å publisere fra GitHub Actions: **Settings → Pages → Source: GitHub Actions**.
