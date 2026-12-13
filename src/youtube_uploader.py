import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def _obter_servico_youtube():
    client_id = os.getenv("YT_CLIENT_ID")
    client_secret = os.getenv("YT_CLIENT_SECRET")
    refresh_token = os.getenv("YT_REFRESH_TOKEN")

    if not all([client_id, client_secret, refresh_token]):
        raise RuntimeError(
            "Defina YT_CLIENT_ID, YT_CLIENT_SECRET e YT_REFRESH_TOKEN no .env ou Secrets."
        )

    creds = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=SCOPES,
    )
    creds.refresh(Request())
    return build("youtube", "v3", credentials=creds)


def _formatar_metadados(titulo: str, descricao: str, tags: list[str], eh_short: bool) -> dict:
    titulo_limpo = titulo.strip()

    if eh_short:
        if "#shorts" not in titulo_limpo.lower():
            # Limite do YouTube é 100 caracteres; reserva espaço para " #Shorts"
            titulo_limpo = f"{titulo_limpo[:91].strip()} #Shorts"
        if "#shorts" not in descricao.lower():
            descricao = f"{descricao}\n\n#Shorts #motivacao #relacionamento".strip()
        if "Shorts" not in tags:
            tags = ["Shorts"] + tags
    else:
        titulo_limpo = titulo_limpo[:100]

    return {
        "snippet": {
            "title": titulo_limpo,
            "description": descricao[:5000],
            "tags": tags[:15],
            "categoryId": "22",  # 22 = Pessoas e blogs (bom para motivação/relacionamento)
            "defaultLanguage": "pt-BR",
        },
        "status": {
            "privacyStatus": os.getenv("YT_PRIVACY_STATUS", "public"),
            "selfDeclaredMadeForKids": False,
        },
    }


def fazer_upload_youtube(
    caminho_arquivo: str,
    titulo: str,
    descricao: str = "",
    tags: list[str] | None = None,
    eh_short: bool = True,
) -> str | None:
    """
    Envia o vídeo para o YouTube via upload resumível e retorna o video_id.
    Retorna None em caso de erro de cota ou falha na API.
    """
    youtube = _obter_servico_youtube()
    body = _formatar_metadados(titulo, descricao, tags or [], eh_short)

    media = MediaFileUpload(
        caminho_arquivo,
        mimetype="video/mp4",
        chunksize=5 * 1024 * 1024,  # 5 MB por bloco
        resumable=True,
    )

    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
    )

    try:
        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                print(f"    Upload: {int(status.progress() * 100)}%")

        video_id = response.get("id")
        print(f"    Publicado com sucesso! https://youtu.be/{video_id}")
        return video_id

    except HttpError as e:
        if e.resp.status == 403 and "quotaExceeded" in str(e):
            print("    [AVISO] Cota diária da API do YouTube atingida.")
        else:
            print(f"    [ERRO API] {e}")
        return None