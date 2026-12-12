# GeoTeacher — IA insegnante di GeoGuessr

Carichi una foto, **StreetCLIP** ipotizza i paesi più probabili e **Muse Ember 1.1**
(gratuito via OpenRouter) spiega i meta da insegnante: bollard, linee stradali,
architettura, vegetazione, scritte, lato di guida.

Pensato per allenarsi **dopo** i round, analizzando gli screenshot. Non usarlo
durante le partite: GeoGuessr vieta l'assistenza AI in tempo reale.

## Come provarlo in locale

Serve Python 3.10+.

```bash
git clone <questo-repo>
cd geo-teacher
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Crea una chiave gratuita su [openrouter.ai](https://openrouter.ai)
(Keys → Create Key, nessuna carta, circa 50 richieste gratis al giorno), poi:

```bash
export OPENROUTER_API_KEY=la-tua-chiave     # Windows: set OPENROUTER_API_KEY=...
python app.py
```

Apri http://127.0.0.1:7860 e carica una foto. Al primo avvio scarica StreetCLIP
(circa 1,6 GB); poi ogni analisi richiede pochi secondi su CPU.

## Solo da terminale

```bash
python geolocate.py foto.jpg
python teacher.py foto.jpg "Brasile 6.2%, Paraguay 7.7%"
```

## Come funziona

- `geolocate.py` — StreetCLIP (`geolocal/StreetCLIP`, quantizzato int8) confronta
  la foto con circa 130 paesi e restituisce i 5 più probabili.
- `teacher.py` — manda foto e ipotesi a Muse Ember 1.1 gratuito
  (`meta/muse-ember-1.1:free`) e riceve la lezione sui meta in italiano.
- `app.py` — interfaccia web locale con Gradio.

## Limiti onesti

StreetCLIP è un istinto visivo, non un oracolo: su paesaggi generici sbaglia
continente. L'insegnante serve proprio a confermare o smentire le sue ipotesi
con gli indizi. La quota gratuita di Ember è limitata al giorno.
