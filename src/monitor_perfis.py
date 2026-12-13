import os
import yt_dlp
from src.database import ja_processado, registrar_video

TEMP_DIR = "temp"


def _opcoes_base(cookies_file: str | None = None) -> dict:
    opts = {
        "quiet": True,
        "no_warnings": True,
        "ignoreerrors": True,
    }
    if cookies_file and os.path.exists(cookies_file):
        opts["cookiefile"] = cookies_file
    return opts


def listar_novos_videos(plataforma: str, profile_url: str, limite: int = 5, cookies_file: str | None = None) -> list[dict]:
    if not profile_url:
        return []

    opts = _opcoes_base(cookies_file)
    opts.update({
        "extract_flat": True,
        "playlistend": limite,
    })

    novos = []
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(profile_url, download=False)
        if not info or "entries" not in info:
            return []

        for entry in info["entries"]:
            if not entry:
                continue

            video_id = entry.get("id")
            video_url = entry.get("url") or entry.get("webpage_url")
            titulo = entry.get("title") or f"Video {video_id}"

            if not video_id or not video_url:
                continue

            if ja_processado(plataforma, video_id):
                continue

            novos.append({
                "plataforma": plataforma,
                "id": video_id,
                "titulo": titulo,
                "url": video_url,
            })

    return novos


def baixar_video(video: dict, cookies_file: str | None = None) -> str | None:
    os.makedirs(TEMP_DIR, exist_ok=True)
    plataforma = video["plataforma"]
    video_id = video["id"]
    caminho_saida = os.path.join(TEMP_DIR, f"{plataforma}_{video_id}.%(ext)s")

    opts = _opcoes_base(cookies_file)
    opts.update({
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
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
        elif info.get("vcodec") == "none" or ext.lower() in (".mp3", ".m4a", ".wav"):
            if os.path.exists(arquivo_final):
                os.remove(arquivo_final)
            registrar_video(
                plataforma=plataforma,
                video_id=video_id,
                titulo=video["titulo"],
                url=video["url"],
                status="ignorado_sem_video",
            )
            print(f"    [IGNORADO] {video_id} é apenas áudio/carrossel de fotos.")
            return None