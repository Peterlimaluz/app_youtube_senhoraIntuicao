import os
import random
import yt_dlp
from src.database import ja_processado, registrar_video
from typing import Any

TEMP_DIR = "temp"
PLATAFORMA_BUSCA = "nicho_yt"

TERMOS_PADRAO = [
    "frases motivacionais shorts",
    "conselhos de relacionamento shorts",
    "reflexão sobre relacionamento",
    "motivação disciplina e foco shorts",
    "frases de dedicação e sucesso",
    "desenvolvimento pessoal motivação shorts",
]


def _obter_termos() -> list[str]:
    termos_env = os.getenv("NICHO_TERMOS", "").strip()
    if termos_env:
        return [t.strip() for t in termos_env.split(",") if t.strip()]
    return TERMOS_PADRAO


def _opcoes_base(cookies_file: str | None = None) -> Any:
    opts: dict[str, Any] = {
        "quiet": True,
        "no_warnings": True,
        "ignoreerrors": True,
    }
    if cookies_file and os.path.exists(cookies_file):
        opts["cookiefile"] = cookies_file
    return opts


def buscar_videos_nicho(
    max_videos: int = 2,
    resultados_por_busca: int = 15,
    duracao_min: int = 10,
    duracao_max: int = 180,
    cookies_file: str | None = None,
) -> list[dict]:
    """
    Sorteia termos do nicho, busca vídeos dentro da faixa de duração
    e retorna apenas os que ainda não estão no historico.json.
    """
    termos = _obter_termos()
    random.shuffle(termos)

    opts = _opcoes_base(cookies_file)
    opts.update({
        "extract_flat": True,
    })

    selecionados = []

    with yt_dlp.YoutubeDL(opts) as ydl:
        for termo in termos:
            if len(selecionados) >= max_videos:
                break

            query = f"ytsearch{resultados_por_busca}:{termo}"
            info = ydl.extract_info(query, download=False)
            if not info or "entries" not in info:
                continue

            for entry in info["entries"]:
                if len(selecionados) >= max_videos:
                    break
                if not entry:
                    continue

                video_id = entry.get("id")
                video_url = entry.get("url") or entry.get("webpage_url")
                titulo = entry.get("title") or f"Motivação {video_id}"
                duracao = entry.get("duration") or 0

                # Ignora lives, vídeos sem ID/duração ou fora da faixa
                if not video_id or not video_url or entry.get("is_live"):
                    continue
                if not (duracao_min <= duracao <= duracao_max):
                    continue

                # Trava de duplicidade
                if ja_processado(PLATAFORMA_BUSCA, video_id):
                    continue

                selecionados.append({
                    "plataforma": PLATAFORMA_BUSCA,
                    "id": video_id,
                    "titulo": titulo,
                    "url": video_url,
                    "termo": termo,
                })

    return selecionados


def baixar_video_nicho(video: dict, cookies_file: str | None = None) -> str | None:
    """
    Baixa o vídeo selecionado para a pasta temp/ em MP4 e registra no histórico.
    """
    os.makedirs(TEMP_DIR, exist_ok=True)
    plataforma = video["plataforma"]
    video_id = video["id"]
    caminho_saida = os.path.join(TEMP_DIR, f"{plataforma}_{video_id}.%(ext)s")

    opts = _opcoes_base(cookies_file)
    opts.update({
        "format": "bv*+ba/b",
        "outtmpl": caminho_saida,
        "merge_output_format": "mp4",
        "js_runtimes": {"node": {}},
        "extractor_args": {
            "youtube": {
                "player_client": ["tv", "web"],
            }
        },
    })

    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(video["url"], download=True)
        if not info:
            return None

        arquivo_final = ydl.prepare_filename(info)
        base, _ = os.path.splitext(arquivo_final)
        if os.path.exists(f"{base}.mp4"):
            arquivo_final = f"{base}.mp4"

        registrar_video(
            plataforma=plataforma,
            video_id=video_id,
            titulo=video["titulo"],
            url=video["url"],
            status="baixado",
        )
        return arquivo_final