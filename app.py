from flask import Flask, render_template_string, request, redirect, url_for, jsonify, session, g
from functools import wraps
from contextlib import contextmanager
from werkzeug.security import generate_password_hash, check_password_hash
import os
import json
import hmac
import unicodedata
import secrets
import uuid
import re
import time
import threading
import requests
from datetime import datetime, timedelta, timezone
from apscheduler.schedulers.background import BackgroundScheduler
from google import genai
from google.genai import types
import psycopg
from psycopg_pool import ConnectionPool
from conteudo_serate import (
    CATALOGO_COBRANCA, MENSAGEM_BOAS_VINDAS_SERVICOS, INSTRUCOES_IA_SERATE, SERVICOS_INICIAIS,
)
from templates_html import (
    BASE_CSS, LOGIN_TEMPLATE, DASHBOARD_TEMPLATE, CHAT_TEMPLATE, COBRANCAS_TEMPLATE,
    ESCOLHER_EMPRESA_TEMPLATE, ADMIN_TEMPLATE,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    # Cookie só por HTTPS (o Render usa HTTPS). Para testar em http local: COOKIE_SECURE=0
    SESSION_COOKIE_SECURE=(os.environ.get("COOKIE_SECURE", "1") == "1"),
    PERMANENT_SESSION_LIFETIME=timedelta(days=7),
)

# ---------------------------------------------------------------------------
# BANCO DE DADOS (Supabase / PostgreSQL)
# O endereço do banco vem da variável DATABASE_URL, configurada no Render.
# NUNCA escreva a senha do banco aqui no código.
# ---------------------------------------------------------------------------
DATABASE_URL = (os.environ.get("DATABASE_URL") or "").strip()
DB_SSLMODE = os.environ.get("DB_SSLMODE", "require")
DB_POOL_MAX = max(2, int(os.environ.get("DB_POOL_MAX", "6")))

PAINEL_USUARIO = os.environ.get("PAINEL_USUARIO", "serate")
PAINEL_SENHA_HASH = generate_password_hash(os.environ.get("PAINEL_SENHA", "serate123"))

client = genai.Client()
WHATSAPP_TOKEN = (os.environ.get("WHATSAPP_TOKEN") or "").strip() or None
WHATSAPP_PHONE_ID = (os.environ.get("WHATSAPP_PHONE_ID") or "").strip() or None
VERIFY_TOKEN = (os.environ.get("VERIFY_TOKEN", "serate123") or "").strip()
CHAVE_PIX_OFICIAL = os.environ.get("CHAVE_PIX_OFICIAL", "42.500.008/0001-17")
MP_ACCESS_TOKEN = (os.environ.get("MP_ACCESS_TOKEN") or "").strip()
MP_NOTIFICATION_URL = (os.environ.get("MP_NOTIFICATION_URL") or "").strip()
MODELOS_GEMINI = ["gemini-3.1-flash-lite", "gemini-3.5-flash-lite"]
# ESPERA PARA AGRUPAR MENSAGENS SEGUIDAS DO CLIENTE (todas viram uma resposta só).
# - Pedaço solto (ex.: "oi", "queria", "um ar"): espera até 8s de silêncio, pois deve vir mais.
# - Mensagem que parece completa (termina com "?" ou tem 6+ palavras): espera só 4s.
# - Limite máximo: depois de 20s desde a 1ª mensagem, responde de qualquer jeito.
# Para mudar sem mexer no código, crie estas variáveis no Render (Environment).
WHATSAPP_DEBOUNCE_SEGUNDOS = max(2, int(os.environ.get("WHATSAPP_DEBOUNCE_SEGUNDOS", "8")))
WHATSAPP_DEBOUNCE_RAPIDO_SEGUNDOS = max(1, int(os.environ.get("WHATSAPP_DEBOUNCE_RAPIDO_SEGUNDOS", "4")))
WHATSAPP_ESPERA_MAXIMA_SEGUNDOS = max(5, int(os.environ.get("WHATSAPP_ESPERA_MAXIMA_SEGUNDOS", "20")))

# LIMITES DA IA (Gemini). Se a IA travar, o programa desiste e tenta o modelo seguinte.
GEMINI_TIMEOUT_SEGUNDOS = max(5, int(os.environ.get("GEMINI_TIMEOUT_SEGUNDOS", "15")))
GEMINI_TIMEOUT_IMAGEM_SEGUNDOS = max(10, int(os.environ.get("GEMINI_TIMEOUT_IMAGEM_SEGUNDOS", "25")))
# Quanto a IA "pensa" antes de responder (menos = mais rápido). Deixe vazio no Render para desligar.
GEMINI_THINKING_LEVEL = (os.environ.get("GEMINI_THINKING_LEVEL", "minimal") or "").strip().lower()
_gemini_sem_thinking = False

# Horário de Brasília/Belém (UTC-3, sem horário de verão)
FUSO_BRASIL = timezone(timedelta(hours=-3))


def hoje_brasil():
    return datetime.now(FUSO_BRASIL).date()


# ---------------------------------------------------------------------------
# MULTIEMPRESA: constantes
# ---------------------------------------------------------------------------
# Empresa dona do sistema (criada pelo SQL 001 com este id). O atendimento atual da SERATE
# continua funcionando como a empresa de id 1.
SERATE_EMPRESA_ID = int(os.environ.get("SERATE_EMPRESA_ID", "1"))
PAPEIS_VALIDOS = ("dono", "admin", "atendente", "leitura")
PAPEIS_ADMIN = ("dono", "admin")
SEGMENTOS_VALIDOS = ("servicos", "clinica", "danca", "eventos", "alimentacao", "outro")
SEGMENTO_ROTULOS = {
    "servicos": "Serviços", "clinica": "Clínica", "danca": "Escola de dança",
    "eventos": "Eventos", "alimentacao": "Alimentação", "outro": "Empresa",
}

# Instruções padrão da IA para empresas que ainda não configuraram as suas
# (guardadas em configuracoes_empresa, chave "ia_instrucoes"). Não menciona a SERATE.
INSTRUCOES_IA_GENERICA = """
Você é a assistente virtual da empresa {NOME}, atendendo clientes pelo WhatsApp em português brasileiro.
- Seja educada, natural e objetiva. Responda em 1 a 3 frases curtas e faça no máximo UMA pergunta por mensagem.
- Use SOMENTE as informações do catálogo e do histórico fornecidos. Nunca invente preço, prazo, agenda,
  disponibilidade, política ou serviço. Se não souber, diga que vai confirmar com a equipe.
- Não diga que agendou, confirmou ou fechou algo sem confirmação real do sistema ou de um responsável.
- Só trate de pagamento/Pix quando o cliente falar disso; o sistema envia o link/código oficial e
  você deve aguardar um "sim" explícito antes de qualquer cobrança.
- Se receber foto, descreva apenas o que for realmente visível e peça outra foto se não der para identificar.
"""

# Tabelas que precisam existir no Supabase (criadas pelo SQL que você executou).
TABELAS_ESPERADAS = (
    "faturas", "catalogo_servicos", "conversas_whatsapp",
    "mensagens_whatsapp_processadas", "fila_mensagens_whatsapp",
    "imagens_conversa_whatsapp", "atendimento_pausado", "leitura_chat",
    "solicitacoes_pix_ia", "pagamentos_pix",
    # novas (multiempresa)
    "empresas", "usuarios", "usuarios_empresas", "integracoes",
    "configuracoes_empresa", "modulos_empresa", "unidades", "planos", "auditoria",
)

# Formato de data/hora enviado ao painel (UTC, como o banco guarda).
FMT_TS = "'YYYY-MM-DD HH24:MI:SS'"


def login_obrigatorio(funcao):
    """Exige usuário logado E empresa válida (revalidada no banco a cada requisição).
    Quem só tem o papel 'leitura' não pode fazer ações de escrita (POST etc.)."""
    @wraps(funcao)
    def wrapper(*args, **kwargs):
        ctx = contexto_atual()
        if not ctx:
            if request.path.startswith("/api/"):
                return jsonify({"erro": "nao_autenticado"}), 401
            return redirect(url_for("login", next=request.full_path))
        if ctx["papel"] == "leitura" and request.method not in ("GET", "HEAD"):
            if request.path.startswith("/api/"):
                return jsonify({"erro": "sem_permissao"}), 403
            return "Sem permissão para esta ação.", 403
        return funcao(*args, **kwargs)
    return wrapper


def somente_digitos(texto):
    return "".join(ch for ch in (texto or "") if ch.isdigit())


def normalizar_telefone(texto):
    """Deixa só números e coloca o 55 do Brasil se faltar (DDD + número)."""
    numero = somente_digitos(texto)
    if len(numero) in (10, 11):
        numero = "55" + numero
    return numero


# ---------------------------------------------------------------------------
# CONEXÃO COM O POSTGRES (pool de conexões)
# Cada pedido pega uma conexão emprestada do pool e devolve no final.
# Se der erro dentro do "with", a transação é desfeita (rollback) sozinha;
# se der certo, é salva (commit) sozinha.
# ---------------------------------------------------------------------------
_pool = None
_pool_lock = threading.Lock()


def obter_pool():
    global _pool
    if _pool is not None:
        return _pool
    with _pool_lock:
        if _pool is None:
            if not DATABASE_URL:
                raise RuntimeError("DATABASE_URL não configurada no ambiente (Render).")
            pool = ConnectionPool(
                conninfo=DATABASE_URL,
                min_size=1,
                max_size=DB_POOL_MAX,
                # prepare_threshold=None: necessário para o Transaction Pooler do Supabase.
                kwargs={"prepare_threshold": None, "sslmode": DB_SSLMODE},
                open=False,
                timeout=30,
                max_idle=240,
                check=ConnectionPool.check_connection,
            )
            try:
                pool.open(wait=True, timeout=30)
            except Exception:
                pool.close()
                raise
            _pool = pool
    return _pool


@contextmanager
def conexao_db():
    with obter_pool().connection() as conn:
        yield conn


_banco_preparado = False
_banco_lock = threading.Lock()


def preparar_banco():
    """Confere se as tabelas existem e faz a carga inicial (catálogo, integrações e usuário da SERATE)."""
    with conexao_db() as conn:
        existentes = {
            r[0] for r in conn.execute(
                "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'"
            ).fetchall()
        }
        faltando = [t for t in TABELAS_ESPERADAS if t not in existentes]
        if faltando:
            raise RuntimeError("Tabelas ausentes no Supabase: " + ", ".join(faltando) + " (rode os SQLs 001 e 002).")

        tem_coluna = conn.execute("""
            SELECT 1 FROM information_schema.columns
             WHERE table_schema = 'public' AND table_name = 'conversas_whatsapp' AND column_name = 'empresa_id'
        """).fetchone()
        if not tem_coluna:
            raise RuntimeError("Coluna empresa_id ausente no Supabase (rode os SQLs 001 e 002).")

        dona = conn.execute("SELECT 1 FROM empresas WHERE id = %s", (SERATE_EMPRESA_ID,)).fetchone()
        if not dona:
            raise RuntimeError(f"Empresa id={SERATE_EMPRESA_ID} (SERATE) não existe (rode o SQL 001).")

        # Carga inicial do catálogo da SERATE: não sobrescreve serviços editados depois no Supabase.
        for item in SERVICOS_INICIAIS:
            conn.execute("""
                INSERT INTO catalogo_servicos
                (empresa_id, nome, segmento, palavras_chave, como_e_feito, perguntas_graduais)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT DO NOTHING
            """, (SERATE_EMPRESA_ID,) + tuple(item))

        # Primeira vez: marca conversas antigas como lidas (evita contador gigante).
        total_leitura = conn.execute(
            "SELECT COUNT(*) FROM leitura_chat WHERE empresa_id = %s", (SERATE_EMPRESA_ID,)
        ).fetchone()[0]
        if total_leitura == 0:
            conn.execute("""
                INSERT INTO leitura_chat (empresa_id, phone, ultimo_id_lido)
                SELECT empresa_id, phone, MAX(id) FROM conversas_whatsapp GROUP BY empresa_id, phone
                ON CONFLICT DO NOTHING
            """)

        # Integrações da SERATE: as credenciais continuam nas variáveis do Render (origem "env").
        if WHATSAPP_PHONE_ID:
            conn.execute("""
                INSERT INTO integracoes (empresa_id, tipo, identificador_externo, config)
                VALUES (%s, 'whatsapp', %s, '{"origem": "env"}'::jsonb)
                ON CONFLICT DO NOTHING
            """, (SERATE_EMPRESA_ID, str(WHATSAPP_PHONE_ID)))
        for tipo in ("mercadopago", "gemini"):
            conn.execute("""
                INSERT INTO integracoes (empresa_id, tipo, identificador_externo, config)
                VALUES (%s, %s, %s, '{"origem": "env"}'::jsonb)
                ON CONFLICT DO NOTHING
            """, (SERATE_EMPRESA_ID, tipo, f"env-{SERATE_EMPRESA_ID}"))

        # Usuário inicial: só é criado se ainda não existe nenhum usuário no banco.
        total_usuarios = conn.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
        if total_usuarios == 0:
            novo_id = conn.execute("""
                INSERT INTO usuarios (usuario, nome, senha_hash, superadmin)
                VALUES (%s, %s, %s, TRUE) RETURNING id
            """, (PAINEL_USUARIO.strip().lower(), "Administrador", PAINEL_SENHA_HASH)).fetchone()[0]
            conn.execute("""
                INSERT INTO usuarios_empresas (usuario_id, empresa_id, papel)
                VALUES (%s, %s, 'dono')
            """, (novo_id, SERATE_EMPRESA_ID))
            print("BANCO_OK usuário inicial criado a partir de PAINEL_USUARIO/PAINEL_SENHA.", flush=True)
    print("BANCO_OK tabelas conferidas e dados iniciais carregados.", flush=True)


def preparar_banco_uma_vez():
    global _banco_preparado
    if _banco_preparado:
        return True
    with _banco_lock:
        if _banco_preparado:
            return True
        try:
            preparar_banco()
            _banco_preparado = True
        except Exception as erro:
            print("BANCO_ERRO preparar_banco:", repr(erro), flush=True)
            return False
    return True


def _detalhes_erro_gemini(erro):
    """Extrai código/status e mensagem do erro sem registrar credenciais."""
    codigo = getattr(erro, "code", None) or getattr(erro, "status_code", None)
    status = getattr(erro, "status", None)
    detalhe = str(erro).replace("\n", " ")[:1400]
    return codigo, status, detalhe


def _erro_gemini_transitorio(erro):
    """Identifica falhas temporárias; 404 e erros de autenticação não são repetidos."""
    codigo, status, detalhe = _detalhes_erro_gemini(erro)
    texto = (str(status or "") + " " + detalhe).upper()

    # Cota esgotada/permissão negada não melhora repetindo a mesma chamada.
    if any(chave in texto for chave in (
        "QUOTA", "RESOURCE_EXHAUSTED", "PERMISSION_DENIED", "NOT_FOUND",
        "INVALID_ARGUMENT", "UNAUTHENTICATED"
    )):
        return False

    if str(codigo).isdigit() and int(codigo) in (408, 429, 500, 502, 503, 504):
        # 429 por rate limit pode ser transitório; 429 por quota já foi barrado acima.
        return True

    return any(chave in texto for chave in (
        "UNAVAILABLE", "INTERNAL", "DEADLINE_EXCEEDED", "TIMEOUT",
        "CONNECTION RESET", "TOO MANY REQUESTS"
    ))


def _montar_config_gemini(com_thinking, com_imagem):
    """Monta o limite de tempo e o nível de "pensamento" da IA.
    Se esta versão da biblioteca não conhecer algum item, ele é simplesmente ignorado."""
    kwargs = {}
    segundos = GEMINI_TIMEOUT_IMAGEM_SEGUNDOS if com_imagem else GEMINI_TIMEOUT_SEGUNDOS
    try:
        kwargs["http_options"] = types.HttpOptions(timeout=segundos * 1000)
    except Exception as erro:
        print(f"GEMINI_CONFIG sem limite de tempo ({erro.__class__.__name__})", flush=True)
    if com_thinking and GEMINI_THINKING_LEVEL:
        try:
            kwargs["thinking_config"] = types.ThinkingConfig(thinking_level=GEMINI_THINKING_LEVEL)
        except Exception as erro:
            print(f"GEMINI_CONFIG sem thinking_level ({erro.__class__.__name__})", flush=True)
    if not kwargs:
        return None
    try:
        return types.GenerateContentConfig(**kwargs)
    except Exception as erro:
        print(f"GEMINI_CONFIG ignorada ({erro.__class__.__name__})", flush=True)
        return None


