import argparse
import os
import shutil
from dotenv import load_dotenv

from src.analisador_video import analisar_video
from src.capturador_tiktok import capturar_proximo_video_oficial, preparar_video_para_shorts
from src.config_loader import carregar_config
from src.database import (
    contar_uploads_hoje,
    descricao_ja_usada,
    listar_titulos_recentes,
    registrar_upload_tiktok,
    titulo_ja_usado,
)
from src.gerador_metadados import gerar_titulo_e_descricao_unicos
from src.youtube_uploader import fazer_upload_youtube

load_dotenv()

TEMP_DIR = "temp"


def limpar_pasta_temp():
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


def executar_agente(dry_run: bool = False):
    cfg = carregar_config()
    canal_nome = cfg["canal"]["nome"]
    max_shorts = int(cfg["limites"].get("max_shorts_dia", 3))
    shorts_hoje = contar_uploads_hoje(formato="shorts")

    print(f"[INÍCIO] {canal_nome} (Cross-Post Oficial TikTok -> YouTube Shorts)")
    print(f"[COTA HOJE] Shorts: {shorts_hoje}/{max_shorts}")

    if shorts_hoje >= max_shorts:
        print("[LIMITE] Meta diária de Shorts já atingida. Encerrando.")
        return

    try:
        video = capturar_proximo_video_oficial(cfg)
        if not video:
            print("[AVISO] Nenhum vídeo inédito disponível no momento. Encerrando.")
            return

        tid = video["tiktok_id"]
        legenda_original = video["legenda_original"]
        titulos_recentes = listar_titulos_recentes(limite=40)

        titulo = None
        descricao_unica = None
        for _ in range(3):
            t_cand, d_cand = gerar_titulo_e_descricao_unicos(legenda_original, titulos_recentes)
            if t_cand and d_cand and not titulo_ja_usado(t_cand) and not descricao_ja_usada(d_cand):
                titulo, descricao_unica = t_cand, d_cand
                break
            if t_cand:
                titulos_recentes.append(t_cand)

        if not titulo or not descricao_unica:
            print("[BLOQUEADO] Não foi possível gerar título/descrição únicos (verifique GEMINI_API_KEY / GROQ_API_KEY).")
            return

        saida_final = os.path.join(TEMP_DIR, f"senhora_intuicao_{tid}.mp4")
        print(f" -> Preparando vídeo {tid} para YouTube Shorts (1080x1920)...")
        pronto = preparar_video_para_shorts(video["caminho_bruto"], saida_final, cfg)
        if not pronto:
            return

        info = analisar_video(pronto)
        print(f" -> Vídeo pronto: {info['duracao']}s ({info['largura']}x{info['altura']}) | Título: {titulo}")

        meta_cfg = cfg["metadados"]
        rodape = meta_cfg.get("descricao_rodape", "").strip()
        descricao_final = f"{descricao_unica}\n\n{rodape}".strip()
        tags = list(meta_cfg.get("tags_base", []))

        if dry_run:
            print(f"[DRY-RUN] Vídeo pronto em {pronto}. Upload ignorado.")
            return

        yt_id = fazer_upload_youtube(
            caminho_arquivo=pronto,
            titulo=titulo,
            descricao=descricao_final,
            tags=tags,
            eh_short=True,
            cfg=cfg,
        )

        registrar_upload_tiktok(
            tiktok_id=tid,
            url_tiktok=video["url_tiktok"],
            frase_original=legenda_original,
            titulo=titulo,
            descricao_unica=descricao_unica,
            status="postado" if yt_id else "erro_upload",
            youtube_id=yt_id,
        )

    finally:
        if not dry_run:
            limpar_pasta_temp()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Agente oficial Senhora Intuição (TikTok -> YouTube Shorts)")
    parser.add_argument("--modo", default="short")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    executar_agente(dry_run=args.dry_run)
