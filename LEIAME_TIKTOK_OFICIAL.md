# Senhora Intuição — Cross-Post Oficial (@senhoraintuicao -> YouTube Shorts)

## O que este pacote faz
1. **Fonte exclusiva:** captura apenas os vídeos publicados em `https://www.tiktok.com/@senhoraintuicao` (zero perfis de terceiros).
2. **Ordem cronológica (mais antigos primeiro):** percorre o histórico dela do vídeo mais antigo até o mais recente.
3. **Blindagem total contra repetição:** bloqueia IDs já usados, posts de fotos (não-vídeo), frases/legendas parecidas (`>= 72%` de similaridade), títulos repetidos e descrições repetidas.
4. **Títulos e descrições únicos com IA:** usa Gemini (com fallback gratuito para Groq) para criar título e descrição exclusivos a partir da legenda real de cada post.
5. **Controle de áudio no `config/nicho.json`:** `"manter_audio_original": true` sobe com o áudio original dela; se quiser trocar automaticamente por trilhas livres de `assets/musicas/`, basta alterar para `false`.

## Como aplicar
1. Extraia o `.zip` na raiz do repositório `app_youtube_senhoraIntuicao` (sobrescrevendo `main.py`, `requirements.txt`, `config/nicho.json`, `.github/workflows/rodar_agente.yml` e `src/`).
2. Faça `git add . && git commit -m "Ativa cross-post oficial TikTok Senhora Intuicao" && git push`.
3. Dispare um teste manual em **Actions → Agente Senhora Intuição → Run workflow**.