def chamar_gemini(prompt, imagem_bytes=None, mime_type="image/jpeg"):
    """Tenta o modelo principal, repete falhas transitórias uma vez e usa fallback.
    Registra no log quantos segundos cada chamada levou (linhas TEMPO_GEMINI)."""
    global _gemini_sem_thinking
    ultimo_erro = None
    for modelo in MODELOS_GEMINI:
        # Uma tentativa extra apenas para indisponibilidade temporária.
        for tentativa in (1, 2):
            usar_thinking = bool(GEMINI_THINKING_LEVEL) and not _gemini_sem_thinking
            inicio = time.perf_counter()
            try:
                if imagem_bytes:
                    conteudo = [
                        types.Part.from_bytes(data=imagem_bytes, mime_type=mime_type or "image/jpeg"),
                        prompt,
                    ]
                else:
                    conteudo = prompt

                response = client.models.generate_content(
                    model=modelo,
                    contents=conteudo,
                    config=_montar_config_gemini(usar_thinking, bool(imagem_bytes)),
                )
                texto = getattr(response, "text", None) if response else None
                if texto and texto.strip():
                    print(
                        f"Gemini respondeu: modelo={modelo}; imagem={bool(imagem_bytes)}",
                        flush=True,
                    )
                    print(
                        f"TEMPO_GEMINI modelo={modelo} segundos={time.perf_counter() - inicio:.1f} "
                        f"thinking={GEMINI_THINKING_LEVEL if usar_thinking else 'padrao'}",
                        flush=True,
                    )
                    return texto.strip()

                feedback = getattr(response, "prompt_feedback", None) if response else None
                candidatos = getattr(response, "candidates", None) if response else None
                ultimo_erro = RuntimeError(f"Gemini retornou resposta vazia no modelo {modelo}.")
                print(
                    f"GEMINI_RESPOSTA_VAZIA modelo={modelo}; imagem={bool(imagem_bytes)}; "
                    f"feedback={str(feedback)[:400]}; candidatos={str(candidatos)[:500]}",
                    flush=True,
                )
                # Resposta vazia não é necessariamente transitória; passa ao próximo modelo.
                break

            except Exception as erro:
                ultimo_erro = erro
                codigo, status, detalhe = _detalhes_erro_gemini(erro)
                print(
                    f"GEMINI_ERRO modelo={modelo} tentativa={tentativa}/2 "
                    f"codigo={codigo} status={status} imagem={bool(imagem_bytes)} "
                    f"segundos={time.perf_counter() - inicio:.1f} detalhe={detalhe}",
                    flush=True,
                )
                texto_erro = (str(status or "") + " " + detalhe).upper()
                # O modelo não aceitou o ajuste de "pensamento": desliga e tenta já sem ele.
                if usar_thinking and tentativa == 1 and ("THINKING" in texto_erro or "INVALID_ARGUMENT" in texto_erro):
                    _gemini_sem_thinking = True
                    print("Gemini: thinking_level não aceito; seguindo sem ele.", flush=True)
                    continue
                if tentativa == 1 and _erro_gemini_transitorio(erro):
                    print(f"Gemini: nova tentativa em 1s para {modelo}.", flush=True)
                    time.sleep(1)
                    continue
                break

    raise ultimo_erro if ultimo_erro else RuntimeError("Nenhum modelo Gemini respondeu.")


def extrair_nome_pagador_mp(dados_mp, fallback_nome=None):
    payer = dados_mp.get("payer") or {}
    partes = [
        (payer.get("first_name") or "").strip(),
        (payer.get("last_name") or "").strip(),
    ]
    nome_completo = " ".join(p for p in partes if p).strip()
    if nome_completo:
        return nome_completo
    if payer.get("name"):
        return str(payer.get("name")).strip()
    ident = payer.get("identification") or {}
    if ident.get("number"):
        return f"Doc {ident.get('number')}"
    return fallback_nome or "Não informado pelo MP"


def criar_pagamento_pix_mp(empresa_id, amount, description, payer_email="cliente@serateservicos.com.br", phone=None, fatura_id=None, payer_name=None):
    cred = credenciais_integracao(empresa_id, "mercadopago")
    if not cred or not cred.get("access_token"):
        raise RuntimeError("Mercado Pago não configurado para esta empresa.")

    partes_nome = (payer_name or "").strip().split(" ", 1)
    payer_payload = {"email": payer_email}
    if partes_nome and partes_nome[0]:
        payer_payload["first_name"] = partes_nome[0]
        if len(partes_nome) > 1 and partes_nome[1].strip():
            payer_payload["last_name"] = partes_nome[1].strip()

    payload = {
        "transaction_amount": round(float(amount), 2),
        "description": description[:140],
        "payment_method_id": "pix",
        "payer": payer_payload,
    }
    if cred.get("notification_url"):
        payload["notification_url"] = cred["notification_url"]

    headers = {
        "Authorization": f"Bearer {cred['access_token']}",
        "Content-Type": "application/json",
        "X-Idempotency-Key": str(uuid.uuid4()),
    }

    resp = requests.post(
        "https://api.mercadopago.com/v1/payments",
        headers=headers,
        json=payload,
        timeout=20,
    )
    resp.raise_for_status()
    dados = resp.json()

    payment_id = str(dados.get("id"))
    status_mp = dados.get("status") or "pending"
    tx_data = (dados.get("point_of_interaction") or {}).get("transaction_data") or {}
    qr_code = tx_data.get("qr_code") or ""
    ticket_url = tx_data.get("ticket_url") or ""
    nome_pagador = extrair_nome_pagador_mp(dados, fallback_nome=payer_name)

    with conexao_db() as conn:
        conn.execute("""
            INSERT INTO pagamentos_pix
            (empresa_id, payment_id, fatura_id, phone, payer_name, amount, description, status,
             qr_code, ticket_url, notificado, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
            ON CONFLICT (payment_id) DO UPDATE SET
                fatura_id = EXCLUDED.fatura_id,
                phone = EXCLUDED.phone,
                payer_name = EXCLUDED.payer_name,
                amount = EXCLUDED.amount,
                description = EXCLUDED.description,
                status = EXCLUDED.status,
                qr_code = EXCLUDED.qr_code,
                ticket_url = EXCLUDED.ticket_url,
                notificado = GREATEST(pagamentos_pix.notificado, EXCLUDED.notificado),
                updated_at = CURRENT_TIMESTAMP
            WHERE pagamentos_pix.empresa_id = EXCLUDED.empresa_id
        """, (
            empresa_id,
            payment_id,
            fatura_id,
            phone,
            nome_pagador,
            float(amount),
            description,
            status_mp,
            qr_code,
            ticket_url,
            1 if status_mp == "approved" else 0,
        ))

    return {
        "id": payment_id,
        "status": status_mp,
        "qr_code": qr_code,
        "ticket_url": ticket_url,
        "payer_name": nome_pagador,
    }


def consultar_pagamento_mp(empresa_id, payment_id):
    cred = credenciais_integracao(empresa_id, "mercadopago")
    if not cred or not cred.get("access_token"):
        raise RuntimeError("Mercado Pago não configurado para esta empresa.")

    headers = {
        "Authorization": f"Bearer {cred['access_token']}",
    }
    resp = requests.get(
        f"https://api.mercadopago.com/v1/payments/{payment_id}",
        headers=headers,
        timeout=20,
    )
    resp.raise_for_status()
    dados = resp.json()
    status_mp = dados.get("status") or "pending"

    with conexao_db() as conn:
        atual = conn.execute(
            "SELECT payer_name FROM pagamentos_pix WHERE empresa_id = %s AND payment_id = %s",
            (empresa_id, str(payment_id)),
        ).fetchone()
        nome_atual = atual[0] if atual else None
        nome_pagador = extrair_nome_pagador_mp(dados, fallback_nome=nome_atual)

        conn.execute("""
            UPDATE pagamentos_pix
               SET status = %s, payer_name = %s, updated_at = CURRENT_TIMESTAMP
             WHERE empresa_id = %s AND payment_id = %s
        """, (status_mp, nome_pagador, empresa_id, str(payment_id)))

    return dados


def processar_atualizacao_pagamento_mp(payment_id):
    """Atualiza um pagamento a partir do ID do Mercado Pago.
    A empresa é descoberta pelo próprio registro do pagamento (criado por nós);
    pagamento desconhecido é ignorado."""
    with conexao_db() as conn:
        dono = conn.execute(
            "SELECT empresa_id FROM pagamentos_pix WHERE payment_id = %s", (str(payment_id),)
        ).fetchone()
    if not dono:
        print(f"PIX_DESCONHECIDO payment_id={payment_id} (ignorado)", flush=True)
        return None
    empresa_id = dono[0]

    dados = consultar_pagamento_mp(empresa_id, str(payment_id))
    status_mp = dados.get("status") or "pending"

    if status_mp == "approved":
        phone = amount = description = payer_name = None
        deve_notificar = False
        with conexao_db() as conn:
            row = conn.execute("""
                SELECT fatura_id, phone, amount, description, payer_name
                  FROM pagamentos_pix
                 WHERE empresa_id = %s AND payment_id = %s
            """, (empresa_id, str(payment_id))).fetchone()
            if row:
                fatura_id, phone, amount, description, payer_name = row
                if fatura_id:
                    conn.execute(
                        "UPDATE faturas SET status = 'pago' WHERE id = %s AND empresa_id = %s",
                        (fatura_id, empresa_id),
                    )
                # "Reivindica" o aviso: só uma execução consegue marcar notificado=1.
                # Assim o cliente nunca recebe a confirmação duas vezes.
                reivindicou = conn.execute("""
                    UPDATE pagamentos_pix SET notificado = 1
                     WHERE empresa_id = %s AND payment_id = %s AND notificado = 0
                 RETURNING payment_id
                """, (empresa_id, str(payment_id))).fetchone()
                deve_notificar = reivindicou is not None

        if deve_notificar and phone:
            quem_pagou = f"\nPagador: *{payer_name}*" if payer_name else ""
            msg_confirmacao = (
                f"✅ *Pagamento confirmado!* Recebemos o Pix de R$ {float(amount):.2f} "
                f"referente a *{description}* (ID #{payment_id}).{quem_pagou}\nObrigado!"
            )
            registrar_mensagem_conversa(empresa_id, phone, "assistente", msg_confirmacao)
            enviar_whatsapp_api(empresa_id, phone, msg_confirmacao)
    return status_mp


def buscar_ultima_fatura_por_telefone(empresa_id, phone):
    numero_limpo = somente_digitos(phone)
    if not numero_limpo:
        return None
    with conexao_db() as conn:
        return conn.execute("""
            SELECT id, client_name, service_desc, amount, status
              FROM faturas
             WHERE empresa_id = %s AND client_phone = %s
             ORDER BY id DESC
             LIMIT 1
        """, (empresa_id, numero_limpo)).fetchone()


def extrair_valor_mensagem(texto):
    """Extrai um valor monetário explícito informado pelo cliente."""
    texto = (texto or "").lower().replace("\u00a0", " ")
    padroes = [
        r"r\$\s*(\d{1,3}(?:\.\d{3})*(?:,\d{1,2})?|\d+(?:,\d{1,2})?)",
        r"(?:valor|pagar|pagamento)\s+(?:(?:é|e|de|no valor de)\s*)?(\d{1,3}(?:\.\d{3})*(?:,\d{1,2})?|\d+(?:,\d{1,2})?)\s*(?:reais?|real)?",
        r"(?:de|por)\s+(\d{1,3}(?:\.\d{3})*(?:,\d{1,2})?|\d+(?:,\d{1,2})?)\s*(?:reais?|real)",
    ]
    for padrao in padroes:
        m = re.search(padrao, texto)
        if m:
            bruto = m.group(1).replace(".", "").replace(",", ".")
            try:
                valor = float(bruto)
                if 0 < valor <= 1000000:
                    return round(valor, 2)
            except ValueError:
                pass
    return None


def salvar_solicitacao_pix(empresa_id, phone, amount=None, description=None, payer_name=None):
    with conexao_db() as conn:
        conn.execute("""
            INSERT INTO solicitacoes_pix_ia (empresa_id, phone, amount, description, payer_name, updated_at)
            VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
            ON CONFLICT (empresa_id, phone) DO UPDATE SET
                amount = COALESCE(EXCLUDED.amount, solicitacoes_pix_ia.amount),
                description = COALESCE(EXCLUDED.description, solicitacoes_pix_ia.description),
                payer_name = COALESCE(EXCLUDED.payer_name, solicitacoes_pix_ia.payer_name),
                updated_at = CURRENT_TIMESTAMP
        """, (empresa_id, somente_digitos(phone), amount, description, payer_name))


def buscar_solicitacao_pix(empresa_id, phone):
    with conexao_db() as conn:
        return conn.execute(
            "SELECT amount, description, payer_name FROM solicitacoes_pix_ia WHERE empresa_id = %s AND phone = %s",
            (empresa_id, somente_digitos(phone)),
        ).fetchone()


def excluir_solicitacao_pix(empresa_id, phone):
    with conexao_db() as conn:
        conn.execute(
            "DELETE FROM solicitacoes_pix_ia WHERE empresa_id = %s AND phone = %s",
            (empresa_id, somente_digitos(phone)),
        )


def enviar_mensagem_pix_gerado(empresa_id, phone, valor, descricao, pix_info):
    """Envia QR/copia-e-cola e o link oficial de pagamento do Mercado Pago."""
    nome_pub = nome_publico(empresa_id)
    partes = [f"Prontinho! Gerei seu Pix da *{nome_pub}* no valor de *R$ {valor:.2f}*.", f"Referente a: {descricao}."]
    if pix_info.get("ticket_url"):
        partes.append(f"Para pagar com segurança, acesse o link do Mercado Pago: {pix_info['ticket_url']}")
    if pix_info.get("qr_code"):
        partes.append(f"Ou use o código Pix copia e cola:\n`{pix_info['qr_code']}`")
    partes.append("Assim que o Mercado Pago confirmar o pagamento, aviso você por aqui. 😊")
    mensagem = "\n\n".join(partes)
    registrar_mensagem_conversa(empresa_id, phone, "assistente", mensagem)
    enviar_whatsapp_api(empresa_id, phone, mensagem)


def buscar_ultimo_pix_telefone(empresa_id, phone):
    numero_limpo = somente_digitos(phone)
    if not numero_limpo:
        return None
    with conexao_db() as conn:
        return conn.execute("""
            SELECT payment_id, amount, description, status, payer_name, qr_code
              FROM pagamentos_pix
             WHERE empresa_id = %s AND phone = %s
             ORDER BY id DESC
             LIMIT 1
        """, (empresa_id, numero_limpo)).fetchone()


def baixar_midia_whatsapp(empresa_id, media_id):
    cred = credenciais_integracao(empresa_id, "whatsapp")
    token = (cred or {}).get("token")
    if not token or not media_id:
        return None, None
    meta_resp = requests.get(
        f"https://graph.facebook.com/v21.0/{media_id}",
        headers={"Authorization": f"Bearer {token}"},
        timeout=20,
    )
    meta_resp.raise_for_status()
    meta_json = meta_resp.json()
    media_url = meta_json.get("url")
    mime_type = meta_json.get("mime_type") or "image/jpeg"
    if not media_url:
        return None, mime_type

    img_resp = requests.get(
        media_url,
        headers={"Authorization": f"Bearer {token}"},
        timeout=30,
    )
    img_resp.raise_for_status()
    return img_resp.content, mime_type


