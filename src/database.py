import json
import os
from datetime import datetime

DB_PATH = os.path.join("data", "historico.json")


def _garantir_arquivo():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    if not os.path.exists(DB_PATH):
        with open(DB_PATH, "w", encoding="utf-8") as f:
            json.dump({"videos": {}}, f, indent=2, ensure_ascii=False)


def carregar_historico() -> dict:
    _garantir_arquivo()
    with open(DB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def salvar_historico(dados: dict):
    _garantir_arquivo()
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)


def ja_processado(plataforma: str, video_id: str) -> bool:
    dados = carregar_historico()
    chave = f"{plataforma}_{video_id}"
    return chave in dados["videos"]


def registrar_video(plataforma: str, video_id: str, titulo: str, url: str, status: str = "baixado"):
    dados = carregar_historico()
    chave = f"{plataforma}_{video_id}"
    dados["videos"][chave] = {
        "plataforma": plataforma,
        "video_id": video_id,
        "titulo": titulo,
        "url": url,
        "status": status,
        "atualizado_em": datetime.now().isoformat(),
    }
    salvar_historico(dados)

def contar_uploads_hoje() -> int:
    dados = carregar_historico()
    hoje = datetime.now().strftime("%Y-%m-%d")
    total = 0
    for item in dados.get("videos", {}).values():
        if item.get("status") == "postado" and item.get("atualizado_em", "").startswith(hoje):
            total += 1
    return total