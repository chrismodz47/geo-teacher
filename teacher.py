#!/usr/bin/env python3
"""Insegnante GeoGuessr con Muse Ember 1.1 gratuito via OpenRouter.
Uso: OPENROUTER_API_KEY=... python teacher.py foto.jpg "Brasile 6.2%, Paraguay 7.7%"
La chiave si crea gratis su openrouter.ai (Keys -> Create Key), senza carta.
"""
import base64, json, mimetypes, os, sys, urllib.request

PROMPT = """Sei un insegnante di GeoGuessr esperto. Guarda la foto e spiega in italiano, in modo chiaro e concreto:
1. Gli indizi visibili (meta): lato di guida, linee stradali, bollard/delineatori, pali e cavi, architettura, vegetazione e suolo, lingua/scritte, veicoli e targhe, meta dell'auto Google se presente.
2. Quale paese/regione indicano e perché, distinguendo indizi forti da deboli.
3. Cosa potrebbe confondere (paesi simili) e come distinguerli.
Un modello visivo (StreetCLIP) ha ipotizzato: {hypothesis}. Valuta se gli indizi confermano o smentiscono questa ipotesi, senza fidarti ciecamente.
Chiudi con la tua ipotesi migliore e un livello di fiducia. Massimo 350 parole."""

def lesson(path, hypothesis):
    key = os.environ["OPENROUTER_API_KEY"]
    mime = mimetypes.guess_type(path)[0] or "image/jpeg"
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    body = {"model": "meta/muse-ember-1.1:free", "messages": [{"role": "user", "content": [
        {"type": "text", "text": PROMPT.format(hypothesis=hypothesis)},
        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}}]}]}
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)["choices"][0]["message"]["content"]

if __name__ == "__main__":
    print(lesson(sys.argv[1], sys.argv[2]))