def salvar_imagem_conversa(empresa_id, phone, message_id, image_data, mime_type="image/jpeg"):
    """Persiste a imagem (BYTEA) e mantém somente as cinco mais recentes daquele cliente (naquela empresa)."""
    if not phone or not image_data:
        return False
    with conexao_db() as conn:
        conn.execute("""
            INSERT INTO imagens_conversa_whatsapp
            (empresa_id, phone, message_id, mime_type, image_data)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (message_id) DO NOTHING
        """, (empresa_id, phone, message_id, mime_type or "image/jpeg", bytes(image_data)))
        conn.execute("""
            DELETE FROM imagens_conversa_whatsapp
             WHERE empresa_id = %s AND phone = %s AND id NOT IN (
                SELECT id FROM imagens_conversa_whatsapp
                 WHERE empresa_id = %s AND phone = %s ORDER BY id DESC LIMIT 5
             )
        """, (empresa_id, phone, empresa_id, phone))
    return True


def buscar_ultima_imagem_conversa(empresa_id, phone):
    """Recupera a imagem mais recente do próprio cliente, sem depender do link da Meta."""
    with conexao_db() as conn:
        row = conn.execute("""
            SELECT image_data, mime_type, id FROM imagens_conversa_whatsapp
             WHERE empresa_id = %s AND phone = %s ORDER BY id DESC LIMIT 1
        """, (empresa_id, phone)).fetchone()
    return (bytes(row[0]), row[1] or "image/jpeg", row[2]) if row else (None, None, None)


def mensagem_se_refere_a_imagem(texto):
    """Detecta referências comuns a uma foto enviada anteriormente."""
    texto = (texto or "").lower()
    padroes = (
        r"\bfoto\b", r"\bimagem\b", r"\bfigura\b", r"\banexo\b",
        r"\bequipamento\b", r"\b aparelho\b", r"\besse\b", r"\bessa\b",
        r"\bisso\b", r"\b nele\b", r"\bnela\b", r"\bo que tem\b",
        r"\bconsegue ver\b", r"\bidentifica[r]?\b", r"\bqual [ée]\b"
    )
    return any(re.search(padrao, texto) for padrao in padroes)


def definir_pausa_ia(empresa_id, phone, pausado):
    with conexao_db() as conn:
        if pausado:
            conn.execute("""
                INSERT INTO atendimento_pausado (empresa_id, phone, pausado, atualizado_em)
                VALUES (%s, %s, 1, CURRENT_TIMESTAMP)
                ON CONFLICT (empresa_id, phone) DO UPDATE SET pausado = 1, atualizado_em = CURRENT_TIMESTAMP
            """, (empresa_id, phone))
        else:
            conn.execute(
                "DELETE FROM atendimento_pausado WHERE empresa_id = %s AND phone = %s",
                (empresa_id, phone),
            )


def ia_esta_pausada(empresa_id, phone):
    with conexao_db() as conn:
        row = conn.execute(
            "SELECT pausado FROM atendimento_pausado WHERE empresa_id = %s AND phone = %s",
            (empresa_id, phone),
        ).fetchone()
    return bool(row and row[0] == 1)


def registrar_mensagem_conversa(empresa_id, phone, role, message):
    with conexao_db() as conn:
        conn.execute("""
            INSERT INTO conversas_whatsapp (empresa_id, phone, role, message)
            VALUES (%s, %s, %s, %s)
        """, (empresa_id, phone, role, message))


def registrar_evento_whatsapp_unico(empresa_id, message_id, phone):
    """Retorna True somente para a primeira tentativa de processar um wamid.
    O ID da mensagem do WhatsApp é único no mundo, então a chave continua global."""
    if not message_id:
        # Sem ID da Meta não há como garantir idempotência.
        return True
    with conexao_db() as conn:
        cur = conn.execute("""
            INSERT INTO mensagens_whatsapp_processadas (empresa_id, message_id, phone)
            VALUES (%s, %s, %s)
            ON CONFLICT (message_id) DO NOTHING
        """, (empresa_id, message_id, phone))
        return cur.rowcount == 1


def buscar_historico_conversa(empresa_id, phone, limite=40):
    with conexao_db() as conn:
        linhas = conn.execute(f"""
            SELECT id, role, message, to_char(created_at, {FMT_TS})
              FROM conversas_whatsapp
             WHERE empresa_id = %s AND phone = %s
             ORDER BY id DESC
             LIMIT %s
        """, (empresa_id, phone, limite)).fetchall()
    return list(reversed(linhas))


def marcar_como_lido(empresa_id, phone):
    if not phone:
        return
    with conexao_db() as conn:
        conn.execute("""
            INSERT INTO leitura_chat (empresa_id, phone, ultimo_id_lido)
            SELECT %s::bigint, %s::text, COALESCE(MAX(id), 0)
              FROM conversas_whatsapp WHERE empresa_id = %s AND phone = %s
            ON CONFLICT (empresa_id, phone) DO UPDATE SET ultimo_id_lido = EXCLUDED.ultimo_id_lido
        """, (empresa_id, phone, empresa_id, phone))


def nome_do_contato(empresa_id, phone):
    with conexao_db() as conn:
        row = conn.execute(
            "SELECT client_name FROM faturas WHERE empresa_id = %s AND client_phone = %s ORDER BY id DESC LIMIT 1",
            (empresa_id, phone),
        ).fetchone()
    return row[0] if row else None


def listar_contatos_conversa(empresa_id):
    """Lista de conversas da empresa, já pronta para a tela (nome, tag Pago/Pendente, não lidas)."""
    with conexao_db() as conn:
        linhas = conn.execute(f"""
            SELECT c.phone, c.message, c.role, to_char(c.created_at, {FMT_TS}),
                   CASE WHEN p.pausado = 1 THEN 1 ELSE 0 END,
                   c.id,
                   (SELECT f.client_name FROM faturas f
                     WHERE f.empresa_id = %(eid)s AND f.client_phone = c.phone ORDER BY f.id DESC LIMIT 1),
                   (SELECT x.status FROM pagamentos_pix x
                     WHERE x.empresa_id = %(eid)s AND x.phone = c.phone ORDER BY x.id DESC LIMIT 1),
                   (SELECT f2.status FROM faturas f2
                     WHERE f2.empresa_id = %(eid)s AND f2.client_phone = c.phone ORDER BY f2.id DESC LIMIT 1),
                   (SELECT COUNT(*) FROM conversas_whatsapp m
                     WHERE m.empresa_id = %(eid)s AND m.phone = c.phone AND m.role = 'cliente'
                       AND m.id > COALESCE((SELECT l.ultimo_id_lido FROM leitura_chat l
                                             WHERE l.empresa_id = %(eid)s AND l.phone = c.phone), 0))
              FROM conversas_whatsapp c
             INNER JOIN (
                    SELECT phone, MAX(id) AS max_id
                      FROM conversas_whatsapp
                     WHERE empresa_id = %(eid)s
                     GROUP BY phone
                   ) ult ON c.id = ult.max_id
              LEFT JOIN atendimento_pausado p ON p.empresa_id = c.empresa_id AND p.phone = c.phone
             WHERE c.empresa_id = %(eid)s
             ORDER BY c.id DESC
        """, {"eid": empresa_id}).fetchall()

    contatos = []
    for (phone, message, role, created_at, pausado, ultimo_id,
         nome, status_pix, status_fatura, nao_lidas) in linhas:
        if status_pix == "approved" or status_fatura == "pago":
            tag = "pago"
        elif status_pix == "pending" or status_fatura in ("pendente", "enviado"):
            tag = "pendente"
        else:
            tag = ""
        contatos.append({
            "phone": phone,
            "nome": nome or "",
            "message": message,
            "role": role,
            "created_at": created_at,
            "pausado": bool(pausado),
            "ultimo_id": ultimo_id,
            "tag": tag,
            "nao_lidas": int(nao_lidas),
        })
    return contatos


def listar_clientes_para_cobranca(empresa_id):
    """Clientes da empresa para escolher na tela de cobrança (de conversas e de faturas)."""
    with conexao_db() as conn:
        telefones_chat = [r[0] for r in conn.execute(
            "SELECT DISTINCT phone FROM conversas_whatsapp WHERE empresa_id = %s", (empresa_id,)
        ).fetchall()]
        linhas = conn.execute(
            "SELECT client_phone, client_name FROM faturas WHERE empresa_id = %s ORDER BY id ASC",
            (empresa_id,),
        ).fetchall()
    nomes = {}
    for fone, nome in linhas:
        nomes[fone] = nome

    todos = list(dict.fromkeys(telefones_chat + list(nomes.keys())))
    clientes = [{"phone": f, "nome": nomes.get(f) or f} for f in todos]
    clientes.sort(key=lambda c: (c["nome"] == c["phone"], c["nome"].lower()))
    return clientes


def resumir_dados_ja_informados(historico_anterior, msg_atual):
    falas_cliente = " ".join(
        [m for _, r, m, *_ in historico_anterior if r == "cliente"] + [msg_atual]
    ).lower()

    ja_tem = []
    falta_avaliar = []

    if any(k in falas_cliente for k in ["instal", "manutenc", "limpeza", "consert", "repar", "troc", "mont", "alarme", "camera", "cerca", "interfone", "fechadura", "portao", "quadro", "gerador", "subestac", "solar", "rede", "solda", "grade", "hidraulic"]):
        ja_tem.append("o que precisa ser feito")
    else:
        falta_avaliar.append("o que precisa ser feito")

    # A escolha entre mão de obra e material só é relevante para instalação de ar-condicionado.
    tem_verbo_instalar = any(k in falas_cliente for k in ["instalação", "instalacao", "instalar", "instala "])
    tem_tipo_ar = any(k in falas_cliente for k in ["ar-condicionado", "ar condicionado", "split", "piso-teto", "cassete", "inverter"])
    eh_instalacao_ar = tem_verbo_instalar and tem_tipo_ar
    if eh_instalacao_ar:
        if any(k in falas_cliente for k in ["com material", "sem material", "so mao de obra", "só mão de obra", "so instala", "só instala", "eu compro", "cliente compra", "vc tras", "você traz", "traz material", "kit", "nao tenho material", "não tenho material"]):
            ja_tem.append("se deseja somente a mão de obra ou também os materiais da instalação do ar-condicionado")
        else:
            falta_avaliar.append("se deseja somente a mão de obra ou também os materiais da instalação do ar-condicionado")

    tem_condominio_ou_predio = any(k in falas_cliente for k in ["condominio", "condomínio", "predio", "prédio", "apto", "apartamento", "bloco", "torre"])
    tem_local = tem_condominio_ou_predio or any(k in falas_cliente for k in ["casa", "rua", "av", "avenida", "bairro", "numero", "número", "nº", "n ", "cabanagem", "independencia", "independência", "ananindeua", "belem", "belém"])
    if tem_local:
        ja_tem.append("local/endereço")
    else:
        falta_avaliar.append("local/endereço")

    if tem_condominio_ou_predio:
        if any(k in falas_cliente for k in ["bloco", "torre"]):
            ja_tem.append("bloco do condomínio/prédio")
        else:
            falta_avaliar.append("qual o bloco (em condomínios/prédios com vários blocos)")

    if any(k in falas_cliente for k in ["segunda", "terca", "terça", "quarta", "quinta", "sexta", "sabado", "sábado", "domingo", "manha", "manhã", "tarde", "noite", "hoje", "amanha", "amanhã", "dia "]):
        ja_tem.append("dia/período")
    else:
        falta_avaliar.append("dia/período de preferência")

    return ja_tem, falta_avaliar


def buscar_servicos_relevantes(empresa_id, texto_usuario):
    texto_limpo = (texto_usuario or "").lower()
    with conexao_db() as conn:
        todos = conn.execute(
            "SELECT nome, segmento, palavras_chave, como_e_feito, perguntas_graduais "
            "FROM catalogo_servicos WHERE empresa_id = %s",
            (empresa_id,),
        ).fetchall()

    encontrados = []
    for nome, segmento, palavras_chave, como_e_feito, perguntas_graduais in todos:
        palavras = [p.strip().lower() for p in palavras_chave.split(",") if p.strip()]
        if any(p in texto_limpo for p in palavras):
            # Ignora perguntas antigas sobre material nos serviços que não são instalação de ar.
            if empresa_id == SERATE_EMPRESA_ID and "ar-condicionado" not in nome.lower() and "ar condicionado" not in nome.lower():
                perguntas_graduais = "Não perguntar sobre fornecimento de materiais. A SERATE orça a mão de obra e levanta os materiais necessários; o cliente compra ou pode solicitar consulta de preços na loja."
            encontrados.append({
                "nome": nome,
                "segmento": segmento,
                "como_e_feito": como_e_feito,
                "perguntas_graduais": perguntas_graduais,
            })
    return encontrados



def buscar_catalogo_comercial_empresa(empresa_id, texto_usuario):
    """Consulta o catálogo comercial ativo da empresa, sem misturar dados entre tenants."""
    texto = (texto_usuario or "").lower()
    try:
        with conexao_db() as conn:
            linhas = conn.execute("""
                SELECT nome,categoria,descricao,preco_base,duracao_minutos
                  FROM servicos_empresa
                 WHERE empresa_id=%s AND ativo=TRUE
                 ORDER BY nome LIMIT 100
            """, (empresa_id,)).fetchall()
    except Exception as erro:
        # Compatibilidade durante a implantação gradual da migração.
        print("CATALOGO_COMERCIAL_INDISPONIVEL", repr(erro), flush=True)
        return []
    palavras = {p for p in re.findall(r"[a-zá-ú0-9]{3,}", texto) if p}
    resultados = []
    for nome,categoria,descricao,preco,duracao in linhas:
        base = " ".join([nome or "",categoria or "",descricao or ""]).lower()
        termos = {p for p in re.findall(r"[a-zá-ú0-9]{3,}", base) if p}
        if not palavras or palavras.intersection(termos):
            resultados.append({
                "nome": nome, "categoria": categoria, "descricao": descricao,
                "preco": float(preco) if preco is not None else None,
                "duracao": duracao,
            })
    return resultados[:8]



def buscar_fontes_conhecimento_empresa(empresa_id, limite=12):
    """Carrega fontes ativas da base de conhecimento isoladas por empresa para o contexto da IA."""
    try:
        with conexao_db() as conn:
            linhas = conn.execute("""
                SELECT titulo, tipo, fonte, conteudo
                  FROM base_conhecimento
                 WHERE empresa_id=%s AND ativo=TRUE
                 ORDER BY atualizado_em DESC, id DESC
                 LIMIT %s
            """, (empresa_id, limite)).fetchall()
        return [{"titulo":r[0],"tipo":r[1],"fonte":r[2],"conteudo":r[3]} for r in linhas]
    except Exception as erro:
        # Migração pode ainda não estar instalada; não interromper o atendimento.
        print("BASE_CONHECIMENTO_INDISPONIVEL", repr(erro), flush=True)
        return []


def gerar_mensagem_ia(empresa_id, client_name, service_desc, amount, due_date, pix_key):
    chave = pix_key or chave_pix(empresa_id)
    nome_pub = nome_publico(empresa_id)
    linha_pix = f"Informe a chave Pix {chave} e peça para enviar o comprovativo após o pagamento. " if chave else "Peça para enviar o comprovativo após o pagamento. "
    prompt = (
        f"Crie uma mensagem curta, educada e natural (no máximo 4 linhas) de cobrança para {client_name}. "
        f"Serviço da {nome_pub}: {service_desc}, valor de R$ {amount:.2f}, vencimento hoje ({due_date}). "
        + linha_pix +
        f"Não invente nenhuma outra informação ou chave."
    )
    try:
        return chamar_gemini(prompt)
    except Exception as e:
        print("Erro ao gerar mensagem IA:", repr(e), flush=True)
        texto = (
            f"Olá, {client_name}! Passando para lembrar da fatura da {nome_pub} "
            f"({service_desc}), no valor de R$ {amount:.2f}, com vencimento hoje ({due_date}).\n"
        )
        if chave:
            texto += f"Chave Pix (CNPJ): {chave}\n"
        texto += "Assim que pagar, por favor nos mande o comprovativo."
        return texto


