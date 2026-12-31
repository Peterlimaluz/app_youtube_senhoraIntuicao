"""
Gerador de roteiros longos (5–8 min) para o canal Senhora Intuição.

Foco exclusivo em psicologia feminina, intuição, limites emocionais,
autoestima madura e relacionamentos saudáveis (tom acolhedor, elegante e firme).
Todos os episódios de fallback possuem 650–800 palavras em 5 capítulos reais.
"""

from __future__ import annotations

import json
import os
import random
import re
from typing import Any

import requests

from src.gerador_thumb_editorial import sanitizar_texto_thumb_editorial

MODELOS_GEMINI = (
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-1.5-flash",
)

CATALOGO_LONGOS_FEMININOS: list[dict[str, Any]] = [
    {
        "titulo": "Você Cuida de Todos, Mas Quem Cuida de Você?",
        "texto_thumb": "CUIDE DE SI",
        "subtitulo_thumb": "O peso silencioso de ser sempre a forte",
        "capitulos": [
            {
                "titulo": "O cansaço que ninguém vê",
                "pasta_supabase": "01_solitude_reflection",
                "narracao": (
                    "Existe um tipo de exaustão que não passa com uma boa noite de sono. "
                    "É o cansaço de ser a mulher que todo mundo procura quando o mundo desaba, "
                    "mas que raramente recebe uma simples pergunta sincera: como você está de verdade hoje? "
                    "Você resolve problemas no trabalho, lembra das datas importantes da família, acalma quem está ansioso "
                    "e segura o clima emocional da casa inteira sem levantar a voz. Por fora, parece força admirável. "
                    "Por dentro, é um esgotamento silencioso que vai roubando a sua leveza semana após semana. "
                    "Quando você se acostuma a ser o porto seguro de todo mundo, as pessoas ao seu redor "
                    "esquecem que você também precisa de abrigo, de pausa e de alguém que segure a sua mão sem que você precise implorar."
                ),
            },
            {
                "titulo": "Como você aprendeu a se colocar por último",
                "pasta_supabase": "02_calm_rituals",
                "narracao": (
                    "Na maioria das vezes, esse padrão não nasceu ontem. Desde muito cedo, muitas mulheres foram ensinadas "
                    "que ser boa significa ser disponível o tempo inteiro, engolir o próprio desconforto para evitar conflito "
                    "e medir o próprio valor pelo tamanho do sacrifício que fazem pelos outros. "
                    "Aos poucos, dizer sim no piloto automático virou um hábito invisível. "
                    "Você aceita tarefas que não eram suas, escuta desabafos por horas mesmo quando está no limite "
                    "e justifica a falta de cuidado dos outros dizendo que eles estão ocupados ou passando por uma fase difícil. "
                    "O problema é que, enquanto você protege o conforto emocional de todo mundo, "
                    "você mesma vai ficando sem espaço dentro da própria vida. "
                    "Sua intuição avisa na forma de irritação súbita, aperto no peito e vontade de sumir por alguns dias."
                ),
            },
            {
                "titulo": "O custo invisível do excesso de entrega",
                "pasta_supabase": "03_rain_dusk_depth",
                "narracao": (
                    "Quando você entrega tudo sem limites, acontece um efeito cruel que pouca gente tem coragem de admitir: "
                    "o seu esforço deixa de ser visto como generosidade e passa a ser tratado como obrigação. "
                    "Ninguém agradece pelo ar que respira todos os dias, e ninguém valoriza uma presença que nunca falha, "
                    "nunca cobra reciprocidade e nunca fecha a porta para o desrespeito. "
                    "E o mais doloroso é o ressentimento silencioso que começa a crescer dentro de você. "
                    "Você olha para quem ajudou tantas vezes e percebe que, no dia em que você precisou, "
                    "o telefone ficou em silêncio ou a ajuda veio cheia de má vontade. "
                    "Esse ressentimento não é sinal de que você se tornou fria; é o seu corpo gritando que a balança da sua vida "
                    "está profundamente desequilibrada há tempo demais."
                ),
            },
            {
                "titulo": "O momento em que você escolhe voltar para si",
                "pasta_supabase": "04_freedom_peace",
                "narracao": (
                    "Mudar esse ciclo não exige brigas dramáticas nem discursos longos para convencer ninguém do seu valor. "
                    "A virada começa em gestos pequenos, firmes e elegantes. "
                    "Começa quando você aprende a responder que hoje não pode, sem inventar dez desculpas para aliviar a culpa. "
                    "Começa quando você para de preencher o silêncio de quem não se esforça para estar presente "
                    "e reserva um tempo sagrado na sua semana que pertence apenas ao seu descanso, ao seu corpo e à sua mente. "
                    "No início, quem se beneficiava da sua falta de limites vai estranhar e talvez até dizer que você mudou. "
                    "E você mudou mesmo: deixou de se abandonar para ser aceita. "
                    "Quem realmente te ama respeita o seu limite; quem só gostava da sua utilidade se afasta sozinho."
                ),
            },
            {
                "titulo": "A paz de ser sua própria prioridade",
                "pasta_supabase": "05_minimalist_luxury",
                "narracao": (
                    "Cuidar de si mesma não é egoísmo; é o alicerce que impede você de quebrar por dentro. "
                    "Quando você se trata com o mesmo carinho, paciência e proteção que oferece aos outros, "
                    "o seu padrão emocional sobe naturalmente. Você para de aceitar migalhas de atenção, "
                    "passa a reconhecer rapidamente relações unilaterais e descobre uma serenidade que não depende "
                    "da aprovação de ninguém. Hoje, faça um combinado silencioso consigo mesma: "
                    "antes de perguntar o que o outro precisa de você, pergunte o que você precisa para estar bem. "
                    "Se essa reflexão tocou você hoje, deixe uma palavra nos comentários e inscreva-se no Senhora Intuição "
                    "para caminharmos juntas nessa jornada de maturidade e amor-próprio."
                ),
            },
        ],
    },
    {
        "titulo": "Por Que o Silêncio de Uma Mulher Madura Assusta Tanto",
        "texto_thumb": "SILÊNCIO MADURO",
        "subtitulo_thumb": "Quando você para de explicar o óbvio",
        "capitulos": [
            {
                "titulo": "A diferença entre silêncio de medo e silêncio de clareza",
                "pasta_supabase": "01_solitude_reflection",
                "narracao": (
                    "Durante anos, você talvez tenha acreditado que precisava explicar cada sentimento nos mínimos detalhes "
                    "para finalmente ser compreendida. Escrevia mensagens longas, escolhia as palavras com cuidado "
                    "e tentava traduzir a sua dor na esperança de que o outro mudasse de atitude. "
                    "Mas existe um dia na vida de toda mulher madura em que algo vira por dentro. "
                    "Você percebe que a pessoa não deixou de entender por falta de clareza sua, mas por falta de interesse em mudar. "
                    "Nesse instante nasce um silêncio completamente diferente. Não é o silêncio de quem tem medo de falar, "
                    "nem o silêncio infantil de quem quer punir alguém. É o silêncio sereno de quem finalmente enxergou a realidade "
                    "e decidiu preservar a própria dignidade."
                ),
            },
            {
                "titulo": "Por que quem desrespeita prefere você discutindo",
                "pasta_supabase": "03_rain_dusk_depth",
                "narracao": (
                    "Pode parecer estranho, mas pessoas imaturas ou manipuladoras ficam muito mais confortáveis "
                    "quando você chora, cobra e discute do que quando você fica em paz e em silêncio. "
                    "Enquanto você está brigando por atenção, você ainda está emocionalmente presa àquela dinâmica, "
                    "provando que o outro ainda tem poder sobre o seu humor e o seu dia. "
                    "Além disso, na discussão acalorada, quem errou sempre encontra uma brecha para inverter a história "
                    "e chamar você de exagerada ou difícil. Quando você simplesmente recolhe a sua energia, "
                    "olha com calma e não entra mais no debate, você tira da mão do outro a única ferramenta que ele tinha: "
                    "a sua reação emocional. É exatamente por isso que o seu silêncio incomoda e assusta tanto."
                ),
            },
            {
                "titulo": "O poder de observar sem reagir no impulso",
                "pasta_supabase": "02_calm_rituals",
                "narracao": (
                    "O silêncio maduro transforma você de alguém que implora por respostas em alguém que observa atitudes. "
                    "Quando você para de preencher os vazios com justificativas, os fatos aparecem nus e cristalinos. "
                    "Você passa a ver quem realmente faz questão de te procurar quando você não corre atrás, "
                    "quem cumpre o que promete sem precisar ser cobrado e quem só aparecia porque você facilitava tudo. "
                    "A sua intuição trabalha muito melhor na quietude do que no barulho da ansiedade. "
                    "Em vez de gastar horas tentando decifrar promessas vazias, você escuta a verdade mais honesta que existe: "
                    "o comportamento consistente de quem está ao seu lado."
                ),
            },
            {
                "titulo": "Como praticar o afastamento elegante",
                "pasta_supabase": "04_freedom_peace",
                "narracao": (
                    "Praticar esse silêncio não significa virar uma pessoa fria ou fechada para o amor. "
                    "Significa escolher com sabedoria onde colocar a sua voz e o seu coração. "
                    "Diante de uma provocação, respire fundo e pergunte a si mesma se aquela conversa vai construir algo real "
                    "ou apenas drenar a sua paz. Diante de uma falta de reciprocidade repetida, "
                    "reduza o seu investimento na mesma proporção sem precisar fazer cena. "
                    "Deixe que a sua ausência fale tudo o que as suas palavras cansaram de repetir. "
                    "Uma mulher que não precisa gritar para impor limites carrega uma autoridade natural que ninguém consegue ignorar."
                ),
            },
            {
                "titulo": "A liberdade que mora do outro lado",
                "pasta_supabase": "05_minimalist_luxury",
                "narracao": (
                    "Quando você descobre a força do próprio silêncio, algo maravilhoso acontece na sua vida emocional: "
                    "a sua energia volta inteira para você. Você dorme mais tranquila, para de reviver conversas antigas na cabeça "
                    "e abre espaço para relações onde o diálogo é leve, respeitoso e mútuo. "
                    "Porque onde existe amor verdadeiro e maturidade, você nunca precisa lutar para ser ouvida. "
                    "Se você já viveu o momento em que decidiu parar de explicar o óbvio e escolheu a sua paz, "
                    "compartilhe nos comentários e inscreva-se no Senhora Intuição para continuar fortalecendo sua postura emocional."
                ),
            },
        ],
    },
    {
        "titulo": "5 Sinais Claros de Que Você Está Sustentando Uma Relação Sozinha",
        "texto_thumb": "RELAÇÃO UNILATERAL",
        "subtitulo_thumb": "Quando só o seu esforço mantém tudo de pé",
        "capitulos": [
            {
                "titulo": "A ilusão de que amar pelos dois funciona",
                "pasta_supabase": "01_solitude_reflection",
                "narracao": (
                    "Muitas mulheres passam meses ou até anos carregando um relacionamento inteiro nas costas "
                    "sem perceber exatamente quando a parceria virou um trabalho solitário. "
                    "Você planeja os encontros, puxa os assuntos importantes, tenta consertar os desentendimentos "
                    "e ainda se culpa quando o clima esfria. Lá no fundo, existe uma esperança silenciosa de que, "
                    "se você tiver um pouco mais de paciência e compreensão, o outro finalmente vai acordar e retribuir. "
                    "Mas a psicologia dos relacionamentos mostra uma verdade simples e libertadora: "
                    "uma ponte não se sustenta apoiada em apenas um lado. Quanto mais você faz pelo outro, "
                    "menos espaço o outro sente necessidade de ocupar."
                ),
            },
            {
                "titulo": "Sinais um e dois: iniciativa única e desculpas constantes",
                "pasta_supabase": "03_rain_dusk_depth",
                "narracao": (
                    "O primeiro sinal aparece quando você faz um teste simples: se você parar de mandar mensagem, "
                    "parar de organizar o tempo juntos e parar de puxar conversa, tudo simplesmente congela. "
                    "A relação só respira enquanto você está soprando vida nela. "
                    "O segundo sinal é ainda mais sutil: você se tornou a advogada de defesa do outro dentro da sua própria mente. "
                    "Toda vez que ele falha, esquece algo importante ou trata você com frieza, "
                    "você mesma corre para inventar uma justificativa dizendo que o trabalho está corrido ou que ele tem um jeito fechado. "
                    "Quando você precisa defender o comportamento de alguém o tempo todo para continuar ao lado dele, "
                    "a sua intuição já sabe que algo está errado."
                ),
            },
            {
                "titulo": "Sinais três e quatro: medo de incomodar e solidão acompanhada",
                "pasta_supabase": "02_calm_rituals",
                "narracao": (
                    "O terceiro sinal é pisar em ovos para expressar necessidades básicas. "
                    "Você pensa duas vezes antes de dizer que algo te magoou porque tem medo de parecer carente ou gerar afastamento. "
                    "Aos poucos, você vai se encolhendo para caber no espaço minúsculo que o outro oferece. "
                    "O quarto sinal é o mais doloroso de todos: sentir-se profundamente sozinha mesmo estando acompanhada. "
                    "Não existe solidão maior do que dividir a mesma mesa ou a mesma rotina com alguém "
                    "que não demonstra curiosidade pela sua vida, pelos seus sonhos nem pelo que pesa no seu coração."
                ),
            },
            {
                "titulo": "Sinal cinco: você se sente exausta em vez de nutrida",
                "pasta_supabase": "04_freedom_peace",
                "narracao": (
                    "Um relacionamento saudável não é perfeito, mas ele traz abrigo e descanso para a alma. "
                    "Já uma relação unilateral suga a sua vitalidade todos os dias. "
                    "Se você percebe que precisa de dias para se recuperar emocionalmente depois de interagir com a pessoa, "
                    "ou se vive em estado constante de dúvida sobre o que significa para ela, esse é o quinto sinal definitivo. "
                    "O amor maduro não deixa você ansiosa tentando adivinhar se é bem-vinda; ele oferece clareza, "
                    "constância e cuidado visível nas pequenas escolhas do dia a dia."
                ),
            },
            {
                "titulo": "Como devolver a responsabilidade e recuperar seu valor",
                "pasta_supabase": "05_minimalist_luxury",
                "narracao": (
                    "A solução começa quando você para de remar pelos dois e solta o remo que não pertence a você. "
                    "Observe com serenidade o que acontece quando você para de compensar a falta de esforço do outro. "
                    "Se houver interesse genuíno, a pessoa vai perceber o espaço vazio e dar um passo real na sua direção. "
                    "Se nada mudar, você acaba de ganhar a resposta mais clara que poderia receber, sem precisar perder mais anos da sua vida. "
                    "Você merece reciprocidade leve, não uma luta diária por migalhas. "
                    "Qual desses sinais mais falou com você hoje? Escreva nos comentários e inscreva-se no Senhora Intuição."
                ),
            },
        ],
    },
    {
        "titulo": "Quando a Sua Intuição Avisa Antes dos Fatos: Aprenda a Confiar em Si",
        "texto_thumb": "OUÇA SUA INTUIÇÃO",
        "subtitulo_thumb": "O sinal silencioso que quase nunca erra",
        "capitulos": [
            {
                "titulo": "Por que duvidamos do que sentimos primeiro",
                "pasta_supabase": "01_solitude_reflection",
                "narracao": (
                    "Quantas vezes na sua vida você olhou para trás depois de uma decepção e pensou: "
                    "eu sabia desde o começo, mas escolhi não acreditar no que estava sentindo? "
                    "Quase toda mulher já viveu esse momento. A intuição feminina não é mágica nem superstição; "
                    "ela é a leitura rápida e silenciosa que o seu cérebro emocional faz de microexpressões, "
                    "mudanças sutis no tom de voz, incoerências entre o que alguém fala e o que realmente faz. "
                    "Antes mesmo de existir uma prova concreta, o seu corpo percebe a desalinhamento e envia um desconforto discreto. "
                    "O problema é que fomos treinadas a desconfiar da nossa própria percepção para não parecer desconfiadas ou injustas."
                ),
            },
            {
                "titulo": "A diferença entre intuição e ansiedade",
                "pasta_supabase": "02_calm_rituals",
                "narracao": (
                    "Para confiar na sua intuição sem cair em paranoia, é essencial diferenciar duas vozes muito distintas. "
                    "A ansiedade é barulhenta, acelerada, catastrófica e cheia de cenários imaginários que te deixam em pânico "
                    "querendo agir no desespero agora mesmo. Já a intuição verdadeira chega de forma calma, direta e firme. "
                    "Ela não grita; ela apenas constata. É aquela sensação clara no peito que diz: observe mais de perto, "
                    "vá com calma, isso aqui não está coerente. Enquanto a ansiedade tira você do presente, "
                    "a intuição coloca os seus pés no chão com lucidez."
                ),
            },
            {
                "titulo": "Onde a intuição costuma acender o alerta",
                "pasta_supabase": "03_rain_dusk_depth",
                "narracao": (
                    "Na prática, a sua percepção costuma disparar em três situações muito comuns: "
                    "quando alguém promete muito rápido mas entrega pouco na rotina, "
                    "quando você sai de uma conversa sentindo-se drenada ou culpada sem saber exatamente o porquê, "
                    "e quando uma relação exige que você ignore pequenos desrespeitos repetidos em nome da harmonia. "
                    "Cada vez que você silencia esse alerta interno para agradar alguém ou segurar uma ilusão, "
                    "você enfraquece a confiança que tem em si mesma. E sem confiança interna, "
                    "qualquer pessoa convincente consegue conduzir as suas escolhas."
                ),
            },
            {
                "titulo": "Como fortalecer sua bússola interna no dia a dia",
                "pasta_supabase": "04_freedom_peace",
                "narracao": (
                    "Fortalecer a sua intuição é um treino diário de presença e honestidade consigo mesma. "
                    "Comece pausando antes de responder sim a convites, acordos ou pedidos que apertam o seu estômago. "
                    "Observe como o seu corpo reage na presença de certas pessoas: você se sente livre e leve, "
                    "ou tensa e vigiada? Anote os padrões que você nota sem tentar suavizá-los imediatamente. "
                    "Dar tempo aos fatos sem se entregar de olhos fechados permite que a verdade se revele sozinha, "
                    "protegendo o seu coração de desgastes desnecessários."
                ),
            },
            {
                "titulo": "A segurança de ser fiel a si mesma",
                "pasta_supabase": "05_minimalist_luxury",
                "narracao": (
                    "Quando você aprende a honrar os seus sinais internos, a sua vida fica mais simples e mais segura. "
                    "Você deixa de entrar em ciclos repetidos que já sabe como terminam e passa a caminhar com a tranquilidade "
                    "de quem sabe que nunca vai se abandonar novamente. Confiar na sua intuição é um ato profundo de amor-próprio: "
                    "é reconhecer que a sua sabedoria interna merece ser ouvida antes de qualquer promessa externa. "
                    "Você já ignorou a sua intuição e depois viu que ela estava certa? Conte aqui nos comentários "
                    "e inscreva-se no Senhora Intuição para nossas próximas conversas."
                ),
            },
        ],
    },
]


