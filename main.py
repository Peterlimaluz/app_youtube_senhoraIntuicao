import os
import shutil
from dotenv import load_dotenv

from src.database import contar_uploads_hoje, registrar_video
from src.monitor_perfis import listar_novos_videos, baixar_video
from src.buscador_nicho import buscar_videos_nicho, baixar_video_nicho
from src.analisador_video import analisar_video
from src.youtube_uploader import fazer_upload_youtube

load_dotenv()

TEMP_DIR = "temp"


def limpar_pasta_temp():
    """Remove qualquer arquivo residual da pasta temp/."""
    if not os.path.exists(TEMP_DIR):
        return
    for nome in os.listdir(TEMP_DIR):
        caminho = os.path.join(TEMP_DIR, nome)
        try:
            if os.path.isfile(caminho) or os.path.islink(caminho):
                os.unlink(caminho)
            elif os.path.isdir(caminho):
                shutil.rmtree(caminho)
        except Exception as e:
            print(f"[AVISO] Não foi possível remover {caminho}: {e}")


def processar_e_publicar(video: dict, caminho_arquivo: str) -> bool:
    """
    Analisa o vídeo com ffprobe, faz o upload no YouTube, atualiza o histórico
    e apaga o arquivo temporário.
    """
    try:
        info_video = analisar_video(caminho_arquivo)
        eh_short = info_video["eh_short"]
        print(
            f" -> Analisado: {info_video['duracao']}s "
            f"({info_video['largura']}x{info_video['altura']}) | "
            f"Formato: {info_video['formato'].upper()}"
        )

        tags = ["motivacao", "relacionamento", "dedicacao", "reflexao"]
        if video.get("termo"):
            tags.append(video["termo"])

        descricao = (
            f"{video['titulo']}\n\n"
            "Inscreva-se no canal para mais reflexões diárias sobre relacionamento, "
            "disciplina e motivação."
        )

        yt_id = fazer_upload_youtube(
            caminho_arquivo=caminho_arquivo,
            titulo=video["titulo"],
            descricao=descricao,
            tags=tags,
            eh_short=eh_short,
        )

        if yt_id:
            registrar_video(
                plataforma=video["plataforma"],
                video_id=video["id"],
                titulo=video["titulo"],
                url=video["url"],
                status="postado",
            )
            return True

        registrar_video(
            plataforma=video["plataforma"],
            video_id=video["id"],
            titulo=video["titulo"],
            url=video["url"],
            status="erro_upload",
        )
        return False

    except Exception as e:
        print(f"    [ERRO] Falha ao processar {video['id']}: {e}")
        return False

    finally:
        if caminho_arquivo and os.path.exists(caminho_arquivo):
            os.remove(caminho_arquivo)


def executar_agente():
    max_dia = int(os.getenv("MAX_UPLOADS_DIA", "5"))
    max_execucao = int(os.getenv("MAX_UPLOADS_POR_EXECUCAO", "2"))
    limite_checagem = int(os.getenv("MAX_VIDEOS_POR_CHECAGEM", "5"))
    cookies = os.getenv("COOKIES_FILE")

    uploads_hoje = contar_uploads_hoje()
    vagas_dia = max_dia - uploads_hoje

    if vagas_dia <= 0:
        print(f"[LIMITE] Cota diária atingida ({uploads_hoje}/{max_dia} uploads hoje). Encerrando.")
        return

    vagas_agora = min(vagas_dia, max_execucao)
    enviados_agora = 0
    print(f"[INÍCIO] Uploads hoje: {uploads_hoje}/{max_dia} | Vagas nesta execução: {vagas_agora}")

    try:
        # 1. PRIORIDADE 1: Seus perfis (TikTok e Instagram)
        perfis = [
            ("tiktok", os.getenv("TIKTOK_PROFILE_URL", "")),
            ("instagram", os.getenv("INSTAGRAM_PROFILE_URL", "")),
        ]

        for plataforma, url in perfis:
            if enviados_agora >= vagas_agora or not url:
                continue

            print(f"\n[{plataforma.upper()}] Verificando novos vídeos...")
            novos = listar_novos_videos(plataforma, url, limite=limite_checagem, cookies_file=cookies)
            print(f"[{plataforma.upper()}] Encontrados {len(novos)} vídeo(s) novo(s).")

            for video in novos:
                if enviados_agora >= vagas_agora:
                    break
                print(f" -> Baixando {video['id']}...")
                caminho = baixar_video(video, cookies_file=cookies)
                if caminho and processar_e_publicar(video, caminho):
                    enviados_agora += 1

        # 2. PRIORIDADE 2: Busca automática por nicho (se ainda houver vaga)
        restantes = vagas_agora - enviados_agora
        if restantes > 0:
            print(f"\n[NICHO] Buscando até {restantes} vídeo(s) de relacionamento/motivação...")
            videos_nicho = buscar_videos_nicho(max_videos=restantes, cookies_file=cookies)

            for video in videos_nicho:
                if enviados_agora >= vagas_agora:
                    break
                print(f" -> Baixando {video['id']} ({video['termo']})...")
                caminho = baixar_video_nicho(video, cookies_file=cookies)
                if caminho and processar_e_publicar(video, caminho):
                    enviados_agora += 1

        print(f"\n[FIM] Execução concluída. Novos uploads realizados: {enviados_agora}")

    finally:
        limpar_pasta_temp()


if __name__ == "__main__":
    executar_agente()