def enviar_whatsapp_api(empresa_id, phone, message):
    cred = credenciais_integracao(empresa_id, "whatsapp")
    if not cred or not cred.get("token") or not cred.get("phone_id"):
        print(f"ERRO ENVIO: integração WhatsApp não configurada para a empresa {empresa_id}.", flush=True)
        return False
    url = f"https://graph.facebook.com/v21.0/{cred['phone_id']}/messages"
    headers = {
        "Authorization": f"Bearer {cred['token']}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "text",
        "text": {"body": message}
    }
    response = requests.post(url, headers=headers, json=payload, timeout=15)
    print("Resposta WhatsApp API:", response.status_code, flush=True)
    return response.status_code in (200, 201)


def gerar_e_enviar_pix(empresa_id, fatura_id, nome, phone, descricao, valor):
    """Gera o Pix no Mercado Pago e manda o código no WhatsApp do cliente."""
    info = criar_pagamento_pix_mp(
        empresa_id,
        amount=valor,
        description=descricao,
        phone=phone,
        fatura_id=fatura_id,
        payer_name=nome,
    )
    if phone and info.get("qr_code"):
        msg_pix = (
            f"Segue seu código Pix da *{nome_publico(empresa_id)}* no valor de R$ {float(valor):.2f} "
            f"({descricao}):\n\n`{info['qr_code']}`\n\n"
            f"Assim que o pagamento for confirmado, te aviso por aqui!"
        )
        registrar_mensagem_conversa(empresa_id, phone, "assistente", msg_pix)
        enviar_whatsapp_api(empresa_id, phone, msg_pix)
    return info


def verificar_e_enviar_cobrancas_diarias():
    """Tarefa do sistema: percorre as faturas que vencem hoje de TODAS as empresas.
    Cada fatura é tratada e enviada com as credenciais da própria empresa dela."""
    hoje = hoje_brasil().isoformat()
    print(f"[{hoje}] A verificar faturas pendentes para envio automático...", flush=True)

    with conexao_db() as conn:
        pendentes = conn.execute(
            "SELECT id, empresa_id FROM faturas WHERE status = 'pendente' AND due_date = %s ORDER BY id",
            (hoje,),
        ).fetchall()

    for fatura_id, empresa_id in pendentes:
        if not empresa_operacional(empresa_id):
            continue
        # "Reivindica" a fatura de forma atômica: se outra instância já pegou, pula.
        with conexao_db() as conn:
            f = conn.execute("""
                UPDATE faturas SET status = 'enviado'
                 WHERE empresa_id = %s AND id = %s AND status = 'pendente'
             RETURNING id, client_name, client_phone, service_desc, amount, due_date, pix_key, ai_message
            """, (empresa_id, fatura_id)).fetchone()
        if not f:
            continue

        _, client_name, client_phone, service_desc, amount, due_date, pix_key, ai_message = f
        try:
            msg = ai_message if ai_message else gerar_mensagem_ia(empresa_id, client_name, service_desc, amount, due_date, pix_key)
            sucesso = enviar_whatsapp_api(empresa_id, client_phone, msg)
        except Exception as erro:
            print(f"Erro ao enviar cobrança (empresa {empresa_id}, fatura {fatura_id}):", repr(erro), flush=True)
            sucesso = False

        if sucesso:
            print(f"Cobrança enviada com sucesso (empresa {empresa_id}, fatura {fatura_id}).", flush=True)
        else:
            # Devolve para pendente para poder tentar de novo.
            with conexao_db() as conn:
                conn.execute(
                    "UPDATE faturas SET status = 'pendente' WHERE empresa_id = %s AND id = %s AND status = 'enviado'",
                    (empresa_id, fatura_id),
                )
            print(f"Falha ao enviar cobrança (empresa {empresa_id}, fatura {fatura_id}).", flush=True)


def verificar_pagamentos_pix_pendentes():
    if not MP_ACCESS_TOKEN:
        return
    with conexao_db() as conn:
        pendentes = conn.execute("SELECT payment_id FROM pagamentos_pix WHERE status = 'pending'").fetchall()

    for (payment_id,) in pendentes:
        try:
            processar_atualizacao_pagamento_mp(payment_id)
        except Exception as e:
            print(f"Erro ao verificar Pix {payment_id}:", repr(e), flush=True)


# ---------------------------------------------------------------------------
# NÚCLEO MULTIEMPRESA
# Regra de ouro: a empresa vem SEMPRE da sessão validada no servidor (ou do vínculo
# validado da integração, nos webhooks). Nunca do navegador/URL/corpo da requisição.
# ---------------------------------------------------------------------------
def _mask(telefone):
    """Esconde o telefone nos logs (mostra só os 4 últimos dígitos)."""
    return "****" + str(telefone or "")[-4:]


_cache_simples = {}


def _cache_get(chave):
    item = _cache_simples.get(chave)
    if item and item[0] > time.time():
        return item[1]
    return None


def _cache_set(chave, valor, segundos=60):
    _cache_simples[chave] = (time.time() + segundos, valor)


def limpar_cache_empresa(empresa_id):
    for chave in list(_cache_simples):
        if isinstance(chave, tuple) and len(chave) > 1 and chave[1] == empresa_id:
            _cache_simples.pop(chave, None)


def config_empresa(empresa_id):
    """Nome da empresa + configurações (tabela configuracoes_empresa), com cache de 60s."""
    chave = ("config", empresa_id)
    guardado = _cache_get(chave)
    if guardado is not None:
        return guardado
    with conexao_db() as conn:
        emp = conn.execute("SELECT nome, segmento FROM empresas WHERE id = %s", (empresa_id,)).fetchone()
        linhas = conn.execute(
            "SELECT chave, valor FROM configuracoes_empresa WHERE empresa_id = %s", (empresa_id,)
        ).fetchall()
    cfg = {"nome": emp[0] if emp else "Empresa", "segmento": emp[1] if emp else "servicos"}
    cfg.update({k: v for k, v in linhas})
    _cache_set(chave, cfg)
    return cfg


def nome_publico(empresa_id):
    cfg = config_empresa(empresa_id)
    if cfg.get("nome_publico"):
        return cfg["nome_publico"]
    return "SERATE Serviços" if empresa_id == SERATE_EMPRESA_ID else cfg["nome"]


def chave_pix(empresa_id):
    cfg = config_empresa(empresa_id)
    if cfg.get("chave_pix"):
        return cfg["chave_pix"]
    return CHAVE_PIX_OFICIAL if empresa_id == SERATE_EMPRESA_ID else ""


def instrucoes_ia(empresa_id):
    cfg = config_empresa(empresa_id)
    if cfg.get("ia_instrucoes"):
        return cfg["ia_instrucoes"]
    if empresa_id == SERATE_EMPRESA_ID:
        return INSTRUCOES_IA_SERATE
    return INSTRUCOES_IA_GENERICA.replace("{NOME}", nome_publico(empresa_id))


def mensagem_boas_vindas(empresa_id):
    cfg = config_empresa(empresa_id)
    if cfg.get("mensagem_boas_vindas"):
        return cfg["mensagem_boas_vindas"]
    if empresa_id == SERATE_EMPRESA_ID:
        return MENSAGEM_BOAS_VINDAS_SERVICOS
    return f"Olá! Seja bem-vindo(a) à *{nome_publico(empresa_id)}*! Como posso ajudar?"


def catalogo_cobranca_empresa(empresa_id):
    """Serviços/preços da tela de cobrança. A SERATE usa a lista do código; as outras usam a
    configuração 'catalogo_cobranca' (JSON) ou ficam só com 'Outro serviço'."""
    if empresa_id == SERATE_EMPRESA_ID:
        return CATALOGO_COBRANCA
    bruto = config_empresa(empresa_id).get("catalogo_cobranca")
    if bruto:
        try:
            dados = json.loads(bruto)
            if isinstance(dados, dict) and dados:
                return dados
        except ValueError:
            pass
    return {"Geral": []}


def mp_configurado(empresa_id):
    """True se a empresa tem Mercado Pago ligado (credencial válida)."""
    cred = credenciais_integracao(empresa_id, "mercadopago")
    return bool(cred and cred.get("access_token"))


def empresa_operacional(empresa_id):
    """True se a empresa está ativa e com assinatura/teste em dia (usado por webhooks e tarefas)."""
    chave = ("operacional", empresa_id)
    guardado = _cache_get(chave)
    if guardado is not None:
        return guardado
    with conexao_db() as conn:
        row = conn.execute(
            "SELECT ativa, status_assinatura, teste_ate FROM empresas WHERE id = %s", (empresa_id,)
        ).fetchone()
    ok = False
    if row:
        ativa, status, teste_ate = row
        if ativa and status == "ativa":
            ok = True
        elif ativa and status == "teste":
            ok = teste_ate is None or teste_ate >= hoje_brasil()
    _cache_set(chave, ok, 30)
    return ok


def credenciais_integracao(empresa_id, tipo):
    """Credenciais da integração da EMPRESA. Nesta versão só existe a origem "env" (variáveis do
    Render), usada pela SERATE. Empresa sem integração cadastrada NÃO consegue enviar mensagens
    nem gerar cobranças com as credenciais de outra empresa."""
    chave = ("cred", empresa_id, tipo)
    guardado = _cache_get(chave)
    if guardado is not None:
        return guardado or None
    with conexao_db() as conn:
        row = conn.execute(
            "SELECT config FROM integracoes WHERE empresa_id = %s AND tipo = %s AND ativa ORDER BY id LIMIT 1",
            (empresa_id, tipo),
        ).fetchone()
    cred = None
    config = (row[0] or {}) if row else {}
    if config.get("origem") == "env":
        if tipo == "whatsapp":
            cred = {"token": WHATSAPP_TOKEN, "phone_id": WHATSAPP_PHONE_ID}
        elif tipo == "mercadopago":
            cred = {"access_token": MP_ACCESS_TOKEN, "notification_url": MP_NOTIFICATION_URL}
        elif tipo == "gemini":
            cred = {}
    _cache_set(chave, cred if cred is not None else False, 60)
    return cred


def resolver_empresa_por_phone_number_id(phone_number_id):
    """Descobre a empresa dona do número de WhatsApp que RECEBEU a mensagem.
    Só aceita vínculo validado (tabela integracoes ou o WHATSAPP_PHONE_ID configurado)."""
    if not phone_number_id:
        return None
    with conexao_db() as conn:
        row = conn.execute("""
            SELECT i.empresa_id FROM integracoes i JOIN empresas e ON e.id = i.empresa_id
             WHERE i.tipo = 'whatsapp' AND i.identificador_externo = %s AND i.ativa AND e.ativa
        """, (str(phone_number_id),)).fetchone()
    if row:
        empresa_id = row[0]
    elif WHATSAPP_PHONE_ID and str(phone_number_id) == str(WHATSAPP_PHONE_ID):
        empresa_id = SERATE_EMPRESA_ID
    else:
        return None
    return empresa_id if empresa_operacional(empresa_id) else None


def contexto_atual():
    """Usuário/empresa/papel da sessão, REVALIDADOS no banco (cache só durante a requisição).
    Se o usuário perdeu o acesso à empresa, a sessão deixa de valer na hora."""
    if hasattr(g, "_ctx"):
        return g._ctx
    ctx = None
    uid = session.get("usuario_id")
    eid = session.get("empresa_id")
    if uid and eid:
        with conexao_db() as conn:
            row = conn.execute("""
                SELECT u.id, u.usuario, u.nome, u.superadmin, ue.papel, e.id, e.nome, e.segmento,
                       e.plano, e.status_assinatura
                  FROM usuarios u
                  JOIN usuarios_empresas ue ON ue.usuario_id = u.id
                  JOIN empresas e ON e.id = ue.empresa_id
                 WHERE u.id = %s AND e.id = %s AND u.ativo AND ue.ativo AND e.ativa
            """, (uid, eid)).fetchone()
        if row:
            ctx = {
                "usuario_id": row[0], "usuario": row[1], "nome": row[2] or row[1],
                "superadmin": bool(row[3]), "papel": row[4], "empresa_id": row[5],
                "empresa_nome": row[6], "segmento": row[7], "plano": row[8], "status": row[9],
            }
    g._ctx = ctx
    return ctx


def empresa_id_atual():
    return contexto_atual()["empresa_id"]


def exige_papel(*papeis):
    def decorador(funcao):
        @wraps(funcao)
        def wrapper(*args, **kwargs):
            ctx = contexto_atual()
            if not ctx or ctx["papel"] not in papeis:
                if request.path.startswith("/api/"):
                    return jsonify({"erro": "sem_permissao"}), 403
                return "Sem permissão para esta área.", 403
            return funcao(*args, **kwargs)
        return wrapper
    return decorador


def exige_superadmin(funcao):
    @wraps(funcao)
    def wrapper(*args, **kwargs):
        ctx = contexto_atual()
        if not ctx or not ctx["superadmin"]:
            return "Sem permissão para esta área.", 403
        return funcao(*args, **kwargs)
    return wrapper


def empresas_do_usuario(usuario_id):
    with conexao_db() as conn:
        return conn.execute("""
            SELECT e.id, e.nome, ue.papel
              FROM usuarios_empresas ue JOIN empresas e ON e.id = ue.empresa_id
             WHERE ue.usuario_id = %s AND ue.ativo AND e.ativa
             ORDER BY e.nome
        """, (usuario_id,)).fetchall()


def usuario_pertence_a_empresa(usuario_id, empresa_id):
    with conexao_db() as conn:
        return conn.execute("""
            SELECT 1 FROM usuarios_empresas ue JOIN empresas e ON e.id = ue.empresa_id
             WHERE ue.usuario_id = %s AND ue.empresa_id = %s AND ue.ativo AND e.ativa
        """, (usuario_id, empresa_id)).fetchone() is not None


def registrar_auditoria(empresa_id, usuario_id, acao, detalhe=None):
    """Trilha de auditoria de ações administrativas e financeiras (nunca derruba a ação principal)."""
    try:
        with conexao_db() as conn:
            conn.execute(
                "INSERT INTO auditoria (empresa_id, usuario_id, acao, detalhe) VALUES (%s, %s, %s, %s::jsonb)",
                (empresa_id, usuario_id, acao, json.dumps(detalhe or {}, ensure_ascii=False, default=str)),
            )
    except Exception as erro:
        print("AUDITORIA_ERRO", repr(erro), flush=True)


# --- proteção simples contra tentativas de senha (por processo) ---
_tentativas_login = {}
_tentativas_lock = threading.Lock()
LIMITE_TENTATIVAS = 8
JANELA_TENTATIVAS_S = 600


def _chave_tentativa(usuario):
    ip = (request.headers.get("X-Forwarded-For", "").split(",")[0].strip() or request.remote_addr or "?")
    return (ip, (usuario or "").strip().lower())


def login_bloqueado(usuario):
    agora = time.time()
    with _tentativas_lock:
        lista = [t for t in _tentativas_login.get(_chave_tentativa(usuario), []) if agora - t < JANELA_TENTATIVAS_S]
        _tentativas_login[_chave_tentativa(usuario)] = lista
        return len(lista) >= LIMITE_TENTATIVAS


def registrar_falha_login(usuario):
    with _tentativas_lock:
        _tentativas_login.setdefault(_chave_tentativa(usuario), []).append(time.time())


def limpar_falhas_login(usuario):
    with _tentativas_lock:
        _tentativas_login.pop(_chave_tentativa(usuario), None)


HASH_FALSO = generate_password_hash("senha-falsa-para-igualar-o-tempo")


def autenticar(usuario, senha):
    """Devolve o id do usuário se usuário/senha estão certos e ele está ativo; senão None."""
    usuario = (usuario or "").strip().lower()
    with conexao_db() as conn:
        row = conn.execute(
            "SELECT id, senha_hash, ativo FROM usuarios WHERE lower(usuario) = %s", (usuario,)
        ).fetchone()
    # Confere sempre um hash (mesmo se o usuário não existe) para o tempo não revelar quem existe.
    ok = check_password_hash(row[1] if row else HASH_FALSO, senha or "")
    if row and ok and row[2]:
        return row[0]
    return None


