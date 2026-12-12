#!/usr/bin/env python3
"""Prototipo GeoAI: StreetCLIP zero-shot -> paesi probabili da una foto.
Uso: ./venv/bin/python geolocate.py foto.jpg [foto2.jpg ...]
"""
import sys, time, json
import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

COUNTRIES = [
 "Italy","France","Spain","Portugal","Germany","Austria","Switzerland","Netherlands",
 "Belgium","United Kingdom","Ireland","Denmark","Norway","Sweden","Finland","Iceland",
 "Poland","Czechia","Slovakia","Hungary","Romania","Bulgaria","Greece","Croatia",
 "Serbia","Bosnia and Herzegovina","Montenegro","North Macedonia","Albania","Slovenia",
 "Estonia","Latvia","Lithuania","Ukraine","Belarus","Russia","Turkey","Georgia",
 "Faroe Islands","Malta","Cyprus","Luxembourg","Andorra","Monaco","Moldova",
 "United States","Canada","Mexico","Guatemala","Costa Rica","Panama","Colombia",
 "Ecuador","Peru","Brazil","Bolivia","Paraguay","Chile","Argentina","Uruguay",
 "Morocco","Tunisia","Algeria","Egypt","Senegal","Ghana","Nigeria","Kenya","Uganda",
 "Tanzania","Rwanda","Ethiopia","South Africa","Botswana","Namibia","Lesotho",
 "Eswatini","Madagascar","Mozambique","Zambia","Zimbabwe","Angola","Mali",
 "Saudi Arabia","United Arab Emirates","Qatar","Jordan","Israel","Lebanon","Oman",
 "India","Nepal","Sri Lanka","Bangladesh","Thailand","Vietnam","Cambodia","Laos",
 "Malaysia","Singapore","Indonesia","Philippines","Japan","South Korea","Taiwan",
 "China","Mongolia","Kazakhstan","Kyrgyzstan","Uzbekistan","Pakistan","Bhutan",
 "Australia","New Zealand","Fiji","Papua New Guinea","Vanuatu","Samoa","Tonga",
]
TEMPLATES = [
 "a street view photo in {}",
 "a photo taken in {}",
 "a rural road in {}",
 "a city street in {}",
]

def main(paths):
    t0 = time.time()
    model = CLIPModel.from_pretrained("geolocal/StreetCLIP")
    model.eval()
    # quantizzazione dinamica int8: piu leggero e veloce su CPU
    model = torch.quantization.quantize_dynamic(model, {torch.nn.Linear}, dtype=torch.qint8)
    proc = CLIPProcessor.from_pretrained("geolocal/StreetCLIP")
    print(f"[modello pronto in {time.time()-t0:.0f}s]", file=sys.stderr)

    # embedding testuali: media dei template per paese
    with torch.no_grad():
        text_feats = []
        for c in COUNTRIES:
            inp = proc(text=[t.format(c) for t in TEMPLATES], return_tensors="pt", padding=True)
            f = model.get_text_features(**inp).pooler_output
            f = f / f.norm(dim=-1, keepdim=True)
            text_feats.append(f.mean(0))
        text_feats = torch.stack(text_feats)
        text_feats = text_feats / text_feats.norm(dim=-1, keepdim=True)

        for path in paths:
            t1 = time.time()
            img = Image.open(path).convert("RGB")
            inp = proc(images=img, return_tensors="pt")
            f = model.get_image_features(**inp).pooler_output
            f = f / f.norm(dim=-1, keepdim=True)
            sims = (f @ text_feats.T)[0]
            probs = torch.softmax(sims * 30, dim=0)  # temperatura per % leggibili
            top = torch.topk(probs, 5)
            print(json.dumps({
                "file": path,
                "seconds": round(time.time() - t1, 1),
                "top": [{"country": COUNTRIES[i], "pct": round(float(p) * 100, 1)}
                        for p, i in zip(top.values, top.indices)],
            }, ensure_ascii=False))

if __name__ == "__main__":
    main(sys.argv[1:])
