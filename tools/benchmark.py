"""Mede a CLI real com fichas fictícias e sem persistir dados."""
import json
from pathlib import Path
import statistics
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
EXEMPLO = json.loads((ROOT / "exemplo.json").read_text(encoding="utf-8"))

for n in (1, 50, 200):
    entrada = json.dumps([EXEMPLO] * n).encode()
    duracoes = []
    for _ in range(5):
        inicio = time.perf_counter()
        resultado = subprocess.run(
            [sys.executable, str(ROOT / "app.py"), "-", "--coletanea", "--contagem"],
            input=entrada, capture_output=True, check=True,
        )
        duracoes.append((time.perf_counter() - inicio) * 1000)
        assert json.loads(resultado.stdout) == {"total_fichas": n}
    print(f"{n} fichas, {len(entrada)} bytes: mediana {statistics.median(duracoes):.2f} ms (5 processos)")