def _slug_de(nome):
    base = unicodedata.normalize("NFKD", nome or "").encode("ascii", "ignore").decode("ascii").lower()
    base = re.sub(r"[^a-z0-9]+", "-", base).strip("-")
    return base or "empresa"


def criar_empresa(nome, segmento, criador_id):
    """Cria a empresa (em período de teste de 14 dias) e torna o criador 'dono'. Devolve o id."""
    nome = (nome or "").strip()
    if len(nome) < 2:
        raise ValueError("Informe o nome da empresa.")
    if segmento not in SEGMENTOS_VALIDOS:
        segmento = "outro"
    slug_base = _slug_de(nome)
    with conexao_db() as conn:
        slug, n = slug_base, 1
        while conn.execute("SELECT 1 FROM empresas WHERE slug = %s", (slug,)).fetchone():
            n += 1
            slug = f"{slug_base}-{n}"
        empresa_id = conn.execute("""
            INSERT INTO empresas (nome, slug, segmento, plano, status_assinatura, teste_ate)
            VALUES (%s, %s, %s, 'teste', 'teste', %s) RETURNING id
        """, (nome, slug, segmento, hoje_brasil() + timedelta(days=14))).fetchone()[0]
        conn.execute(
            "INSERT INTO usuarios_empresas (usuario_id, empresa_id, papel) VALUES (%s, %s, 'dono')",
            (criador_id, empresa_id),
        )
        for modulo in ("atendimento", "cobrancas"):
            conn.execute(
                "INSERT INTO modulos_empresa (empresa_id, modulo, ativo) VALUES (%s, %s, TRUE) ON CONFLICT DO NOTHING",
                (empresa_id, modulo),
            )
    return empresa_id


def listar_usuarios_empresa(empresa_id):
    with conexao_db() as conn:
        return conn.execute("""
            SELECT u.id, u.usuario, u.nome, ue.papel, ue.ativo
              FROM usuarios_empresas ue JOIN usuarios u ON u.id = ue.usuario_id
             WHERE ue.empresa_id = %s
             ORDER BY u.usuario
        """, (empresa_id,)).fetchall()


def criar_usuario_na_empresa(empresa_id, usuario, nome, senha, papel):
    """Cria um usuário NOVO e o vincula à empresa. Devolve (ok, mensagem)."""
    usuario = (usuario or "").strip().lower()
    if not re.fullmatch(r"[a-z0-9._-]{3,40}", usuario):
        return False, "Usuário: use de 3 a 40 letras minúsculas, números, ponto, hífen ou sublinhado."
    if len(senha or "") < 8:
        return False, "A senha precisa ter pelo menos 8 caracteres."
    if papel not in PAPEIS_VALIDOS:
        return False, "Papel inválido."
    with conexao_db() as conn:
        if conn.execute("SELECT 1 FROM usuarios WHERE lower(usuario) = %s", (usuario,)).fetchone():
            return False, "Esse nome de usuário já existe."
        novo_id = conn.execute(
            "INSERT INTO usuarios (usuario, nome, senha_hash) VALUES (%s, %s, %s) RETURNING id",
            (usuario, (nome or usuario).strip(), generate_password_hash(senha)),
        ).fetchone()[0]
        conn.execute(
            "INSERT INTO usuarios_empresas (usuario_id, empresa_id, papel) VALUES (%s, %s, %s)",
            (novo_id, empresa_id, papel),
        )
    return True, f"Usuário {usuario} criado."


def alterar_vinculo(empresa_id, usuario_id, papel, ativo):
    """Muda papel/ativo de um membro DA PRÓPRIA empresa. Não deixa a empresa sem nenhum 'dono'."""
    if papel not in PAPEIS_VALIDOS:
        return False, "Papel inválido."
    with conexao_db() as conn:
        atual = conn.execute(
            "SELECT papel, ativo FROM usuarios_empresas WHERE empresa_id = %s AND usuario_id = %s",
            (empresa_id, usuario_id),
        ).fetchone()
        if not atual:
            return False, "Usuário não encontrado nesta empresa."
        if atual[0] == "dono" and atual[1] and (papel != "dono" or not ativo):
            donos = conn.execute(
                "SELECT COUNT(*) FROM usuarios_empresas WHERE empresa_id = %s AND papel = 'dono' AND ativo",
                (empresa_id,),
            ).fetchone()[0]
            if donos <= 1:
                return False, "A empresa precisa ter pelo menos um dono ativo."
        conn.execute(
            "UPDATE usuarios_empresas SET papel = %s, ativo = %s WHERE empresa_id = %s AND usuario_id = %s",
            (papel, bool(ativo), empresa_id, usuario_id),
        )
    return True, "Alterado."


def vincular_usuario_existente(usuario, empresa_id, papel):
    """(Somente superadmin) vincula um usuário que já existe a uma empresa."""
    if papel not in PAPEIS_VALIDOS:
        return False, "Papel inválido."
    with conexao_db() as conn:
        u = conn.execute("SELECT id FROM usuarios WHERE lower(usuario) = %s", ((usuario or "").strip().lower(),)).fetchone()
        e = conn.execute("SELECT 1 FROM empresas WHERE id = %s", (empresa_id,)).fetchone()
        if not u or not e:
            return False, "Usuário ou empresa não encontrados."
        conn.execute("""
            INSERT INTO usuarios_empresas (usuario_id, empresa_id, papel) VALUES (%s, %s, %s)
            ON CONFLICT (usuario_id, empresa_id) DO UPDATE SET papel = EXCLUDED.papel, ativo = TRUE
        """, (u[0], empresa_id, papel))
    return True, "Vínculo criado."


def trocar_senha(usuario_id, senha_atual, senha_nova):
    if len(senha_nova or "") < 8:
        return False, "A nova senha precisa ter pelo menos 8 caracteres."
    with conexao_db() as conn:
        row = conn.execute("SELECT senha_hash FROM usuarios WHERE id = %s", (usuario_id,)).fetchone()
        if not row or not check_password_hash(row[0], senha_atual or ""):
            return False, "Senha atual incorreta."
        conn.execute("UPDATE usuarios SET senha_hash = %s WHERE id = %s", (generate_password_hash(senha_nova), usuario_id))
    return True, "Senha alterada."


def listar_todas_empresas():
    with conexao_db() as conn:
        return conn.execute(
            "SELECT id, nome, segmento, plano, status_assinatura, ativa FROM empresas ORDER BY id"
        ).fetchall()




# ---------------------------------------------------------------------------
# ROTAS
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# SEGURANÇA GERAL: CSRF, cabeçalhos e contexto dos templates
# ---------------------------------------------------------------------------
CSRF_ISENTOS = {"webhook", "webhook_mercadopago"}


def csrf_token():
    """Token por sessão, colocado em todos os formulários e enviado nos fetch POST."""
    if not session.get("csrf"):
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def verificar_csrf():
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return None
    if request.endpoint in CSRF_ISENTOS:
        return None  # webhooks vêm de fora (Meta / Mercado Pago), sem sessão de navegador
    esperado = session.get("csrf")
    enviado = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token") or ""
    if not esperado or not hmac.compare_digest(str(esperado), str(enviado)):
        if request.path.startswith("/api/"):
            return jsonify({"erro": "csrf_invalido"}), 403
        return "Sessão expirada ou requisição inválida. Volte, recarregue a página e tente de novo.", 403
    return None


@app.after_request
def cabecalhos_de_seguranca(resp):
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("X-Frame-Options", "DENY")
    resp.headers.setdefault("Referrer-Policy", "same-origin")
    return resp


@app.context_processor
def injetar_contexto():
    """Variáveis disponíveis em todos os templates (nome da empresa, papel do usuário...)."""
    if not session.get("usuario_id") or not session.get("empresa_id"):
        return {}
    ctx = contexto_atual()
    if not ctx:
        return {}
    if ctx["empresa_id"] == SERATE_EMPRESA_ID:
        sub = "Soluções Elétricas, Climatização e Automação"
    else:
        sub = SEGMENTO_ROTULOS.get(ctx["segmento"], "")
    return {
        "empresa_nome": ctx["empresa_nome"],
        "empresa_sub": sub,
        "papel": ctx["papel"],
        "eh_admin": ctx["papel"] in PAPEIS_ADMIN,
        "eh_superadmin": ctx["superadmin"],
        "usuario_nome": ctx["nome"],
        "varias_empresas": len(empresas_do_usuario(ctx["usuario_id"])) > 1,
    }


@app.route("/saude")
def saude():
    """Teste rápido de conexão com o banco. Abra no navegador: seu-site.onrender.com/saude"""
    try:
        with conexao_db() as conn:
            conn.execute("SELECT 1").fetchone()
            empresas = conn.execute("SELECT COUNT(*) FROM empresas").fetchone()[0]
        return jsonify({"status": "ok", "banco": "conectado", "empresas": empresas}), 200
    except Exception as erro:
        print("SAUDE_ERRO", repr(erro), flush=True)
        return jsonify({"status": "erro", "banco": "sem conexao (veja os Logs do Render)"}), 500


@app.route("/login", methods=["GET", "POST"])
def login():
    erro = None
    next_url = request.args.get("next") or request.form.get("next") or ""
    if not next_url.startswith("/") or next_url.startswith("//"):
        next_url = url_for("chat_painel")

    if request.method == "POST":
        usuario = (request.form.get("usuario") or "").strip()
        senha = request.form.get("senha") or ""
        if login_bloqueado(usuario):
            erro = "Muitas tentativas. Aguarde alguns minutos e tente de novo."
        else:
            uid = autenticar(usuario, senha)
            if not uid:
                registrar_falha_login(usuario)
                erro = "Usuário ou senha inválidos."
            else:
                limpar_falhas_login(usuario)
                empresas = empresas_do_usuario(uid)
                if not empresas:
                    erro = "Seu usuário não está vinculado a nenhuma empresa ativa."
                else:
                    session.clear()
                    session.permanent = True
                    session["usuario_id"] = uid
                    registrar_auditoria(empresas[0][0] if len(empresas) == 1 else None, uid, "login")
                    if len(empresas) == 1:
                        session["empresa_id"] = empresas[0][0]
                        return redirect(next_url)
                    session["proximo"] = next_url
                    return redirect(url_for("escolher_empresa"))

    return render_template_string(LOGIN_TEMPLATE, erro=erro, next_url=next_url)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/empresa/escolher", methods=["GET", "POST"])
def escolher_empresa():
    """Tela para quem pertence a mais de uma empresa escolher em qual vai trabalhar."""
    uid = session.get("usuario_id")
    if not uid:
        return redirect(url_for("login"))
    empresas = empresas_do_usuario(uid)
    if request.method == "POST":
        try:
            eid = int(request.form.get("empresa_id") or 0)
        except ValueError:
            eid = 0
        if not any(e[0] == eid for e in empresas):
            return "Empresa inválida.", 403
        session["empresa_id"] = eid
        destino = session.pop("proximo", None) or url_for("index")
        if not destino.startswith("/") or destino.startswith("//"):
            destino = url_for("index")
        registrar_auditoria(eid, uid, "empresa_escolhida")
        return redirect(destino)
    return render_template_string(ESCOLHER_EMPRESA_TEMPLATE, empresas=empresas)


@app.route("/empresa/trocar", methods=["POST"])
@login_obrigatorio
def trocar_empresa():
    ctx = contexto_atual()
    try:
        eid = int(request.form.get("empresa_id") or 0)
    except ValueError:
        eid = 0
    # A empresa só é aceita se o usuário realmente pertence a ela (validado no banco).
    if not usuario_pertence_a_empresa(ctx["usuario_id"], eid):
        return "Sem permissão para esta empresa.", 403
    session["empresa_id"] = eid
    registrar_auditoria(eid, ctx["usuario_id"], "empresa_trocada")
    return redirect(url_for("index"))


@app.route("/conta/senha", methods=["POST"])
@login_obrigatorio
def conta_senha():
    ctx = contexto_atual()
    ok, msg = trocar_senha(ctx["usuario_id"], request.form.get("senha_atual"), request.form.get("senha_nova"))
    registrar_auditoria(ctx["empresa_id"], ctx["usuario_id"], "senha_trocada" if ok else "senha_troca_falhou")
    return redirect(url_for("admin_painel", aviso=msg))


@app.route("/admin")
@login_obrigatorio
@exige_papel("dono", "admin")
def admin_painel():
    ctx = contexto_atual()
    eid = ctx["empresa_id"]
    with conexao_db() as conn:
        info = conn.execute(
            "SELECT segmento, plano, status_assinatura, teste_ate FROM empresas WHERE id = %s", (eid,)
        ).fetchone()
    return render_template_string(
        ADMIN_TEMPLATE,
        aviso=request.args.get("aviso"),
        empresa_info=info,
        usuarios=listar_usuarios_empresa(eid),
        minhas_empresas=empresas_do_usuario(ctx["usuario_id"]),
        papeis=PAPEIS_VALIDOS,
        segmentos=SEGMENTOS_VALIDOS,
        empresas_todas=listar_todas_empresas() if ctx["superadmin"] else [],
    )


@app.route("/admin/usuarios/criar", methods=["POST"])
@login_obrigatorio
@exige_papel("dono", "admin")
def admin_criar_usuario():
    ctx = contexto_atual()
    papel = request.form.get("papel") or "atendente"
    # Só um 'dono' pode criar outro 'dono'.
    if papel == "dono" and ctx["papel"] != "dono":
        return redirect(url_for("admin_painel", aviso="Só um dono pode criar outro dono."))
    ok, msg = criar_usuario_na_empresa(
        ctx["empresa_id"], request.form.get("usuario"), request.form.get("nome"),
        request.form.get("senha"), papel,
    )
    registrar_auditoria(ctx["empresa_id"], ctx["usuario_id"], "usuario_criado" if ok else "usuario_criacao_falhou",
                        {"usuario": (request.form.get("usuario") or "").strip().lower(), "papel": papel})
    return redirect(url_for("admin_painel", aviso=msg))


@app.route("/admin/usuarios/vinculo", methods=["POST"])
@login_obrigatorio
@exige_papel("dono", "admin")
def admin_alterar_vinculo():
    ctx = contexto_atual()
    try:
        alvo = int(request.form.get("usuario_id") or 0)
    except ValueError:
        alvo = 0
    papel = request.form.get("papel") or ""
    if ctx["papel"] != "dono":
        # admin não mexe em donos nem promove ninguém a dono
        with conexao_db() as conn:
            atual = conn.execute(
                "SELECT papel FROM usuarios_empresas WHERE empresa_id = %s AND usuario_id = %s",
                (ctx["empresa_id"], alvo),
            ).fetchone()
        if papel == "dono" or (atual and atual[0] == "dono"):
            return redirect(url_for("admin_painel", aviso="Só um dono pode alterar donos."))
    ok, msg = alterar_vinculo(ctx["empresa_id"], alvo, papel, request.form.get("ativo") == "1")
    registrar_auditoria(ctx["empresa_id"], ctx["usuario_id"], "vinculo_alterado" if ok else "vinculo_alteracao_falhou",
                        {"usuario_id": alvo, "papel": papel, "ativo": request.form.get("ativo")})
    return redirect(url_for("admin_painel", aviso=msg))


@app.route("/admin/empresas/criar", methods=["POST"])
@login_obrigatorio
@exige_superadmin
def admin_criar_empresa():
    ctx = contexto_atual()
    try:
        novo_id = criar_empresa(request.form.get("nome"), request.form.get("segmento"), ctx["usuario_id"])
    except ValueError as erro:
        return redirect(url_for("admin_painel", aviso=str(erro)))
    registrar_auditoria(novo_id, ctx["usuario_id"], "empresa_criada", {"nome": request.form.get("nome")})
    return redirect(url_for("admin_painel", aviso=f"Empresa criada (id {novo_id}). Use 'Trocar empresa' para entrar nela."))