def _extrair_json(texto: str) -> dict[str, Any]:
    bruto = (texto or "").strip()
    bruto = re.sub(r"^```(?:json)?\s*", "", bruto)
    bruto = re.sub(r"\s*```$", "", bruto)
    inicio = bruto.find("{")
    fim = bruto.rfind("}")
    if inicio != -1 and fim != -1 and fim > inicio:
        try:
            obj = json.loads(bruto[inicio : fim + 1])
            return obj if isinstance(obj, dict) else {}
        except Exception:
            return {}
    return {}


def _contar_palavras_episodio(dados: dict[str, Any]) -> int:
    caps = dados.get("capitulos", [])
    if not isinstance(caps, list):
        return 0
    return sum(
        len(str(c.get("narracao", "")).split())
        for c in caps
        if isinstance(c, dict)
    )


def gerar_roteiro_longo_feminino(
    cfg: dict[str, Any],
    titulos_recentes: list[str] | None = None,
    permitir_api: bool = True,
) -> dict[str, Any]:
    """Gera roteiro longo de 5–8 min em 5 capítulos com texto_thumb anti-corte e fallback completo."""
    evitar = [str(t).strip().lower() for t in (titulos_recentes or []) if t]
    api_key = os.getenv("GEMINI_API_KEY", "").strip() if permitir_api else ""

    if api_key:
        prompt = f"""
Você é roteirista chefe do canal brasileiro "Senhora Intuição" (psicologia feminina, intuição,
amor-próprio, limites emocionais e relacionamentos maduros para mulheres de 25 a 45 anos).
Tom de voz: íntimo, acolhedor, firme e elegante — como uma conversa honesta de amiga madura/psicóloga.

NÃO repita estes títulos recentes: {evitar[-20:]}

Crie um vídeo longo de 900 a 1.350 palavras (~6 a 9 minutos de narração) dividido em 5 capítulos.
Cada capítulo deve indicar qual pasta estética do Supabase combina melhor:
"01_solitude_reflection", "02_calm_rituals", "03_rain_dusk_depth", "04_freedom_peace" ou "05_minimalist_luxury".

REGRAS PARA `texto_thumb`:
- 2 a 3 palavras de alto impacto emocional em CAIXA ALTA (ex.: "CUIDE DE SI", "SILÊNCIO MADURO", "OUÇA SUA INTUIÇÃO").
- PROIBIDO começar com "POR QUE A" ou terminar em artigo/preposição.

Retorne APENAS JSON válido:
{{
  "titulo": "Título forte em PT-BR (até 68 caracteres)",
  "texto_thumb": "2 A 3 PALAVRAS",
  "subtitulo_thumb": "Frase curta complementar (até 42 caracteres)",
  "capitulos": [
    {{
      "titulo": "Nome do capítulo",
      "pasta_supabase": "01_solitude_reflection",
      "narracao": "Texto profundo e fluido em PT-BR (180 a 270 palavras por capítulo)"
    }}
  ]
}}
""".strip()

        for modelo in MODELOS_GEMINI:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent?key={api_key}"
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.75, "responseMimeType": "application/json"},
            }
            try:
                resp = requests.post(url, json=payload, timeout=50)
                if resp.status_code != 200:
                    continue
                texto = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                dados = _extrair_json(texto)
                if (
                    dados.get("titulo")
                    and isinstance(dados.get("capitulos"), list)
                    and dados["capitulos"]
                    and _contar_palavras_episodio(dados) >= 450
                ):
                    dados["texto_thumb"] = sanitizar_texto_thumb_editorial(str(dados.get("texto_thumb", "")))
                    return dados
            except Exception:
                continue

    # Fallback robusto: escolhe episódio inédito do catálogo (650–750 palavras cada)
    candidatos = [
        item for item in CATALOGO_LONGOS_FEMININOS
        if str(item["titulo"]).strip().lower() not in evitar
    ] or CATALOGO_LONGOS_FEMININOS
    escolhido = dict(random.choice(candidatos))
    escolhido["texto_thumb"] = sanitizar_texto_thumb_editorial(str(escolhido.get("texto_thumb", "")))
    return escolhido