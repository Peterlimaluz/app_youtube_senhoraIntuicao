import os
import random
import unicodedata
from typing import Any
import yt_dlp
from src.database import ja_processado, registrar_video

TEMP_DIR = "temp"
PLATAFORMA_BUSCA = "nicho_tt"

TERMOS_PADRAO = [
    "motivacao",
    "frasesmotivacionais",
    "relacionamento",
    "disciplina",
    "reflexao",
    "desenvolvimentopessoal",
]


def _normalizar_tag(texto: str) -> str:
    sem_acento = "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )
    return sem_acento.replace("#", "").replace(" ", "").strip().lower()


def _montar_url_fonte(termo: str) -> str:
    termo = termo.strip()
    if termo.startswith("http://") or termo.startswith("https://"):
        return termo
    if termo.startswith("@"):
        return f"https://www.tiktok.com/{termo}"
    return f"https://www.tiktok.com/tag/{_normalizar_tag(termo)}"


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
    Sorteia hashtags/perfis do nicho no TikTok, busca vídeos dentro da faixa de duração
    e retorna apenas os que ainda não estão no historico.json.
    """
    termos = _obter_termos()
    random.shuffle(termos)

    opts = _opcoes_base(cookies_file)
    opts.update({
        "extract_flat": True,
        "playlistend": resultados_por_busca,
    })

    selecionados = []

    with yt_dlp.YoutubeDL(opts) as ydl:
        for termo in termos:
            if len(selecionados) >= max_videos:
                break

            url_fonte = _montar_url_fonte(termo)
            info = ydl.extract_info(url_fonte, download=False)
            if not info or "entries" not in info:
                continue

            for entry in info["entries"]:
                if len(selecionados) >= max_videos:
                    break
                if not entry:
                    continue

                video_id = str(entry.get("id") or "").strip()
                video_url = entry.get("url") or entry.get("webpage_url")
                titulo = (entry.get("title") or entry.get("description") or f"Motivação {video_id}").strip()
                duracao = entry.get("duration") or 0

                if not video_id or not video_url:
                    continue
                if duracao and not (duracao_min <= duracao <= duracao_max):
                    continue

                if ja_processado(PLATAFORMA_BUSCA, video_id):
                    continue

                selecionados.append({
                    "plataforma": PLATAFORMA_BUSCA,
                    "id": video_id,
                    "titulo": titulo[:90],
                    "url": video_url,
                    "termo": termo,
                })

    return selecionados


def baixar_video_nicho(video: dict, cookies_file: str | None = None) -> str | None:
    """
    Baixa o vídeo selecionado do TikTok para temp/ em MP4.
    Ignora carrosséis de fotos (arquivos sem vídeo) e registra no histórico.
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
    })

    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(video["url"], download=True)
        if not info:
            return None

        arquivo_final = ydl.prepare_filename(info)
        base, ext = os.path.splitext(arquivo_final)
        if os.path.exists(f"{base}.mp4"):
            arquivo_final = f"{base}.mp4"
            ext = ".mp4"

        # Trava para ignorar carrosséis de fotos (somente áudio)
        vcodec = info.get("vcodec")
        if vcodec == "none" or ext.lower() in {".mp3", ".m4a", ".wav", ".ogg"}:
            if os.path.exists(arquivo_final):
                os.remove(arquivo_final)
            registrar_video(
                plataforma=plataforma,
                video_id=video_id,
                titulo=video["titulo"],
                url=video["url"],
                status="ignorado_carrossel",
            )
            return None

        registrar_video(
            plataforma=plataforma,
            video_id=video_id,
            titulo=video["titulo"],
            url=video["url"],
            status="baixado",
        )
        return arquivo_final