@app.route("/admin/vincular", methods=["POST"])
@login_obrigatorio
@exige_superadmin
def admin_vincular():
    ctx = contexto_atual()
    try:
        alvo_empresa = int(request.form.get("empresa_id") or 0)
    except ValueError:
        alvo_empresa = 0
    ok, msg = vincular_usuario_existente(request.form.get("usuario"), alvo_empresa, request.form.get("papel"))
    registrar_auditoria(alvo_empresa or None, ctx["usuario_id"], "usuario_vinculado" if ok else "vinculo_falhou",
                        {"usuario": (request.form.get("usuario") or "").strip().lower(), "papel": request.form.get("papel")})
    return redirect(url_for("admin_painel", aviso=msg))


@app.route("/api/pix/criar", methods=["POST"])
@login_obrigatorio
def api_pix_criar():
    ctx = contexto_atual()
    empresa_id = ctx["empresa_id"]
    dados = request.json or {}
    amount = dados.get("amount")
    description = (dados.get("description") or "Serviço " + nome_publico(empresa_id)).strip()
    phone = somente_digitos(dados.get("phone")) or None
    fatura_id = dados.get("fatura_id")
    payer_name = (dados.get("payer_name") or "").strip() or None
    payer_email = (dados.get("payer_email") or "cliente@serateservicos.com.br").strip()

    try:
        valor = float(amount)
    except (TypeError, ValueError):
        valor = 0
    if valor <= 0:
        return jsonify({"erro": "valor_invalido"}), 400

    if fatura_id is not None:
        # A fatura informada precisa ser DESTA empresa (evita mexer em dados de outra).
        try:
            fatura_id = int(fatura_id)
        except (TypeError, ValueError):
            return jsonify({"erro": "fatura_invalida"}), 400
        with conexao_db() as conn:
            existe = conn.execute(
                "SELECT 1 FROM faturas WHERE id = %s AND empresa_id = %s", (fatura_id, empresa_id)
            ).fetchone()
        if not existe:
            return jsonify({"erro": "fatura_nao_encontrada"}), 404

    try:
        pix_info = criar_pagamento_pix_mp(
            empresa_id,
            amount=valor,
            description=description,
            payer_email=payer_email,
            phone=phone,
            fatura_id=fatura_id,
            payer_name=payer_name,
        )
        if phone and pix_info.get("qr_code"):
            enviar_mensagem_pix_gerado(empresa_id, phone, valor, description, pix_info)
        registrar_auditoria(empresa_id, ctx["usuario_id"], "pix_criado_api",
                            {"payment_id": pix_info.get("id"), "valor": valor})
        return jsonify({"status": "ok", "pix": pix_info}), 201
    except Exception as e:
        print("Erro ao criar Pix MP:", repr(e), flush=True)
        return jsonify({"erro": "falha_ao_criar_pix"}), 500


@app.route("/api/pix/consultar/<payment_id>")
@login_obrigatorio
def api_pix_consultar(payment_id):
    empresa_id = empresa_id_atual()
    # O pagamento precisa pertencer a esta empresa; senão responde como se não existisse.
    with conexao_db() as conn:
        dono = conn.execute(
            "SELECT 1 FROM pagamentos_pix WHERE empresa_id = %s AND payment_id = %s",
            (empresa_id, str(payment_id)),
        ).fetchone()
    if not dono:
        return jsonify({"erro": "pagamento_nao_encontrado"}), 404
    try:
        dados = consultar_pagamento_mp(empresa_id, payment_id)
        status_mp = processar_atualizacao_pagamento_mp(payment_id)
        return jsonify({
            "id": str(payment_id),
            "status": status_mp,
            "payer_name": extrair_nome_pagador_mp(dados),
            "date_approved": dados.get("date_approved"),
        })
    except Exception as e:
        print("Erro ao consultar Pix MP:", repr(e), flush=True)
        return jsonify({"erro": "falha_ao_consultar_pix"}), 500


@app.route("/webhook/mercadopago", methods=["POST"])
def webhook_mercadopago():
    """Notificação do Mercado Pago. A empresa NÃO vem do corpo da notificação: é descoberta pelo
    registro do pagamento que nós mesmos criamos (pagamento desconhecido é ignorado).
    (Verificação de assinatura x-signature: próxima etapa — exige o segredo do webhook no Render.)"""
    payload = request.get_json(silent=True) or {}
    print("Webhook Mercado Pago recebido.", flush=True)

    payment_id = None
    data_obj = payload.get("data") or {}
    if data_obj.get("id"):
        payment_id = str(data_obj.get("id"))
    elif request.args.get("data.id"):
        payment_id = str(request.args.get("data.id"))
    elif request.args.get("id") and request.args.get("topic") == "payment":
        payment_id = str(request.args.get("id"))

    if payment_id:
        try:
            status_atual = processar_atualizacao_pagamento_mp(payment_id)
            print(f"Pix {payment_id} processado. Status atual: {status_atual}", flush=True)
        except Exception as e:
            print(f"Falha ao processar webhook MP {payment_id}:", repr(e), flush=True)

    return jsonify({"status": "recebido"}), 200


@app.route("/api/chat/mensagens")
@login_obrigatorio
def api_chat_mensagens():
    empresa_id = empresa_id_atual()
    phone_limpo = somente_digitos(request.args.get("phone"))
    if phone_limpo:
        marcar_como_lido(empresa_id, phone_limpo)
    contatos = listar_contatos_conversa(empresa_id)
    mensagens_raw = buscar_historico_conversa(empresa_id, phone_limpo, limite=100) if phone_limpo else []
    mensagens_json = [
        {"id": m[0], "role": m[1], "message": m[2], "created_at": m[3]}
        for m in mensagens_raw
    ]
    return jsonify({
        "phone": phone_limpo,
        "pausado": ia_esta_pausada(empresa_id, phone_limpo) if phone_limpo else False,
        "mensagens": mensagens_json,
        "contatos": contatos,
    })


@app.route("/api/chat/enviar", methods=["POST"])
@login_obrigatorio
def api_chat_enviar():
    empresa_id = empresa_id_atual()
    dados = request.json or {}
    phone = somente_digitos(dados.get("phone"))
    mensagem = (dados.get("mensagem") or "").strip()
    if not phone or not mensagem:
        return jsonify({"ok": False, "erro": "Informe o número e a mensagem."}), 400

    sucesso = enviar_whatsapp_api(empresa_id, phone, mensagem)
    if sucesso:
        registrar_mensagem_conversa(empresa_id, phone, "atendente", mensagem)
        return jsonify({"ok": True})
    return jsonify({"ok": False, "erro": "Falha ao enviar pela API do WhatsApp. Veja os logs."}), 502


@app.route("/chat")
@login_obrigatorio
def chat_painel():
    empresa_id = empresa_id_atual()
    phone_ativo = somente_digitos(request.args.get("phone")) or None
    if phone_ativo:
        marcar_como_lido(empresa_id, phone_ativo)
    contatos = listar_contatos_conversa(empresa_id)
    mensagens_raw = buscar_historico_conversa(empresa_id, phone_ativo, limite=100) if phone_ativo else []
    mensagens = [
        {"id": m[0], "role": m[1], "message": m[2], "created_at": m[3]}
        for m in mensagens_raw
    ]
    pausado_ativo = ia_esta_pausada(empresa_id, phone_ativo) if phone_ativo else False
    nome_ativo = nome_do_contato(empresa_id, phone_ativo) if phone_ativo else None

    return render_template_string(
        CHAT_TEMPLATE,
        contatos=contatos,
        phone_ativo=phone_ativo,
        nome_ativo=nome_ativo,
        mensagens=mensagens,
        pausado_ativo=pausado_ativo,
    )


@app.route("/chat/pausa/<phone>", methods=["POST"])
@login_obrigatorio
def alternar_pausa(phone):
    ctx = contexto_atual()
    empresa_id = ctx["empresa_id"]
    phone_limpo = somente_digitos(phone)
    if phone_limpo:
        novo_estado = not ia_esta_pausada(empresa_id, phone_limpo)
        definir_pausa_ia(empresa_id, phone_limpo, novo_estado)
        registrar_auditoria(empresa_id, ctx["usuario_id"], "ia_pausada" if novo_estado else "ia_reativada",
                            {"telefone": _mask(phone_limpo)})
    return redirect(url_for("chat_painel", phone=phone_limpo))


@app.route("/")
@login_obrigatorio
def index():
    return render_template_string(DASHBOARD_TEMPLATE)


@app.route("/cobrancas", methods=["GET", "POST"])
@login_obrigatorio
def cobrancas():
    ctx = contexto_atual()
    empresa_id = ctx["empresa_id"]
    hoje = hoje_brasil().isoformat()

    if request.method == "POST":
        acao = request.form.get("acao")
        aviso = None

        if acao in ("cadastrar", "enviar_pix_agora"):
            try:
                client_name = (request.form.get("client_name") or "").strip()
                client_phone = normalizar_telefone(request.form.get("client_phone"))
                service_desc = (request.form.get("service_desc") or "").strip()
                amount = float((request.form.get("amount") or "0").replace(",", "."))
                due_date = request.form.get("due_date") or hoje
            except ValueError:
                return redirect(url_for("cobrancas", aviso="Valor inválido."))

            if not client_name or not client_phone or not service_desc or amount <= 0:
                return redirect(url_for("cobrancas", aviso="Preencha cliente, serviço e valor."))

            chave = chave_pix(empresa_id)
            if acao == "cadastrar":
                ai_msg = gerar_mensagem_ia(empresa_id, client_name, service_desc, amount, due_date, chave)
                with conexao_db() as conn:
                    conn.execute("""
                        INSERT INTO faturas (empresa_id, client_name, client_phone, service_desc, amount, due_date, pix_key, status, ai_message)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, 'pendente', %s)
                    """, (empresa_id, client_name, client_phone, service_desc, amount, due_date, chave, ai_msg))
                registrar_auditoria(empresa_id, ctx["usuario_id"], "fatura_agendada",
                                    {"valor": amount, "vencimento": due_date})
                aviso = "Lembrete agendado. A mensagem sai no dia do vencimento, às 8h."
            else:
                with conexao_db() as conn:
                    fatura_id = conn.execute("""
                        INSERT INTO faturas (empresa_id, client_name, client_phone, service_desc, amount, due_date, pix_key, status, ai_message)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, 'enviado', '')
                        RETURNING id
                    """, (empresa_id, client_name, client_phone, service_desc, amount, due_date, chave)).fetchone()[0]
                try:
                    info = gerar_e_enviar_pix(empresa_id, fatura_id, client_name, client_phone, service_desc, amount)
                    registrar_auditoria(empresa_id, ctx["usuario_id"], "pix_enviado",
                                        {"fatura_id": fatura_id, "payment_id": info.get("id"), "valor": amount})
                    aviso = f"Pix gerado (ID #{info['id']}) e enviado no WhatsApp de {client_name}."
                except Exception as e:
                    print("Erro ao gerar Pix:", repr(e), flush=True)
                    aviso = f"A fatura foi salva, mas deu erro ao gerar o Pix: {e}"

        elif acao == "gerar_pix_fatura":
            try:
                fatura_id = int(request.form.get("fatura_id") or 0)
            except ValueError:
                fatura_id = 0
            with conexao_db() as conn:
                f = conn.execute(
                    "SELECT id, client_name, client_phone, service_desc, amount FROM faturas "
                    "WHERE id = %s AND empresa_id = %s",
                    (fatura_id, empresa_id),
                ).fetchone()
            if f:
                f_id, c_name, c_phone, s_desc, amt = f
                try:
                    info = gerar_e_enviar_pix(empresa_id, f_id, c_name, c_phone, s_desc, amt)
                    registrar_auditoria(empresa_id, ctx["usuario_id"], "pix_enviado",
                                        {"fatura_id": f_id, "payment_id": info.get("id"), "valor": amt})
                    aviso = f"Pix gerado (ID #{info['id']}) e enviado no WhatsApp!"
                except Exception as e:
                    print("Erro ao gerar Pix:", repr(e), flush=True)
                    aviso = f"Erro ao gerar Pix: {e}"
            else:
                aviso = "Fatura não encontrada."

        elif acao == "apagar_tudo":
            if ctx["papel"] not in PAPEIS_ADMIN:
                return "Só dono ou admin pode apagar as faturas.", 403
            with conexao_db() as conn:
                apagadas = conn.execute(
                    "DELETE FROM faturas WHERE empresa_id = %s", (empresa_id,)
                ).rowcount
            registrar_auditoria(empresa_id, ctx["usuario_id"], "faturas_apagadas", {"quantidade": apagadas})
            aviso = "Todas as faturas desta empresa foram apagadas."

        return redirect(url_for("cobrancas", aviso=aviso or ""))

    # GET
    phone_pre = somente_digitos(request.args.get("phone"))
    nome_pre = (request.args.get("nome") or "").strip()
    aviso = request.args.get("aviso")

    clientes = listar_clientes_para_cobranca(empresa_id)
    if phone_pre and phone_pre not in [c["phone"] for c in clientes]:
        clientes.insert(0, {"phone": phone_pre, "nome": nome_pre or phone_pre})

    with conexao_db() as conn:
        faturas = conn.execute("""
            SELECT id, client_name, service_desc, amount, due_date, status, ai_message, client_phone
              FROM faturas WHERE empresa_id = %s ORDER BY id DESC
        """, (empresa_id,)).fetchall()
        pagamentos = conn.execute(f"""
            SELECT payment_id, phone, payer_name, amount, status, description,
                   to_char(updated_at, {FMT_TS}), qr_code
              FROM pagamentos_pix
             WHERE empresa_id = %s
             ORDER BY id DESC
             LIMIT 25
        """, (empresa_id,)).fetchall()

    return render_template_string(
        COBRANCAS_TEMPLATE,
        faturas=faturas,
        pagamentos=pagamentos,
        aviso=aviso,
        clientes=clientes,
        phone_pre=phone_pre,
        nome_pre=nome_pre,
        catalogo=catalogo_cobranca_empresa(empresa_id),
        hoje=hoje,
    )



def sincronizar_cliente_whatsapp(empresa_id, telefone):
    """Cria/atualiza a presença do contato no CRM sem sobrescrever dados manuais."""
    numero = somente_digitos(str(telefone or ""))
    if len(numero) < 10:
        return
    try:
        with conexao_db() as conn:
            conn.execute("""
                INSERT INTO clientes (empresa_id,nome,telefone,origem)
                VALUES (%s,%s,%s,'whatsapp')
                ON CONFLICT (empresa_id,telefone) DO UPDATE
                    SET atualizado_em=CURRENT_TIMESTAMP
            """, (empresa_id, numero, numero))
    except Exception as erro:
        # O CRM é opcional até a migração ser instalada; não interromper o atendimento.
        print("CRM_WHATSAPP_SYNC_INDISPONIVEL", repr(erro), flush=True)


