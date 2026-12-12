#!/usr/bin/env python3
"""Interfaccia web locale: carica una foto, StreetCLIP ipotizza, Ember spiega i meta.
Avvio: OPENROUTER_API_KEY=... python app.py  ->  http://127.0.0.1:7860
"""
import os, subprocess, sys, json, tempfile
import gradio as gr
from teacher import lesson

def analyze(image):
    if image is None:
        return "Carica prima una foto.", ""
    out = subprocess.run([sys.executable, "geolocate.py", image],
                         capture_output=True, text=True)
    result = json.loads(out.stdout.strip().splitlines()[-1])
    top = result["top"]
    hypothesis = ", ".join(f"{t['country']} {t['pct']}%" for t in top)
    ranking = "\n".join(f"{i+1}. {t['country']} — {t['pct']}%" for i, t in enumerate(top))
    return ranking, lesson(image, hypothesis)

demo = gr.Interface(
    fn=analyze,
    inputs=gr.Image(type="filepath", label="Foto da geolocalizzare"),
    outputs=[gr.Textbox(label="StreetCLIP: paesi probabili"),
             gr.Textbox(label="Ember: lezione sui meta")],
    title="GeoTeacher — IA insegnante di GeoGuessr",
    description="StreetCLIP ipotizza il paese, Muse Ember 1.1 spiega i meta. "
                "Da usare per allenarsi dopo i round, non durante le partite.",
)
if __name__ == "__main__":
    demo.launch()
