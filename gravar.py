# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["kokoro>=0.9.4", "soundfile>=0.12.1", "numpy"]
# ///
"""Grava os 15 pontos do guia do Sitio Burle Marx em mp3, no proprio Mac.

Uso, de dentro desta pasta: uv run gravar.py [voz]
Voz padrao: pf_dora. Outra: pm_alex. Na primeira vez baixa o modelo aberto Kokoro-82M.
"""
import json, pathlib, sys
import numpy as np, soundfile as sf
from kokoro import KPipeline

voz = sys.argv[1] if len(sys.argv) > 1 else "pf_dora"
aqui = pathlib.Path(__file__).resolve().parent
saida = aqui / "audio"
saida.mkdir(exist_ok=True)
fala = KPipeline(lang_code="p", repo_id="hexgrad/Kokoro-82M")
pausa = np.zeros(int(24000 * 0.45), dtype="float32")

for ponto in json.loads((aqui / "narracao.json").read_text("utf-8")):
    partes = []
    for linha in ponto["text"].split("\n"):
        for r in fala(linha, voice=voz, speed=0.95):
            if r.audio is not None:
                partes.append(np.asarray(r.audio, dtype="float32"))
        partes.append(pausa)
    som = np.concatenate(partes)
    som = som / max(1e-6, float(np.abs(som).max())) * 0.9
    arq = saida / f"{ponto['id']}.mp3"
    sf.write(arq, som, 24000, format="MP3")
    print(f"{arq.name}: {len(som)/24000:.0f} s, {arq.stat().st_size//1024} KB")