def processar_lote_whatsapp(empresa_id, numero_cliente, lote):
    """Processa um lote já reivindicado da fila, fora da requisição do webhook."""
    if not lote:
        return jsonify({"status": "sem_mensagens_pendentes"}), 200
    t_inicio_lote = time.perf_counter()
    final_tel = str(numero_cliente)[-4:]
    nome_pub = nome_publico(empresa_id)
    eh_serate = (empresa_id == SERATE_EMPRESA_ID)
    sincronizar_cliente_whatsapp(empresa_id, numero_cliente)

    textos_lote = [linha[1].strip() for linha in lote if linha[1] and linha[1].strip()]
    msg_recebida = "\n".join(textos_lote) or "[Imagem enviada pelo cliente]"
    imagens_lote = [linha for linha in lote if linha[2]]
    imagem_bytes = None
    mime_type = "image/jpeg"
    if imagens_lote:
        # Baixa e persiste cada foto recebida; a análise usa a mais recente do lote.
        for imagem_lote in imagens_lote:
            try:
                bytes_foto, mime_baixado = baixar_midia_whatsapp(empresa_id, imagem_lote[2])
                if bytes_foto:
                    salvar_imagem_conversa(empresa_id, numero_cliente, imagem_lote[4], bytes_foto, mime_baixado or imagem_lote[3])
                    imagem_bytes = bytes_foto
                    mime_type = mime_baixado or imagem_lote[3] or "image/jpeg"
                else:
                    print(f"IMAGEM_NAO_BAIXADA telefone={_mask(numero_cliente)} media_id={imagem_lote[2]}", flush=True)
            except Exception as erro_img:
                print(f"ERRO_BAIXAR_IMAGEM telefone={_mask(numero_cliente)} media_id={imagem_lote[2]} erro={repr(erro_img)}", flush=True)
        if len(imagens_lote) > 1:
            msg_recebida += f"\n[O cliente enviou {len(imagens_lote)} imagens nesta sequência; a mais recente disponível foi anexada para análise.]"
    elif mensagem_se_refere_a_imagem(msg_recebida):
        # Perguntas posteriores como “o que tem na foto?” recuperam a última foto.
        imagem_bytes, mime_salvo, imagem_salva_id = buscar_ultima_imagem_conversa(empresa_id, numero_cliente)
        if imagem_bytes:
            mime_type = mime_salvo or "image/jpeg"
            print(f"MEMORIA_VISUAL_RECUPERADA telefone={_mask(numero_cliente)} imagem_id={imagem_salva_id}", flush=True)
        else:
            print(f"MEMORIA_VISUAL_INDISPONIVEL telefone={_mask(numero_cliente)}", flush=True)

    historico_anterior = buscar_historico_conversa(empresa_id, numero_cliente, limite=14)
    for linha in lote:
        texto_individual = (linha[1] or "[Imagem enviada pelo cliente]").strip()
        registrar_mensagem_conversa(empresa_id, numero_cliente, "cliente", texto_individual)

    if ia_esta_pausada(empresa_id, numero_cliente):
        print(f"IA pausada para {_mask(numero_cliente)}. Aguardando resposta manual em /chat.", flush=True)
        return jsonify({"status": "pausado"}), 200

    msg_lower = msg_recebida.lower()

    # Se perguntar se foi pago ou mandar comprovante, confere último Pix do número no Mercado Pago
    if any(p in msg_lower for p in ["foi pago", "ja paguei", "já paguei", "confirmou", "pagou", "comprovante"]) and mp_configurado(empresa_id):
        ult_pix = buscar_ultimo_pix_telefone(empresa_id, numero_cliente)
        if ult_pix:
            pay_id, amt, desc, st, payer_nm, _ = ult_pix
            try:
                st_atual = processar_atualizacao_pagamento_mp(pay_id)
                if st_atual == "approved":
                    resp_pago = (
                        f"Sim! O Pix de R$ {float(amt):.2f} ({desc}, ID #{pay_id}) já consta como *APROVADO* no Mercado Pago"
                        + (f" em nome de *{payer_nm}*." if payer_nm else ".")
                    )
                else:
                    resp_pago = (
                        f"Ainda consta como *pendente* no Mercado Pago o Pix de R$ {float(amt):.2f} ({desc}, ID #{pay_id}). "
                        f"Assim que aprovar, eu te aviso na hora!"
                    )
                registrar_mensagem_conversa(empresa_id, numero_cliente, "assistente", resp_pago)
                enviar_whatsapp_api(empresa_id, numero_cliente, resp_pago)
                return jsonify({"status": "status_pix_consultado"}), 200
            except Exception as e:
                print("Erro ao checar Pix a pedido do cliente:", repr(e), flush=True)

    # Fluxo de Pix conversacional: identifica o valor, pede confirmação explícita
    # e só então cria a cobrança no Mercado Pago.
    if mp_configurado(empresa_id):
        # Detecta pedidos de pagamento em linguagem natural, inclusive
        # "queria fazer o pagamento" e "quero pagar 1 real".
        termos_pix = (
            "pix", "gerar pix", "gera pix", "mandar pix", "me manda o pix",
            "link de pagamento", "link para pagar", "quero pagar", "queria pagar",
            "pagar agora", "fazer pagamento", "fazer o pagamento",
            "quero fazer pagamento", "quero fazer o pagamento",
            "preciso pagar", "gostaria de pagar", "pagamento"
        )
        confirmacoes = {
            "sim", "s", "confirmo", "pode gerar", "pode fazer", "pode mandar",
            "pode prosseguir", "pode sim", "isso", "correto", "confirmado",
            "está correto", "esta correto", "tudo certo", "ok", "okay"
        }
        cancelamentos = {"não", "nao", "cancela", "cancelar", "deixa", "deixa pra lá", "deixa pra la"}
        solicitacao_atual = buscar_solicitacao_pix(empresa_id, numero_cliente)
        texto_limpo = msg_lower.strip().rstrip(".!? ")

        if solicitacao_atual and texto_limpo in cancelamentos:
            excluir_solicitacao_pix(empresa_id, numero_cliente)
            resposta = "Sem problema! Não vou gerar nenhuma cobrança. Se precisar, é só me chamar. 😊"
            registrar_mensagem_conversa(empresa_id, numero_cliente, "assistente", resposta)
            enviar_whatsapp_api(empresa_id, numero_cliente, resposta)
            return jsonify({"status": "pix_cancelado"}), 200

        if solicitacao_atual:
            valor_pendente, descricao_pendente, nome_pendente = solicitacao_atual
            valor_informado = extrair_valor_mensagem(msg_recebida)
            if valor_pendente is None and valor_informado:
                valor_pendente = valor_informado
                descricao_pendente = descricao_pendente or f"Pagamento de serviço {nome_pub}"
                salvar_solicitacao_pix(empresa_id, numero_cliente, valor_pendente, descricao_pendente, nome_pendente)
                resposta = f"Perfeito! O valor informado é *R$ {valor_pendente:.2f}*. Confirma que posso gerar o Pix nesse valor?"
                registrar_mensagem_conversa(empresa_id, numero_cliente, "assistente", resposta)
                enviar_whatsapp_api(empresa_id, numero_cliente, resposta)
                return jsonify({"status": "aguardando_confirmacao_pix"}), 200

            if valor_pendente is not None and texto_limpo in confirmacoes:
                try:
                    pix_info = criar_pagamento_pix_mp(empresa_id, 
                        amount=float(valor_pendente),
                        description=descricao_pendente or f"Pagamento de serviço {nome_pub}",
                        phone=numero_cliente,
                        payer_name=nome_pendente,
                    )
                    if not pix_info.get("ticket_url") and not pix_info.get("qr_code"):
                        raise RuntimeError("Mercado Pago não retornou link nem código Pix.")
                    excluir_solicitacao_pix(empresa_id, numero_cliente)
                    enviar_mensagem_pix_gerado(empresa_id, numero_cliente, float(valor_pendente), descricao_pendente or f"Pagamento de serviço {nome_pub}", pix_info)
                    return jsonify({"status": "pix_gerado"}), 200
                except Exception as erro_pix:
                    print("Erro ao gerar Pix solicitado pelo cliente:", repr(erro_pix), flush=True)
                    resposta = "Tive uma dificuldade para gerar o Pix agora. Não houve cobrança confirmada; vou precisar que a equipe verifique o sistema."
                    registrar_mensagem_conversa(empresa_id, numero_cliente, "assistente", resposta)
                    enviar_whatsapp_api(empresa_id, numero_cliente, resposta)
                    return jsonify({"status": "erro_pix"}), 200

            if valor_pendente is not None:
                resposta = f"Só confirmando: posso gerar um Pix de *R$ {float(valor_pendente):.2f}* referente a *{descricao_pendente}*?"
                registrar_mensagem_conversa(empresa_id, numero_cliente, "assistente", resposta)
                enviar_whatsapp_api(empresa_id, numero_cliente, resposta)
                return jsonify({"status": "aguardando_confirmacao_pix"}), 200

        if any(t in msg_lower for t in termos_pix):
            valor = extrair_valor_mensagem(msg_recebida)
            fatura = buscar_ultima_fatura_por_telefone(empresa_id, numero_cliente)
            nome_cliente = None
            descricao = f"Pagamento de serviço {nome_pub}"
            if fatura:
                fatura_id, nome_cliente, desc_fatura, valor_fatura, status_fatura = fatura
                if status_fatura == "pago":
                    resposta = "Encontrei uma fatura que já consta como paga. Você quer pagar outro serviço?"
                    registrar_mensagem_conversa(empresa_id, numero_cliente, "assistente", resposta)
                    enviar_whatsapp_api(empresa_id, numero_cliente, resposta)
                    return jsonify({"status": "fatura_ja_paga"}), 200
                descricao = desc_fatura or descricao
                if valor is None:
                    valor = float(valor_fatura)
            salvar_solicitacao_pix(empresa_id, numero_cliente, valor, descricao, nome_cliente)
            if valor is None:
                resposta = "Claro! Qual valor você deseja pagar?"
            else:
                resposta = f"Claro! Tenho o valor de *R$ {float(valor):.2f}* para *{descricao}*. Confirma que posso gerar o Pix pelo Mercado Pago?"
            registrar_mensagem_conversa(empresa_id, numero_cliente, "assistente", resposta)
            enviar_whatsapp_api(empresa_id, numero_cliente, resposta)
            return jsonify({"status": "aguardando_dados_pix" if valor is None else "aguardando_confirmacao_pix"}), 200

    saudacoes_iniciais = {"oi", "olá", "ola", "bom dia", "boa tarde", "boa noite", "oii", "oie"}
    if not imagem_bytes and len(historico_anterior) == 0 and msg_recebida.lower() in saudacoes_iniciais:
        registrar_mensagem_conversa(empresa_id, numero_cliente, "assistente", mensagem_boas_vindas(empresa_id))
        enviar_whatsapp_api(empresa_id, numero_cliente, mensagem_boas_vindas(empresa_id))
        return jsonify({"status": "recebido"}), 200

    servicos_achados = buscar_servicos_relevantes(empresa_id, msg_recebida)
    if not servicos_achados and historico_anterior:
        contexto_msg = " ".join([m for _, _, m, *_ in historico_anterior[-6:]])
        servicos_achados = buscar_servicos_relevantes(empresa_id, contexto_msg)

    contexto_catalogo = msg_recebida
    if historico_anterior:
        contexto_catalogo += " " + " ".join([m for _, _, m, *_ in historico_anterior[-6:]])
    catalogo_comercial = buscar_catalogo_comercial_empresa(empresa_id, contexto_catalogo)

    ja_tem, falta_avaliar = resumir_dados_ja_informados(historico_anterior, msg_recebida)

    if servicos_achados:
        base_conhecimento = "\n".join([
            f"- {s['nome']} ({s['segmento']}): Como é feito: {s['como_e_feito']} | Orientações: {s['perguntas_graduais']}"
            for s in servicos_achados[:3]
        ])
    else:
        base_conhecimento = (
            "- Serviços da Serate Serviços: elétrica residencial/comercial/industrial, quadros e comandos, "
            "refrigeração e ar-condicionado (split, piso-teto, cassete, inverter, geladeiras e freezers), "
            "segurança eletrônica, automação (residencial/Alexa e industrial/bombas), redes/cabeamento/antenas, "
            "interfonia/telefonia, alarmes/incêndio, SPDA/aterramento/geradores/transformadores/subestações, "
            "PMOC (Plano de Manutenção, Operação e Controle) e soluções de inteligência artificial, "
            "incluindo atendentes virtuais personalizados e automação de atendimento, cobranças e pagamentos "
            "pelo WhatsApp; além de solda, grades, hidráulica e reparos gerais."
        )

    if catalogo_comercial:
        linhas_catalogo = []
        for item in catalogo_comercial:
            preco_txt = f" | Preço-base cadastrado: R$ {item['preco']:.2f}" if item["preco"] is not None else ""
            duracao_txt = f" | Duração estimada: {item['duracao']} minutos" if item["duracao"] else ""
            descricao_txt = f" | {item['descricao']}" if item["descricao"] else ""
            linhas_catalogo.append(f"- {item['nome']} ({item['categoria']}){preco_txt}{duracao_txt}{descricao_txt}")
        base_conhecimento += "\nCatálogo comercial ativo da empresa (valores de referência, sujeitos à confirmação):\n" + "\n".join(linhas_catalogo)

    if not eh_serate and not servicos_achados and not catalogo_comercial:
        base_conhecimento = "- Nenhum serviço cadastrado para esta empresa. Use apenas o que o cliente informar e diga que a equipe confirma os detalhes."

    fontes_empresa = buscar_fontes_conhecimento_empresa(empresa_id)
    if fontes_empresa:
        blocos_fontes = []
        for fonte in fontes_empresa:
            origem = f" (fonte: {fonte['fonte']})" if fonte.get("fonte") else ""
            blocos_fontes.append(f"- {fonte['titulo']}{origem}: {fonte['conteudo']}")
        base_conhecimento += "\\nBase de conhecimento aprovada desta empresa (use como referência, sem inventar dados):\\n" + "\\n".join(blocos_fontes)

    historico_texto = "\n".join([
        f"{'Cliente' if r == 'cliente' else 'Serate'}: {m}"
        for _, r, m, *_ in historico_anterior
    ])

    if eh_serate:
        prompt_chat = (
            instrucoes_ia(empresa_id)
            + "\n\nREGRAS ESPECÍFICAS DESTE ATENDIMENTO:\n"
            + ("1) A imagem está anexada nesta solicitação: analise somente o que for realmente visível. Se não conseguir identificar com segurança, diga isso e peça outra foto ou informação.\n" if imagem_bytes else "1) Nenhuma imagem está anexada nesta solicitação. NÃO diga que viu, analisou ou identificou uma foto/equipamento. Use apenas o texto e o histórico; se o cliente perguntar sobre uma foto que não está disponível, peça que a reenvie.\n")
            + "2) NUNCA repita perguntas sobre algo que já está em 'Já informado'.\n"
            "3) Foque só no básico que falta: o que precisa ser feito, o bloco se for condomínio/prédio "
            "com vários blocos, o local/endereço e o dia/período. NÃO pergunte sobre fornecimento de materiais "
            "nos serviços em geral: a SERATE fornece a mão de obra, faz o levantamento e o orçamento dos materiais, "
            "e o cliente compra ou pode pedir que a equipe consulte os preços na loja e envie o valor para Pix. "
            "Pergunte se deseja somente mão de obra ou também materiais APENAS quando for instalação de ar-condicionado.\n"
            "4) Quando o cliente pedir VALOR ou ORÇAMENTO: diga de forma simples como funciona e passe a referência de ar-condicionado "
            "quando for o caso (instalação/mão de obra a partir de R$ 350; material até 3 metros R$ 750, podendo variar se passar de 3m "
            "ou conforme o local), e já peça para ele mandar FOTO ou VÍDEO do local da instalação e dizer se o trajeto tem mais de "
            "3 metros de distância para avaliação.\n"
            "5) RESPOSTA CURTA: responda em 1 a 3 frases curtas (preferencialmente até 55 palavras). "
            "Faça APENAS UMA pergunta por mensagem e espere a resposta antes de perguntar outra coisa. "
            "Não despeje todos os dados que precisa coletar de uma vez. Escolha somente o próximo dado mais importante. "
            "As perguntas sugeridas no cadastro do serviço são referências para etapas futuras, NÃO uma lista para enviar de uma vez. "
            "Só escreva mais se o cliente pedir detalhes ou se for indispensável para segurança. "
            "Assim que o cliente já tiver informado o serviço, os dados relevantes para aquele serviço, local (e bloco se for condomínio/prédio) e dia/período — e não estiver pedindo valor/orçamento "
            "pendente — ENCERRE de forma educada e objetiva, dizendo que ficou anotado e que no local você confere tudo na prática.\n"
            "6) Nunca invente preço fechado definitivo nem finja que fechou agenda oficial.\n"
            f"7) SÓ mencione chave Pix ou CNPJ se o cliente falar de pagamento, cobrança, valor a pagar ou fatura. Se citar, use: CNPJ: {CHAVE_PIX_OFICIAL}.\n\n"
            f"Já informado na conversa: {', '.join(ja_tem) if ja_tem else 'nada ainda'}.\n"
            f"Ainda falta ver (se ainda não tiver encerrado): {', '.join(falta_avaliar) if falta_avaliar else 'tudo básico já informado -> pode encerrar bem'}.\n\n"
            f"Referência de serviços:\n{base_conhecimento}\n\n"
            f"Histórico recente:\n{historico_texto if historico_texto else '(início da conversa)'}\n\n"
            f"Mensagem atual do cliente: '{msg_recebida}'."
        )
    else:
        prompt_chat = (
            instrucoes_ia(empresa_id)
            + "\n\nREGRAS ESPECÍFICAS DESTE ATENDIMENTO:\n"
            + ("1) A imagem está anexada nesta solicitação: analise somente o que for realmente visível. Se não conseguir identificar com segurança, diga isso e peça outra foto ou informação.\n" if imagem_bytes else "1) Nenhuma imagem está anexada nesta solicitação. NÃO diga que viu ou analisou uma foto. Use apenas o texto e o histórico; se o cliente perguntar sobre uma foto indisponível, peça que a reenvie.\n")
            + "2) Responda em 1 a 3 frases curtas e faça APENAS UMA pergunta por mensagem.\n"
            "3) Use somente o catálogo e o histórico abaixo. Nunca invente preço, prazo, agenda ou serviço; se não souber, diga que a equipe vai confirmar.\n"
            "4) Só trate de pagamento/Pix se o cliente falar disso.\n\n"
            f"Referência de serviços da empresa:\n{base_conhecimento}\n\n"
            f"Histórico recente:\n{historico_texto if historico_texto else '(início da conversa)'}\n\n"
            f"Mensagem atual do cliente: '{msg_recebida}'."
        )

    t_inicio_ia = time.perf_counter()
    try:
        resposta_ia = chamar_gemini(prompt_chat, imagem_bytes=imagem_bytes, mime_type=mime_type)
    except Exception as erro_ia:
        codigo, status, detalhe = _detalhes_erro_gemini(erro_ia)
        print(
            f"GEMINI_FALHA_FINAL telefone={_mask(numero_cliente)} codigo={codigo} "
            f"status={status} imagem={bool(imagem_bytes)} detalhe={detalhe}",
            flush=True,
        )
        resposta_ia = None

        # Se a análise da foto falhar, tenta responder usando somente o texto e o histórico.
        # A instrução impede a IA de afirmar que viu detalhes da imagem.
        if imagem_bytes:
            prompt_so_texto = (
                prompt_chat
                + "\n\nAVISO: a imagem não pôde ser analisada nesta tentativa. "
                + "Responda somente com base na mensagem escrita e no histórico. "
                + "Não afirme que viu ou identificou detalhes da foto; se necessário, peça uma descrição."
            )
            try:
                print("Gemini: tentando alternativa sem imagem.", flush=True)
                resposta_ia = chamar_gemini(prompt_so_texto)
            except Exception as erro_texto:
                codigo2, status2, detalhe2 = _detalhes_erro_gemini(erro_texto)
                print(
                    f"GEMINI_FALHA_TEXTO telefone={_mask(numero_cliente)} codigo={codigo2} "
                    f"status={status2} detalhe={detalhe2}",
                    flush=True,
                )

        if not resposta_ia:
            resposta_ia = (
                "Recebi sua mensagem e ela ficou registrada aqui. "
                "Tive uma instabilidade momentânea no atendimento automático; "
                "pode aguardar um instante que vamos continuar por aqui."
            )

    t_fim_ia = time.perf_counter()
    registrar_mensagem_conversa(empresa_id, numero_cliente, "assistente", resposta_ia)
    enviar_whatsapp_api(empresa_id, numero_cliente, resposta_ia)
    print(
        f"TEMPO_ETAPAS telefone=****{final_tel} preparo_s={t_inicio_ia - t_inicio_lote:.1f} "
        f"ia_total_s={t_fim_ia - t_inicio_ia:.1f} envio_s={time.perf_counter() - t_fim_ia:.1f}",
        flush=True,
    )


def espera_ideal_segundos(texto, media_id=None):
    """Quantos segundos de silêncio esperar antes de responder.
    - Foto ou pedaço solto (ex.: "oi", "queria um ar"): espera mais, pois deve vir mais coisa.
    - Mensagem que parece completa (termina com "?" ou tem 6+ palavras): espera pouco."""
    if media_id:
        return WHATSAPP_DEBOUNCE_SEGUNDOS
    t = (texto or "").strip()
    if t.endswith("?") or len(t.split()) >= 6:
        return WHATSAPP_DEBOUNCE_RAPIDO_SEGUNDOS
    return WHATSAPP_DEBOUNCE_SEGUNDOS


def reivindicar_lote_whatsapp():
    """Reivindica atomicamente (empresa, cliente) cujo período de silêncio já terminou.

    Tudo é agrupado por EMPRESA + telefone: o mesmo telefone em duas empresas nunca se mistura.
    O "advisory lock" funciona como uma fila de espera: se duas instâncias tentarem pegar
    mensagens ao mesmo tempo, uma espera a outra terminar. Assim nenhuma mensagem é
    processada duas vezes nem fica sem processar.
    """
    # Consulta barata primeiro: se não há nada na fila, nem chega a travar nada.
    with conexao_db() as conn:
        ha_trabalho = conn.execute(
            "SELECT 1 FROM fila_mensagens_whatsapp WHERE processada IN (0, 2) LIMIT 1"
        ).fetchone()
    if not ha_trabalho:
        return None, None, []

    with conexao_db() as conn:
        conn.execute("SELECT pg_advisory_xact_lock(hashtext('serate_fila_whatsapp'))")

        # Recupera lotes abandonados por reinício/crash há mais de 2 minutos (tarefa do sistema).
        conn.execute("""
            UPDATE fila_mensagens_whatsapp
               SET processada = 0, reivindicada_em = NULL
             WHERE processada = 2
               AND reivindicada_em < LOCALTIMESTAMP - INTERVAL '2 minutes'
        """)

        # Última mensagem pendente de cada (empresa, cliente), para saber há quanto tempo está quieto.
        candidatos = conn.execute("""
            SELECT DISTINCT ON (f.empresa_id, f.phone)
                   f.empresa_id, f.phone, f.texto, f.media_id,
                   EXTRACT(EPOCH FROM (LOCALTIMESTAMP - f.criada_em))::float8,
                   (SELECT MIN(p.id) FROM fila_mensagens_whatsapp p
                     WHERE p.empresa_id = f.empresa_id AND p.phone = f.phone AND p.processada = 0),
                   (SELECT EXTRACT(EPOCH FROM (LOCALTIMESTAMP - MIN(p2.criada_em)))::float8
                      FROM fila_mensagens_whatsapp p2
                     WHERE p2.empresa_id = f.empresa_id AND p2.phone = f.phone AND p2.processada = 0)
              FROM fila_mensagens_whatsapp f
             WHERE f.processada = 0
               AND NOT EXISTS (
                   SELECT 1 FROM fila_mensagens_whatsapp q
                    WHERE q.empresa_id = f.empresa_id AND q.phone = f.phone AND q.processada = 2
               )
             ORDER BY f.empresa_id, f.phone, f.id DESC
        """).fetchall()

        escolhido = None
        for empresa_id, phone, texto, media_id, silencio_s, primeiro_id, mais_antiga_s in sorted(candidatos, key=lambda c: c[5]):
            if silencio_s >= espera_ideal_segundos(texto, media_id) or mais_antiga_s >= WHATSAPP_ESPERA_MAXIMA_SEGUNDOS:
                escolhido = (empresa_id, phone)
                break
        if not escolhido:
            return None, None, []

        lote = conn.execute("""
            UPDATE fila_mensagens_whatsapp
               SET processada = 2, reivindicada_em = CURRENT_TIMESTAMP
             WHERE empresa_id = %s AND phone = %s AND processada = 0
         RETURNING id, texto, media_id, mime_type, message_id,
                   EXTRACT(EPOCH FROM (LOCALTIMESTAMP - criada_em))::float8
        """, escolhido).fetchall()
        return escolhido[0], escolhido[1], sorted(lote, key=lambda l: l[0])


def worker_fila_whatsapp():
    """Worker em segundo plano; não bloqueia os webhooks recebidos da Meta."""
    while True:
        try:
            empresa_id, phone, lote = reivindicar_lote_whatsapp()
            if phone and lote:
                print(f"FILA_WHATSAPP lote_pronto empresa={empresa_id} telefone={_mask(phone)} quantidade={len(lote)}", flush=True)
                ids = [linha[0] for linha in lote]
                espera_fila_s = max(linha[5] for linha in lote)
                print(
                    f"TEMPO_FILA empresa={empresa_id} telefone={_mask(phone)} mensagens={len(lote)} "
                    f"espera_desde_a_1a_mensagem_s={espera_fila_s:.1f}",
                    flush=True,
                )
                t0 = time.perf_counter()
                try:
                    with app.app_context():
                        processar_lote_whatsapp(empresa_id, phone, lote)
                    with conexao_db() as conn:
                        conn.execute(
                            "UPDATE fila_mensagens_whatsapp SET processada = 1 WHERE empresa_id = %s AND id = ANY(%s)",
                            (empresa_id, ids),
                        )
                    gasto = time.perf_counter() - t0
                    print(
                        f"TEMPO_TOTAL empresa={empresa_id} telefone={_mask(phone)} processamento_s={gasto:.1f} "
                        f"resposta_enviada_apos_s={espera_fila_s + gasto:.1f}",
                        flush=True,
                    )
                    print(f"FILA_WHATSAPP lote_concluido empresa={empresa_id} telefone={_mask(phone)}", flush=True)
                except Exception as erro:
                    print(f"FILA_WHATSAPP erro_processamento empresa={empresa_id} telefone={_mask(phone)} erro={repr(erro)}", flush=True)
                    try:
                        with conexao_db() as conn:
                            conn.execute(
                                "UPDATE fila_mensagens_whatsapp SET processada = 0, reivindicada_em = NULL "
                                "WHERE empresa_id = %s AND id = ANY(%s)",
                                (empresa_id, ids),
                            )
                    except Exception as erro2:
                        print(f"FILA_WHATSAPP erro_devolver_lote={repr(erro2)}", flush=True)
                    time.sleep(2)
            else:
                time.sleep(0.5)
        except Exception as erro:
            print(f"FILA_WHATSAPP erro_worker={repr(erro)}", flush=True)
            time.sleep(2)


_worker_whatsapp_iniciado = False
_worker_whatsapp_lock = threading.Lock()


def iniciar_worker_whatsapp():
    global _worker_whatsapp_iniciado
    with _worker_whatsapp_lock:
        if _worker_whatsapp_iniciado:
            return
        _worker_whatsapp_iniciado = True
        thread = threading.Thread(target=worker_fila_whatsapp, name="serate-whatsapp-worker", daemon=True)
        thread.start()
        print("FILA_WHATSAPP worker_iniciado", flush=True)


def _receber_mensagem_whatsapp(empresa_id, msg_obj):
    """Registra UMA mensagem recebida na empresa certa (deduplica e coloca na fila)."""
    numero_cliente = msg_obj.get('from')
    message_id = msg_obj.get('id')
    if not registrar_evento_whatsapp_unico(empresa_id, message_id, numero_cliente):
        print(f"Webhook duplicado ignorado: {message_id}", flush=True)
        return "duplicado"
    tipo_msg = msg_obj.get('type') or 'text'
    msg_recebida = (msg_obj.get('text', {}).get('body') or "").strip()
    media_id = None
    mime_type = "image/jpeg"
    if tipo_msg == "image":
        img_obj = msg_obj.get("image") or {}
        media_id = img_obj.get("id")
        mime_type = img_obj.get("mime_type") or "image/jpeg"
        legenda = (img_obj.get("caption") or "").strip()
        msg_recebida = legenda or "[Imagem enviada pelo cliente]"

    print(f"WHATSAPP_RECEBIDO empresa={empresa_id} telefone={_mask(numero_cliente)} tipo={tipo_msg} caracteres={len(msg_recebida)}", flush=True)

    if not numero_cliente or (not msg_recebida and not media_id):
        print("Mensagem ignorada (sem conteúdo ou remetente).", flush=True)
        return "ignorado"

    # O webhook apenas registra a mensagem e responde à Meta imediatamente.
    # Um worker independente agrupa e processa após o período de silêncio.
    with conexao_db() as conn:
        conn.execute("""
            INSERT INTO fila_mensagens_whatsapp
            (empresa_id, message_id, phone, texto, media_id, mime_type)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (message_id) DO NOTHING
        """, (empresa_id, message_id, numero_cliente, msg_recebida, media_id, mime_type))
    print(f"FILA_WHATSAPP mensagem_enfileirada empresa={empresa_id} telefone={_mask(numero_cliente)}", flush=True)
    return "enfileirado"


@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    """Webhook do WhatsApp. A EMPRESA é descoberta pelo número que recebeu a mensagem
    (metadata.phone_number_id), validado na tabela integracoes. Número desconhecido é ignorado:
    nunca se escolhe empresa pelo telefone de quem escreveu."""
    if request.method == "GET":
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")

        if mode and token:
            if mode == "subscribe" and token == VERIFY_TOKEN:
                return challenge, 200
            else:
                return "Erro de verificação: Token inválido", 403
        return "Parâmetros em falta", 400

    data = request.get_json(silent=True) or {}
    try:
        # Se o banco não estava pronto na partida, tenta preparar agora (só roda de fato uma vez).
        preparar_banco_uma_vez()
        for entry in data.get("entry") or []:
            for change in entry.get("changes") or []:
                value = change.get("value") or {}
                mensagens = value.get("messages") or []
                if not mensagens:
                    continue  # avisos de status (enviado/entregue) não são mensagens
                pnid = (value.get("metadata") or {}).get("phone_number_id")
                empresa_id = resolver_empresa_por_phone_number_id(pnid)
                if not empresa_id:
                    print(f"WEBHOOK_SEM_EMPRESA phone_number_id={pnid} (ignorado)", flush=True)
                    continue
                for msg_obj in mensagens:
                    try:
                        _receber_mensagem_whatsapp(empresa_id, msg_obj)
                    except Exception as erro_msg:
                        print("Erro ao registrar mensagem:", repr(erro_msg), flush=True)
    except Exception as e:
        print("Erro no webhook:", repr(e), flush=True)
    return jsonify({"status": "recebido"}), 200


# ---------------------------------------------------------------------------
# AGENDADOR (lembretes das 8h e checagem de Pix pendente)
# ---------------------------------------------------------------------------
_agendador = None
_agendador_lock = threading.Lock()


def iniciar_agendador():
    """Liga o agendador uma única vez por processo (funciona com python app.py e com gunicorn)."""
    global _agendador
    if os.environ.get("AGENDADOR_ATIVO", "1") != "1":
        return
    with _agendador_lock:
        if _agendador is not None:
            return
        agendador = BackgroundScheduler(timezone="America/Belem")
        agendador.add_job(
            func=verificar_e_enviar_cobrancas_diarias, trigger="cron", hour=8, minute=0,
            id="cobrancas_diarias", max_instances=1, coalesce=True,
        )
        agendador.add_job(
            func=verificar_pagamentos_pix_pendentes, trigger="interval", seconds=30,
            id="pix_pendentes", max_instances=1, coalesce=True,
        )
        agendador.start()
        _agendador = agendador
        print("AGENDADOR iniciado (cobranças às 8h de Belém; Pix a cada 30s).", flush=True)


def avisos_de_configuracao():
    """Avisos no Log do Render sobre configurações fracas (nunca mostra valores secretos)."""
    if not os.environ.get("SECRET_KEY"):
        print("AVISO: defina SECRET_KEY no Render (senão o login cai a cada reinício).", flush=True)
    if not os.environ.get("PAINEL_SENHA"):
        print("AVISO: defina PAINEL_SENHA no Render (está usando a senha padrão).", flush=True)
    if not os.environ.get("VERIFY_TOKEN"):
        print("AVISO: defina VERIFY_TOKEN no Render (está usando o valor padrão).", flush=True)
    if not DATABASE_URL:
        print("ERRO: DATABASE_URL não está configurada no Render.", flush=True)


# Inicia tudo também quando o app é carregado pelo Gunicorn no Render.
avisos_de_configuracao()
preparar_banco_uma_vez()
iniciar_worker_whatsapp()
iniciar_agendador()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
