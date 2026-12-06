# -*- coding: utf-8 -*-
"""Rotas da plataforma SERATE e recursos PWA.

O templates_html.py registra este módulo ao criar o Flask. As rotas operacionais
validam a sessão, papel do usuário, CSRF e escopo da empresa antes de gravar dados."""
import base64
import json
import os
from decimal import Decimal, InvalidOperation
import sys
from functools import wraps

from flask import Flask, Response, redirect, render_template_string, request, url_for

import templates_app as T

APP_NOME = os.environ.get("APP_NOME", "Atendente IA")

ICONE_192 = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAMAAAADABAMAAACg8nE0AAAAElBMVEUObVX9/f0AAAAFamKHt6sOblZCmfI9AAAABnRSTlP+/wAN/59wFliAAAAEh0lEQVR42u2b3W8bRRTFz97NUgeEPUveYzuGJx7qWELwRnmuaCzyd1aKxD/Q9wKJkFArJOIPJIQQeMcGiqMkHh4cx07ij72zc0qJel8SR9H99dwzd+bONhvtYSFOWzb9/vERfCN5/HMW/XQjZbT4qTyK+ucoFu2+7VVXANKsXDtC0Ugm1TSbf9yaf9vDzvOTwvlxjv3j8uj6o1x/N6nuPEeQeLo/6t4FTPqh8gNP93e7dzwwgy7ChdTdLQWTYTNgfsSV7i0F5juEjYa7oSAdBM6PTroIiLJmaECcmQVAZ+coNOB8f1qUOAUw2fsGweNF46WZdXI8AiGqzs5KVPmYAfh6OPNg8ucRA3D+sHvVB8F7YLEXBMCQlB+VaYmiD1iAugHiFOZbFuDFu1MFoIUBBNGIB6gaxKlJfqUBftyGADWeAgFQa4AYLZGFY58QNUCaTEBcQwvUaAjazPwJ0OAqaDEXKQCIJFxAG00uIBa8jc0ugNwIb+Pex5qRYuv93FkyD4Ai/VrEyq1Clx+pFpBqa53qAB7TnlEBjMdyMQpAwHFVQglY9a+SgAJMbsCjDZmsVZyZy3644U7lxtheKnysabR1AjQ19AA4lQmi99gGWKaeXRsG4Io32qNNFYoUrSZkAXqAZQO0W5WQK6QGWO1eKGQBWoDNs9kWNvmEB9BXSAmw+vNOyAJ0AAu1xyqA8/AY9GusqCvEAzivoUkBaMLDYwXAPZt+faYr2Zb+TM5UE6YUsNgEBTjPEVmUFqsPTlFazD5w9JcI4VqcG+BrcW6At4CcAOftlLfJX4QFWP/JQrgW593sZk86nFWPv+LVU9Hr6OT/7yVQeSx7jI7cG456rngjTTY0QOwxeakAF3oBHiWKiB5YvYA3cBVFbIAhApyHALUCQwZEr2WrYF4C1RVa+mi5V1r+u2NEpfWrYFy0REY/okhIiy+KAWIvk7fyj7oXG/9rzRYs0WWwZbr8hm0NuQ82Tuwu/8JIvfzM8iuw/81W4XXPWrG4z0p6gNUoiAM5sBJwYcMUaN32oltJzqpNzhQi3EPrtUHe3Hwy8jJ17D6wZIBjd7IlA7yftwhZgP8Tr8AASwbQn3hZMqCAgHwASwYUEZALYMmAQgLyACwZUExADoAlAwoK2AywZEBRARsBlgwoLGATwJIBxQXch2hz09+HP4tuctPz/3pf/ubmP+C/ohGTLZYKtRGSIf1FH/qrSrJLXUYHfcGECehCqC4nw5oAXR5gAgiGRBMOKhC4Mg/QsxDqwWsBAYafsPIfVqZvWI8zEmB7qgAVloLh1Vw0+IiT/6sOpiWKKp++ZHTZ2Mwmu+EPDAFfVq5Hx0tKK/ROrgFyTFiph3/UcOUBkL76PLQLyat0PJ+uXXoSWsBlahfH9yz4i+j17Ob9YNAIeiwkrc7s0Lx6RB2Zjg26S5jbN5xBP+BKOtzt4JYCROXxh7+Eyn/cq90BIOq9E4hweFyev6czB8Ckg+pnxdshif5JF94UWgBgXB799lfRKaZdKvUeYDkAZ6f1B3u/P/FXkTx5r3d2Wl/80b/DRQLLEhIElAAAAABJRU5ErkJggg==")
ICONE_512 = base64.b64decode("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")

# Início do dia de hoje em Belém, convertido para UTC (as datas do banco ficam em UTC).
INICIO_DIA = "((date_trunc('day', now() AT TIME ZONE 'America/Belem')) AT TIME ZONE 'America/Belem') AT TIME ZONE 'UTC'"

ROTAS_MODULO = {"produtos": "produtos_app", "agenda": "agenda_app", "turmas": "turmas_app", "ingressos": "ingressos_app", "oportunidades": "oportunidades_app", "projetos": "projetos_app", "chamados": "chamados_app", "conhecimento": "conhecimento_app", "automacoes": "automacoes_app", "respostas": "respostas_rapidas_app", "equipe": "caixa_equipe_app", "campanhas": "campanhas_app", "agentes": "agentes_ia_app", "aprovacoes": "aprovacoes_ia_app", "pedidos": "pedidos_app", "consentimentos": "consentimentos_app"}
RAMOS_VALIDOS = {r[0] for r in T.RAMOS}


def _brl(valor):
    """1234.5 -> '1.234,50'"""
    texto = f"{float(valor or 0):,.2f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def _decimal_formulario(valor, padrao="0"):
    """Converte valores BRL ou decimais sem confundir ponto decimal com milhar."""
    texto = str(valor if valor is not None else padrao).strip()
    texto = texto.replace("R$", "").replace(" ", "")
    if not texto:
        texto = padrao
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    elif texto.count(".") > 1:
        partes = texto.split(".")
        if not all(p.isdigit() for p in partes) or not 1 <= len(partes[-1]) <= 2:
            texto = "".join(partes)
    elif "." in texto:
        esquerda, direita = texto.split(".", 1)
        if len(direita) == 3 and esquerda.isdigit() and direita.isdigit():
            texto = esquerda + direita
    try:
        numero = Decimal(texto)
    except (InvalidOperation, ValueError):
        raise ValueError("Valor numérico inválido.")
    if not numero.is_finite():
        raise ValueError("Valor numérico inválido.")
    return numero.quantize(Decimal("0.01"))


def _modulos_do_ramo(ramo):
    for chave, nome, desc, modulo in T.RAMOS:
        if chave == ramo:
            return nome, desc, modulo
    return "Atendimento geral", "Qualquer outro negócio", ""


def _dados_home(ns, ctx):
    eid = ctx["empresa_id"]
    with ns["conexao_db"]() as conn:
        conversas = conn.execute(
            f"SELECT COUNT(DISTINCT phone) FROM conversas_whatsapp WHERE empresa_id = %s AND created_at >= {INICIO_DIA}",
            (eid,),
        ).fetchone()[0]
        vendas = conn.execute(
            f"SELECT COALESCE(SUM(amount), 0) FROM pagamentos_pix "
            f"WHERE empresa_id = %s AND status = 'approved' AND updated_at >= {INICIO_DIA}",
            (eid,),
        ).fetchone()[0]
        tipos = {r[0] for r in conn.execute(
            "SELECT tipo FROM integracoes WHERE empresa_id = %s AND ativa", (eid,)
        ).fetchall()}
        tem_conversas = conn.execute(
            "SELECT EXISTS (SELECT 1 FROM conversas_whatsapp WHERE empresa_id = %s)", (eid,)
        ).fetchone()[0]
    cfg = ns["config_empresa"](eid)
    ramo = cfg.get("ramo") if cfg.get("ramo") in RAMOS_VALIDOS else "geral"
    _, _, modulo = _modulos_do_ramo(ramo)

    passos = [
        {"titulo": "Conectar o WhatsApp", "feito": "whatsapp" in tipos, "href": url_for("ajustes_app"), "breve": False},
        {"titulo": "Conectar o Mercado Pago", "feito": "mercadopago" in tipos, "href": url_for("ajustes_app"), "breve": False},
        {"titulo": "Escolher o ramo e a personalidade", "feito": bool(cfg.get("ramo")), "href": url_for("personalidade_app"), "breve": False},
    ]
    textos = {"produtos": "Adicionar produtos e valores", "agenda": "Cadastrar serviços e horários",
              "turmas": "Cadastrar turmas e mensalidades", "ingressos": "Criar o primeiro evento"}
    if modulo:
        passos.append({"titulo": textos[modulo], "feito": False, "href": url_for(ROTAS_MODULO[modulo]), "breve": True})
    passos.append({"titulo": "Testar uma conversa", "feito": bool(tem_conversas), "href": url_for("chat_painel"), "breve": False})
    achou = False
    for p in passos:
        p["proximo"] = (not p["feito"]) and not achou
        achou = achou or p["proximo"]

    return {
        "conversas_hoje": conversas,
        "vendas_hoje_txt": _brl(vendas),
        "passos": passos,
        "passos_feitos": sum(1 for p in passos if p["feito"]),
        "ultimas": ns["listar_contatos_conversa"](eid)[:3],
    }


def _exigir_login(funcao):
    """Mesma regra do painel: precisa estar logado numa empresa válida (revalidado no banco)."""
    @wraps(funcao)
    def wrapper(*args, **kwargs):
        ns = _ns_atual()
        ctx = ns["contexto_atual"]()
        if not ctx:
            return redirect(url_for("login", next=request.full_path))
        return funcao(ctx, ns, *args, **kwargs)
    return wrapper


_APP = {}


def _ns_atual():
    return sys.modules[_APP["import_name"]].__dict__


def registrar(app):
    _APP["import_name"] = app.import_name

    @app.context_processor
    def _extra():
        p = request.path
        if p == "/":
            aba = "inicio"
        elif p.startswith("/chat"):
            aba = "conversas"
        elif p.startswith(("/vendas", "/cobrancas")):
            aba = "vendas"
        elif p.startswith(("/clientes", "/servicos", "/orcamentos", "/ordens-servico", "/tarefas", "/agenda", "/negocio", "/oportunidades", "/projetos", "/chamados", "/conhecimento", "/automacoes", "/respostas-rapidas", "/caixa-equipe", "/campanhas", "/agentes-ia", "/aprovacoes-ia", "/pedidos", "/consentimentos")):
            aba = "negocio"
        elif p.startswith(("/ajustes", "/admin")):
            aba = "ajustes"
        else:
            aba = ""
        dados = {"aba_ativa": aba, "app_nome": APP_NOME}
        if request.endpoint == "index":
            ns = _ns_atual()
            ctx = ns["contexto_atual"]()
            if ctx:
                dados["home"] = _dados_home(ns, ctx)
        return dados

    # ----------------------------- aplicativo instalável -----------------------------
    @app.route("/manifest.webmanifest")
    def manifest_app():
        corpo = {
            "name": APP_NOME, "short_name": APP_NOME[:12], "start_url": "/", "scope": "/",
            "display": "standalone", "background_color": "#f0f2f5", "theme_color": "#0F6E56",
            "lang": "pt-BR",
            "icons": [
                {"src": "/icone-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                {"src": "/icone-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            ],
        }
        return Response(json.dumps(corpo), mimetype="application/manifest+json")

    @app.route("/sw.js")
    def service_worker_app():
        # Sem cache de propósito: o app sempre busca a versão mais nova na rede.
        js = (
            "self.addEventListener('install', function () { self.skipWaiting(); });\n"
            "self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });\n"
            "self.addEventListener('fetch', function () {});\n"
        )
        resp = Response(js, mimetype="application/javascript")
        resp.headers["Cache-Control"] = "no-cache"
        resp.headers["Service-Worker-Allowed"] = "/"
        return resp

    @app.route("/icone-192.png")
    def icone_192_app():
        return Response(ICONE_192, mimetype="image/png", headers={"Cache-Control": "public, max-age=86400"})

    @app.route("/icone-512.png")
    def icone_512_app():
        return Response(ICONE_512, mimetype="image/png", headers={"Cache-Control": "public, max-age=86400"})

    # ----------------------------------- telas -----------------------------------
    @app.route("/negocio")
    @_exigir_login
    def negocio_app(ctx, ns):
        cfg = ns["config_empresa"](ctx["empresa_id"])
        ramo = cfg.get("ramo") if cfg.get("ramo") in RAMOS_VALIDOS else "geral"
        nome, desc, modulo = _modulos_do_ramo(ramo)
        principal = None
        outros = []
        for chave, (mnome, mdesc) in T.MODULOS.items():
            item = {"rota": ROTAS_MODULO[chave], "nome": mnome, "desc": mdesc}
            if chave == modulo:
                principal = item
            else:
                outros.append(item)
        return render_template_string(
            T.NEGOCIO_TEMPLATE,
            negocio={"ramo_nome": nome, "ramo_desc": desc, "modulo_principal": principal, "outros": outros},
        )

    @app.route("/negocio/personalidade")
    @_exigir_login
    def personalidade_app(ctx, ns):
        cfg = ns["config_empresa"](ctx["empresa_id"])
        ramo = cfg.get("ramo") if cfg.get("ramo") in RAMOS_VALIDOS else "geral"
        return render_template_string(T.PERSONALIDADE_TEMPLATE, ramos=T.RAMOS, ramo_atual=ramo)

    @app.route("/negocio/produtos")
    @_exigir_login
    def produtos_app(ctx, ns):
        # O catálogo legado de demonstração foi substituído pelo módulo ligado ao banco.
        return redirect(url_for("produtos_catalogo_app"))

    @app.route("/negocio/agenda")
    @_exigir_login
    def agenda_app(ctx, ns):
        return render_template_string(T.AGENDA_TEMPLATE)

    @app.route("/negocio/turmas")
    @_exigir_login
    def turmas_app(ctx, ns):
        return render_template_string(T.TURMAS_TEMPLATE)

    @app.route("/negocio/ingressos")
    @_exigir_login
    def ingressos_app(ctx, ns):
        return render_template_string(T.INGRESSOS_TEMPLATE)

    @app.route("/vendas")
    @_exigir_login
    def vendas_app(ctx, ns):
        eid = ctx["empresa_id"]
        with ns["conexao_db"]() as conn:
            hoje = conn.execute(
                f"SELECT COALESCE(SUM(amount), 0) FROM pagamentos_pix "
                f"WHERE empresa_id = %s AND status = 'approved' AND updated_at >= {INICIO_DIA}",
                (eid,),
            ).fetchone()[0]
            gerados = conn.execute(
                f"SELECT COUNT(*) FROM pagamentos_pix WHERE empresa_id = %s AND created_at >= {INICIO_DIA}",
                (eid,),
            ).fetchone()[0]
            linhas = conn.execute(
                "SELECT payer_name, amount, status, description FROM pagamentos_pix "
                "WHERE empresa_id = %s ORDER BY id DESC LIMIT 8",
                (eid,),
            ).fetchall()
        ultimos = [{"pagador": r[0], "valor_txt": _brl(r[1]), "status": r[2], "descricao": r[3]} for r in linhas]
        return render_template_string(
            T.VENDAS_TEMPLATE,
            vendas={"hoje_txt": _brl(hoje), "gerados_hoje": gerados, "ultimos": ultimos},
        )

    @app.route("/ajustes")
    @_exigir_login
    def ajustes_app(ctx, ns):
        eid = ctx["empresa_id"]
        with ns["conexao_db"]() as conn:
            tipos = {r[0] for r in conn.execute(
                "SELECT tipo FROM integracoes WHERE empresa_id = %s AND ativa", (eid,)
            ).fetchall()}
            emp = conn.execute(
                "SELECT plano, status_assinatura, teste_ate FROM empresas WHERE id = %s", (eid,)
            ).fetchone()
        plano_txt = "—"
        if emp:
            plano_txt = f"{emp[0]} · {emp[1]}" + (f" · teste até {emp[2].strftime('%d/%m/%Y')}" if emp[2] else "")
        contas = [
            {"nome": "WhatsApp", "desc": "Número que recebe e responde as mensagens", "conectado": "whatsapp" in tipos},
            {"nome": "Mercado Pago", "desc": "Pix e cartão", "conectado": "mercadopago" in tipos},
            {"nome": "Inteligência artificial", "desc": "Respostas automáticas", "conectado": "gemini" in tipos},
        ]
        return render_template_string(T.AJUSTES_TEMPLATE, ajustes={"contas": contas, "plano_txt": plano_txt})

 
    # ----------------------------------- CRM: clientes -----------------------------------
    @app.route("/clientes", methods=["GET", "POST"])
    @_exigir_login
    def clientes_app(ctx, ns):
        eid = ctx["empresa_id"]
        aviso = None
        if request.method == "POST":
            if ctx.get("papel") not in ("dono", "admin", "atendente") and not ctx.get("superadmin"):
                return "Sem permissão para cadastrar clientes.", 403
            nome = (request.form.get("nome") or "").strip()
            telefone = (request.form.get("telefone") or "").strip() or None
            email = (request.form.get("email") or "").strip() or None
            endereco = (request.form.get("endereco") or "").strip() or None
            observacoes = (request.form.get("observacoes") or "").strip() or None
            if len(nome) < 2 or len(nome) > 160:
                aviso = "Informe um nome com pelo menos 2 caracteres."
            elif email and ("@" not in email or len(email) > 254):
                aviso = "Confira o endereço de e-mail."
            else:
                try:
                    with ns["conexao_db"]() as conn:
                        conn.execute("""
                            INSERT INTO clientes (empresa_id, nome, telefone, email, endereco, observacoes)
                            VALUES (%s, %s, %s, %s, %s, %s)
                            ON CONFLICT (empresa_id, telefone) DO UPDATE SET
                                nome = EXCLUDED.nome,
                                email = COALESCE(EXCLUDED.email, clientes.email),
                                endereco = COALESCE(EXCLUDED.endereco, clientes.endereco),
                                observacoes = COALESCE(EXCLUDED.observacoes, clientes.observacoes),
                                atualizado_em = CURRENT_TIMESTAMP
                            WHERE EXCLUDED.telefone IS NOT NULL
                        """, (eid, nome, telefone, email, endereco, observacoes))
                    return redirect(url_for("clientes_app", salvo=1))
                except Exception as erro:
                    print("CRM_CLIENTE_ERRO", repr(erro), flush=True)
                    aviso = "Não foi possível salvar. Verifique se a migração do CRM foi aplicada."
        termo = (request.args.get("q") or "").strip()[:100]
        with ns["conexao_db"]() as conn:
            if termo:
                busca = "%" + termo.replace("%", "\\%").replace("_", "\\_") + "%"
                linhas = conn.execute("""
                    SELECT id, nome, telefone, email, endereco, criado_em
                      FROM clientes
                     WHERE empresa_id = %s AND (nome ILIKE %s OR telefone ILIKE %s OR email ILIKE %s)
                     ORDER BY nome LIMIT 100
                """, (eid, busca, busca, busca)).fetchall()
            else:
                linhas = conn.execute("""
                    SELECT id, nome, telefone, email, endereco, criado_em
                      FROM clientes WHERE empresa_id = %s
                     ORDER BY criado_em DESC LIMIT 100
                """, (eid,)).fetchall()
            total = conn.execute("SELECT COUNT(*) FROM clientes WHERE empresa_id = %s", (eid,)).fetchone()[0]
        csrf = ns["csrf_token"]()
        return render_template_string("""
        <!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
        <meta name="viewport" content="width=device-width,initial-scale=1">
        <title>Clientes · SERATE</title>
        <style>
        :root{color-scheme:light dark;--brand:#0f6e56}
        *{box-sizing:border-box}body{margin:0;background:Canvas;color:CanvasText;font:15px system-ui,sans-serif}
        main{max-width:1000px;margin:auto;padding:20px}.top{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
        a{color:inherit}.muted{opacity:.7}.card{background:color-mix(in srgb,Canvas 94%,gray);border:1px solid color-mix(in srgb,CanvasText 15%,transparent);border-radius:14px;padding:16px;margin:14px 0}
        .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px}
        input,textarea,button{font:inherit;width:100%;padding:11px;border:1px solid #8888;border-radius:9px;background:Canvas;color:CanvasText}
        textarea{min-height:76px}button{background:var(--brand);color:white;border:0;font-weight:650;cursor:pointer}
        .row{padding:12px 0;border-top:1px solid #8884;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
        .notice{padding:10px;background:#b4530922;border-radius:9px}.search{display:flex;gap:8px}.search input{flex:1}
        </style></head><body><main>
        <div class="top"><a href="/">← Início</a><h1 style="margin:0">Clientes</h1><span class="muted">{{total}} cadastrados</span></div>
        {% if request.args.get('salvo') %}<p class="notice">Cliente salvo com sucesso.</p>{% endif %}
        {% if aviso %}<p class="notice">{{aviso}}</p>{% endif %}
        <section class="card"><h2>Novo cliente</h2><form method="post">
        <input type="hidden" name="csrf_token" value="{{csrf}}">
        <div class="grid"><label>Nome *<input name="nome" required maxlength="160"></label>
        <label>Telefone / WhatsApp<input name="telefone" maxlength="40"></label>
        <label>E-mail<input name="email" type="email" maxlength="254"></label>
        <label>Endereço<input name="endereco" maxlength="300"></label></div>
        <p><label>Observações<textarea name="observacoes" maxlength="2000"></textarea></label></p>
        <button type="submit">Salvar cliente</button></form></section>
        <section class="card"><h2>Base de clientes</h2><form class="search" method="get">
        <input name="q" value="{{termo}}" placeholder="Buscar por nome, telefone ou e-mail"><button style="width:auto">Buscar</button></form>
        {% for c in clientes %}<div class="row"><div><strong><a href="{{url_for('cliente_historico_app',cliente_id=c[0])}}">{{c[1]}}</a></strong><div class="muted">{{c[2] or 'Sem telefone'}} · {{c[3] or 'Sem e-mail'}}</div>
        {% if c[4] %}<div class="muted">{{c[4]}}</div>{% endif %}</div><small class="muted">{{c[5].strftime('%d/%m/%Y') if c[5] else ''}}</small></div>
        {% else %}<p class="muted">Nenhum cliente encontrado. Cadastre o primeiro acima.</p>{% endfor %}
        </section></main></body></html>
        """, clientes=linhas, total=total, termo=termo, aviso=aviso, csrf=csrf)


    # ----------------------------------- Catálogo de serviços -----------------------------------
    @app.route("/servicos", methods=["GET", "POST"])
    @_exigir_login
    def servicos_empresa_app(ctx, ns):
        eid = ctx["empresa_id"]
        aviso = None
        if request.method == "POST":
            if ctx.get("papel") not in ("dono", "admin") and not ctx.get("superadmin"):
                return "Somente dono ou administrador pode alterar o catálogo.", 403
            nome = (request.form.get("nome") or "").strip()
            categoria = (request.form.get("categoria") or "Geral").strip()[:80] or "Geral"
            descricao = (request.form.get("descricao") or "").strip() or None
            preco_txt = (request.form.get("preco_base") or "").strip(); preco_txt = preco_txt.replace(".", "").replace(",", ".") if "," in preco_txt else preco_txt
            duracao_txt = (request.form.get("duracao_minutos") or "").strip()
            try:
                preco = float(preco_txt) if preco_txt else None
                duracao = int(duracao_txt) if duracao_txt else None
                if len(nome) < 2 or len(nome) > 160 or (preco is not None and preco < 0) or (duracao is not None and duracao <= 0):
                    raise ValueError()
                with ns["conexao_db"]() as conn:
                    conn.execute("""
                        INSERT INTO servicos_empresa (empresa_id,nome,categoria,descricao,preco_base,duracao_minutos)
                        VALUES (%s,%s,%s,%s,%s,%s)
                        ON CONFLICT (empresa_id, (lower(nome))) DO UPDATE SET
                            categoria=EXCLUDED.categoria, descricao=EXCLUDED.descricao,
                            preco_base=EXCLUDED.preco_base, duracao_minutos=EXCLUDED.duracao_minutos,
                            ativo=TRUE, atualizado_em=CURRENT_TIMESTAMP
                    """, (eid,nome,categoria,descricao,preco,duracao))
                return redirect(url_for("servicos_empresa_app", salvo=1))
            except ValueError:
                aviso = "Confira o nome, o preço e a duração informados."
            except Exception as erro:
                print("CRM_SERVICO_ERRO", repr(erro), flush=True)
                aviso = "Não foi possível salvar. Verifique se a migração de serviços foi aplicada."
        termo = (request.args.get("q") or "").strip()[:100]
        with ns["conexao_db"]() as conn:
            if termo:
                busca = "%" + termo.replace("%", "\\%").replace("_", "\\_") + "%"
                itens = conn.execute("""
                    SELECT id,nome,categoria,descricao,preco_base,duracao_minutos,ativo
                    FROM servicos_empresa WHERE empresa_id=%s AND (nome ILIKE %s OR categoria ILIKE %s)
                    ORDER BY ativo DESC,nome LIMIT 150
                """,(eid,busca,busca)).fetchall()
            else:
                itens = conn.execute("""
                    SELECT id,nome,categoria,descricao,preco_base,duracao_minutos,ativo
                    FROM servicos_empresa WHERE empresa_id=%s
                    ORDER BY ativo DESC,nome LIMIT 150
                """,(eid,)).fetchall()
        csrf = ns["csrf_token"]()
        return render_template_string("""
        <!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
        <title>Serviços · SERATE</title><style>
        *{box-sizing:border-box}body{margin:0;background:Canvas;color:CanvasText;font:15px system-ui,sans-serif}
        main{max-width:1050px;margin:auto;padding:20px}a{color:inherit}.muted{opacity:.7}
        .card{border:1px solid #8885;border-radius:14px;padding:16px;margin:14px 0}
        .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px}
        input,textarea,button{width:100%;padding:11px;border:1px solid #8888;border-radius:9px;background:Canvas;color:CanvasText;font:inherit}
        textarea{min-height:75px}button{background:#0f6e56;color:white;border:0;font-weight:650;cursor:pointer}
        .search{display:flex;gap:8px}.search input{flex:1}.item{padding:13px 0;border-top:1px solid #8884;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
        .notice{background:#0f6e5620;padding:10px;border-radius:9px}
        </style></head><body><main><a href="/">← Início</a><h1>Serviços e catálogo</h1>
        {% if request.args.get('salvo') %}<p class="notice">Serviço salvo.</p>{% endif %}{% if aviso %}<p class="notice">{{aviso}}</p>{% endif %}
        <section class="card"><h2>Novo serviço</h2><form method="post"><input type="hidden" name="csrf_token" value="{{csrf}}">
        <div class="grid"><label>Nome *<input name="nome" required maxlength="160"></label>
        <label>Categoria<input name="categoria" maxlength="80" placeholder="Elétrica, climatização..."></label>
        <label>Preço base (R$)<input name="preco_base" inputmode="decimal" placeholder="Ex.: 250,00"></label>
        <label>Duração (minutos)<input name="duracao_minutos" type="number" min="1"></label></div>
        <p><label>Descrição<textarea name="descricao" maxlength="2000"></textarea></label></p><button>Salvar serviço</button></form></section>
        <section class="card"><h2>Catálogo</h2><form class="search"><input name="q" value="{{termo}}" placeholder="Buscar serviço ou categoria"><button style="width:auto">Buscar</button></form>
        {% for s in servicos %}<div class="item"><div><strong>{{s[1]}}</strong><div class="muted">{{s[2]}}{% if s[3] %} · {{s[3]}}{% endif %}</div></div>
        <div><strong>{{('R$ %.2f'|format(s[4])).replace('.',',') if s[4] is not none else 'Preço sob consulta'}}</strong><div class="muted">{{s[5] ~ ' min' if s[5] else 'Duração variável'}} · {{'Ativo' if s[6] else 'Inativo'}}</div></div></div>
        {% else %}<p class="muted">Nenhum serviço cadastrado.</p>{% endfor %}</section></main></body></html>
        """,servicos=itens,termo=termo,aviso=aviso,csrf=csrf)


    # -------------------------------- Operação comercial e campo --------------------------------
    _BASE_OPERACAO = """
    <!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{{titulo}} · SERATE</title><style>
    *{box-sizing:border-box}body{margin:0;background:Canvas;color:CanvasText;font:15px system-ui,sans-serif}
    main{max-width:1050px;margin:auto;padding:20px}a{color:inherit}.muted{opacity:.7}
    .card{border:1px solid #8885;border-radius:14px;padding:16px;margin:14px 0}
    .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px}
    input,textarea,select,button{width:100%;padding:11px;border:1px solid #8888;border-radius:9px;background:Canvas;color:CanvasText;font:inherit}
    textarea{min-height:75px}button{background:#0f6e56;color:white;border:0;font-weight:650;cursor:pointer}
    .item{padding:13px 0;border-top:1px solid #8884;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
    .notice{background:#0f6e5620;padding:10px;border-radius:9px}.search{display:flex;gap:8px}
    </style></head><body><main><a href="/">← Início</a><h1>{{titulo}}</h1>
    {% if salvo %}<p class="notice">Registro salvo.</p>{% endif %}{% if aviso %}<p class="notice">{{aviso}}</p>{% endif %}
    {{conteudo|safe}}</main></body></html>
    """
    def _pagina_operacao(titulo, conteudo, **dados):
        # Todas as ações POST desta área usam o mesmo token de sessão validado
        # pelo before_request verificar_csrf() do app principal.
        csrf = _ns_atual()["csrf_token"]()
        conteudo = re.sub(
            r'(<form\b[^>]*\bmethod="post"[^>]*>)',
            lambda m: m.group(1) + '<input type="hidden" name="csrf_token" value="' + csrf + '">',
            conteudo,
            flags=re.IGNORECASE,
        )
        conteudo_renderizado = render_template_string(conteudo, **dados)
        return render_template_string(_BASE_OPERACAO,titulo=titulo,conteudo=conteudo_renderizado,**dados)

    def _pode_escrever(ctx):
        return ctx.get("papel") in ("dono","admin","atendente") or ctx.get("superadmin")

    @app.route("/orcamentos", methods=["GET","POST"])
    @_exigir_login
    def orcamentos_app(ctx, ns):
        eid=ctx["empresa_id"]; aviso=None
        if request.method=="POST":
            if not _pode_escrever(ctx): return "Sem permissão.",403
            titulo=(request.form.get("titulo") or "").strip()[:180]
            descricao=(request.form.get("descricao") or "").strip() or None
            try:
                valor=float(_decimal_formulario(request.form.get("total"), "0"))
                cliente_id=int(request.form.get("cliente_id") or 0) or None
                if len(titulo)<2 or valor<0: raise ValueError()
                with ns["conexao_db"]() as conn:
                    if cliente_id and not conn.execute("SELECT 1 FROM clientes WHERE id=%s AND empresa_id=%s",(cliente_id,eid)).fetchone():
                        raise ValueError()
                    conn.execute("SELECT pg_advisory_xact_lock(%s)",(int(eid),))
                    prox=conn.execute("SELECT COALESCE(MAX(id),0)+1 FROM orcamentos WHERE empresa_id=%s",(eid,)).fetchone()[0]
                    numero=f"ORC-{prox:06d}"
                    conn.execute("""INSERT INTO orcamentos(empresa_id,cliente_id,numero,titulo,descricao,subtotal,total)
                                    VALUES(%s,%s,%s,%s,%s,%s,%s)""",(eid,cliente_id,numero,titulo,descricao,valor,valor))
                return redirect(url_for("orcamentos_app",salvo=1))
            except ValueError: aviso="Confira título, cliente e valor."
            except Exception as erro:
                print("ORCAMENTO_ERRO",repr(erro),flush=True); aviso="Falha ao salvar. Confira a migração operacional."
        with ns["conexao_db"]() as conn:
            clientes=conn.execute("SELECT id,nome FROM clientes WHERE empresa_id=%s ORDER BY nome LIMIT 300",(eid,)).fetchall()
            linhas=conn.execute("""SELECT o.numero,o.titulo,o.total,o.status,o.criado_em,c.nome
                FROM orcamentos o LEFT JOIN clientes c ON c.id=o.cliente_id AND c.empresa_id=o.empresa_id
                WHERE o.empresa_id=%s ORDER BY o.criado_em DESC LIMIT 100""",(eid,)).fetchall()
        conteudo="""<section class="card"><h2>Novo orçamento</h2><form method="post"><div class="grid">
        <label>Título *<input name="titulo" required maxlength="180"></label><label>Cliente<select name="cliente_id"><option value="">Sem cliente vinculado</option>{% for c in clientes %}<option value="{{c[0]}}">{{c[1]}}</option>{% endfor %}</select></label>
        <label>Valor total (R$)<input name="total" inputmode="decimal" placeholder="0,00" required></label></div>
        <p><label>Descrição<textarea name="descricao" maxlength="3000"></textarea></label></p><button>Salvar orçamento</button></form></section>
        <section class="card"><h2>Orçamentos recentes</h2>{% for o in linhas %}<div class="item"><div><b><a href="{{url_for('orcamento_detalhe_app',numero=o[0])}}">{{o[0]}} · {{o[1]}}</a></b><div class="muted">{{o[5] or 'Sem cliente'}} · {{o[4].strftime('%d/%m/%Y') if o[4] else ''}}</div></div><div><b>R$ {{'%.2f'|format(o[2])|replace('.',',')}}</b><form method="post" action="{{url_for('orcamento_status_app',numero=o[0])}}"><select name="status" onchange="this.form.submit()"><option value="rascunho" {{'selected' if o[3]=='rascunho'}}>Rascunho</option><option value="enviado" {{'selected' if o[3]=='enviado'}}>Enviado</option><option value="aprovado" {{'selected' if o[3]=='aprovado'}}>Aprovado</option><option value="recusado" {{'selected' if o[3]=='recusado'}}>Recusado</option><option value="cancelado" {{'selected' if o[3]=='cancelado'}}>Cancelado</option></select></form></div></div>{% else %}<p class="muted">Nenhum orçamento cadastrado.</p>{% endfor %}</section>"""
        return _pagina_operacao("Orçamentos",conteudo,clientes=clientes,linhas=linhas,salvo=bool(request.args.get("salvo")),aviso=aviso)

    @app.route("/orcamentos/<string:numero>/status",methods=["POST"])
    @_exigir_login
    def orcamento_status_app(ctx,ns,numero):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        status=request.form.get("status")
        if status not in ("rascunho","enviado","aprovado","recusado","cancelado"): return "Status inválido.",400
        with ns["conexao_db"]() as conn:
            conn.execute("UPDATE orcamentos SET status=%s,atualizado_em=CURRENT_TIMESTAMP WHERE numero=%s AND empresa_id=%s",(status,numero,ctx["empresa_id"]))
        return redirect(url_for("orcamentos_app"))

    @app.route("/ordens-servico", methods=["GET","POST"])
    @_exigir_login
    def ordens_servico_app(ctx, ns):
        eid=ctx["empresa_id"]; aviso=None
        if request.method=="POST":
            if not _pode_escrever(ctx): return "Sem permissão.",403
            titulo=(request.form.get("titulo") or "").strip()[:180]; descricao=(request.form.get("descricao") or "").strip() or None
            try:
                cliente_id=int(request.form.get("cliente_id") or 0) or None
                prioridade=request.form.get("prioridade") or "normal"
                if len(titulo)<2 or prioridade not in ("baixa","normal","alta","urgente"): raise ValueError()
                with ns["conexao_db"]() as conn:
                    if cliente_id and not conn.execute("SELECT 1 FROM clientes WHERE id=%s AND empresa_id=%s",(cliente_id,eid)).fetchone(): raise ValueError()
                    conn.execute("SELECT pg_advisory_xact_lock(%s)",(int(eid),))
                    prox=conn.execute("SELECT COALESCE(MAX(id),0)+1 FROM ordens_servico WHERE empresa_id=%s",(eid,)).fetchone()[0]
                    conn.execute("""INSERT INTO ordens_servico(empresa_id,cliente_id,numero,titulo,descricao,prioridade)
                                    VALUES(%s,%s,%s,%s,%s,%s)""",(eid,cliente_id,f"OS-{prox:06d}",titulo,descricao,prioridade))
                return redirect(url_for("ordens_servico_app",salvo=1))
            except ValueError: aviso="Confira os dados e a prioridade."
            except Exception as erro: print("OS_ERRO",repr(erro),flush=True); aviso="Falha ao salvar. Confira a migração operacional."
        with ns["conexao_db"]() as conn:
            clientes=conn.execute("SELECT id,nome FROM clientes WHERE empresa_id=%s ORDER BY nome LIMIT 300",(eid,)).fetchall()
            linhas=conn.execute("""SELECT o.numero,o.titulo,o.status,o.prioridade,o.criado_em,c.nome FROM ordens_servico o
                LEFT JOIN clientes c ON c.id=o.cliente_id AND c.empresa_id=o.empresa_id
                WHERE o.empresa_id=%s ORDER BY o.criado_em DESC LIMIT 100""",(eid,)).fetchall()
        conteudo="""<section class="card"><h2>Abrir ordem de serviço</h2><form method="post"><div class="grid">
        <label>Serviço / título *<input name="titulo" required maxlength="180"></label><label>Cliente<select name="cliente_id"><option value="">Selecionar depois</option>{% for c in clientes %}<option value="{{c[0]}}">{{c[1]}}</option>{% endfor %}</select></label>
        <label>Prioridade<select name="prioridade"><option>normal</option><option>baixa</option><option>alta</option><option>urgente</option></select></label></div>
        <p><label>Descrição<textarea name="descricao" maxlength="3000"></textarea></label></p><button>Abrir OS</button></form></section>
        <section class="card"><h2>Ordens de serviço</h2>{% for o in linhas %}<div class="item"><div><b>{{o[0]}} · {{o[1]}}</b><div class="muted">{{o[5] or 'Sem cliente'}} · {{o[4].strftime('%d/%m/%Y') if o[4] else ''}} · {{o[3]}}</div></div><form method="post" action="{{url_for('ordem_status_app',numero=o[0])}}"><select name="status" onchange="this.form.submit()"><option value="aberta" {{'selected' if o[2]=='aberta'}}>Aberta</option><option value="agendada" {{'selected' if o[2]=='agendada'}}>Agendada</option><option value="em_execucao" {{'selected' if o[2]=='em_execucao'}}>Em execução</option><option value="aguardando" {{'selected' if o[2]=='aguardando'}}>Aguardando</option><option value="concluida" {{'selected' if o[2]=='concluida'}}>Concluída</option><option value="cancelada" {{'selected' if o[2]=='cancelada'}}>Cancelada</option></select></form></div>{% else %}<p class="muted">Nenhuma OS cadastrada.</p>{% endfor %}</section>"""
        return _pagina_operacao("Ordens de serviço",conteudo,clientes=clientes,linhas=linhas,salvo=bool(request.args.get("salvo")),aviso=aviso)

    @app.route("/ordens-servico/<string:numero>/status",methods=["POST"])
    @_exigir_login
    def ordem_status_app(ctx,ns,numero):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        status=request.form.get("status")
        if status not in ("aberta","agendada","em_execucao","aguardando","concluida","cancelada"): return "Status inválido.",400
        with ns["conexao_db"]() as conn:
            conn.execute("""UPDATE ordens_servico SET status=%s,
                concluida_em=CASE WHEN %s='concluida' THEN CURRENT_TIMESTAMP ELSE concluida_em END,
                atualizado_em=CURRENT_TIMESTAMP WHERE numero=%s AND empresa_id=%s""",
                (status,status,numero,ctx["empresa_id"]))
        return redirect(url_for("ordens_servico_app"))

    @app.route("/tarefas", methods=["GET","POST"])
    @_exigir_login
    def tarefas_app(ctx, ns):
        eid=ctx["empresa_id"]; aviso=None
        if request.method=="POST":
            if not _pode_escrever(ctx): return "Sem permissão.",403
            titulo=(request.form.get("titulo") or "").strip()[:180]; prazo=(request.form.get("prazo") or "").strip() or None
            try:
                if len(titulo)<2: raise ValueError()
                with ns["conexao_db"]() as conn:
                    conn.execute("INSERT INTO tarefas(empresa_id,titulo,prazo,prioridade) VALUES(%s,%s,%s,%s)",
                                 (eid,titulo,prazo,request.form.get("prioridade") if request.form.get("prioridade") in ("baixa","normal","alta") else "normal"))
                return redirect(url_for("tarefas_app",salvo=1))
            except ValueError: aviso="Informe um título válido."
            except Exception as erro: print("TAREFA_ERRO",repr(erro),flush=True); aviso="Falha ao salvar. Confira a migração operacional."
        with ns["conexao_db"]() as conn:
            linhas=conn.execute("SELECT id,titulo,status,prioridade,prazo FROM tarefas WHERE empresa_id=%s ORDER BY (prazo IS NULL),prazo DESC,criado_em DESC LIMIT 150",(eid,)).fetchall()
        conteudo="""<section class="card"><h2>Nova tarefa</h2><form method="post"><div class="grid">
        <label>Tarefa *<input name="titulo" required maxlength="180"></label><label>Prazo<input name="prazo" type="datetime-local"></label>
        <label>Prioridade<select name="prioridade"><option>normal</option><option>baixa</option><option>alta</option></select></label></div><p><button>Criar tarefa</button></p></form></section>
        <section class="card"><h2>Lista de tarefas</h2>{% for t in linhas %}<div class="item"><div><b>{{t[1]}}</b><div class="muted">{{t[3]}} · {{t[4].strftime('%d/%m/%Y %H:%M') if t[4] else 'Sem prazo'}}</div></div>
        <form method="post" action="{{url_for('tarefa_status_app', tarefa_id=t[0])}}" style="min-width:150px"><select name="status" onchange="this.form.submit()"><option value="pendente" {{'selected' if t[2]=='pendente'}}>Pendente</option><option value="em_andamento" {{'selected' if t[2]=='em_andamento'}}>Em andamento</option><option value="concluida" {{'selected' if t[2]=='concluida'}}>Concluída</option><option value="cancelada" {{'selected' if t[2]=='cancelada'}}>Cancelada</option></select></form></div>{% else %}<p class="muted">Nenhuma tarefa cadastrada.</p>{% endfor %}</section>"""
        return _pagina_operacao("Tarefas",conteudo,linhas=linhas,salvo=bool(request.args.get("salvo")),aviso=aviso)

    @app.route("/tarefas/<int:tarefa_id>/status",methods=["POST"])
    @_exigir_login
    def tarefa_status_app(ctx,ns,tarefa_id):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        status=request.form.get("status")
        if status not in ("pendente","em_andamento","concluida","cancelada"): return "Status inválido.",400
        with ns["conexao_db"]() as conn:
            conn.execute("UPDATE tarefas SET status=%s WHERE id=%s AND empresa_id=%s",(status,tarefa_id,ctx["empresa_id"]))
        return redirect(url_for("tarefas_app"))

    @app.route("/agenda", methods=["GET","POST"])
    @_exigir_login
    def agenda_operacional_app(ctx, ns):
        eid=ctx["empresa_id"]; aviso=None
        if request.method=="POST":
            if not _pode_escrever(ctx): return "Sem permissão.",403
            titulo=(request.form.get("titulo") or "").strip()[:180]; inicio=(request.form.get("inicio") or "").strip(); fim=(request.form.get("fim") or "").strip() or None
            try:
                if len(titulo)<2 or not inicio: raise ValueError()
                with ns["conexao_db"]() as conn:
                    conn.execute("INSERT INTO agenda_compromissos(empresa_id,titulo,inicio,fim,descricao) VALUES(%s,%s,%s,%s,%s)",
                                 (eid,titulo,inicio,fim,(request.form.get("descricao") or "").strip() or None))
                return redirect(url_for("agenda_operacional_app",salvo=1))
            except ValueError: aviso="Informe título e horário válidos."
            except Exception as erro: print("AGENDA_ERRO",repr(erro),flush=True); aviso="Falha ao salvar. Confira a migração operacional."
        with ns["conexao_db"]() as conn:
            linhas=conn.execute("SELECT titulo,inicio,fim,status,descricao FROM agenda_compromissos WHERE empresa_id=%s AND status<>'cancelado' ORDER BY inicio LIMIT 150",(eid,)).fetchall()
        conteudo="""<section class="card"><h2>Novo compromisso</h2><form method="post"><div class="grid">
        <label>Compromisso *<input name="titulo" required maxlength="180"></label><label>Início *<input type="datetime-local" name="inicio" required></label>
        <label>Fim<input type="datetime-local" name="fim"></label></div><p><label>Observações<textarea name="descricao" maxlength="2000"></textarea></label></p><button>Agendar</button></form></section>
        <section class="card"><h2>Agenda</h2>{% for a in linhas %}<div class="item"><div><b>{{a[0]}}</b><div class="muted">{{a[1].strftime('%d/%m/%Y %H:%M')}}{% if a[2] %} até {{a[2].strftime('%H:%M')}}{% endif %} · {{a[3]}}</div>{% if a[4] %}<div class="muted">{{a[4]}}</div>{% endif %}</div></div>{% else %}<p class="muted">Agenda vazia.</p>{% endfor %}</section>"""
        return _pagina_operacao("Agenda",conteudo,linhas=linhas,salvo=bool(request.args.get("salvo")),aviso=aviso)



    # ---------------- Plataforma integrada: CRM comercial, suporte, projetos e IA ----------------
    @app.route("/oportunidades", methods=["GET","POST"])
    @_exigir_login
    def oportunidades_app(ctx, ns):
        eid=ctx["empresa_id"]; aviso=None
        if request.method=="POST":
            if not _pode_escrever(ctx): return "Sem permissão.",403
            titulo=(request.form.get("titulo") or "").strip()[:180]
            try:
                valor=float(_decimal_formulario(request.form.get("valor"), "0"))
                cliente=int(request.form.get("cliente_id") or 0) or None
                if len(titulo)<2 or valor<0: raise ValueError()
                with ns["conexao_db"]() as conn:
                    if cliente and not conn.execute("SELECT 1 FROM clientes WHERE id=%s AND empresa_id=%s",(cliente,eid)).fetchone(): raise ValueError()
                    conn.execute("INSERT INTO oportunidades(empresa_id,cliente_id,titulo,valor,origem) VALUES(%s,%s,%s,%s,%s)",
                        (eid,cliente,titulo,valor,(request.form.get("origem") or "manual")[:80]))
                return redirect(url_for("oportunidades_app",salvo=1))
            except ValueError: aviso="Confira o título, cliente e valor."
            except Exception as erro: print("OPORTUNIDADE_ERRO",repr(erro),flush=True); aviso="Não foi possível salvar. Verifique a migração da plataforma."
        with ns["conexao_db"]() as conn:
            clientes=conn.execute("SELECT id,nome FROM clientes WHERE empresa_id=%s ORDER BY nome LIMIT 300",(eid,)).fetchall()
            linhas=conn.execute("""SELECT o.id,o.titulo,o.valor,o.status,o.criado_em,c.nome FROM oportunidades o
                LEFT JOIN clientes c ON c.id=o.cliente_id AND c.empresa_id=o.empresa_id
                WHERE o.empresa_id=%s ORDER BY o.atualizado_em DESC LIMIT 150""",(eid,)).fetchall()
        conteudo="""<section class="card"><h2>Nova oportunidade</h2><form method="post"><div class="grid">
        <label>Negócio *<input name="titulo" required maxlength="180"></label><label>Cliente<select name="cliente_id"><option value="">Sem vínculo</option>{% for c in clientes %}<option value="{{c[0]}}">{{c[1]}}</option>{% endfor %}</select></label>
        <label>Valor previsto (R$)<input name="valor" inputmode="decimal" value="0,00"></label><label>Origem<input name="origem" maxlength="80" placeholder="WhatsApp, indicação..."></label></div><button>Criar oportunidade</button></form></section>
        <section class="card"><h2>Pipeline comercial</h2>{% for o in linhas %}<div class="item"><div><b>#{{o[0]}} · {{o[1]}}</b><div class="muted">{{o[5] or 'Sem cliente'}} · {{o[4].strftime('%d/%m/%Y') if o[4] else ''}}</div></div><div><b>R$ {{'%.2f'|format(o[2])|replace('.',',')}}</b><form method="post" action="{{url_for('oportunidade_status_app',oportunidade_id=o[0])}}"><select name="status" onchange="this.form.submit()">{% for s,n in [('aberta','Aberta'),('ganha','Ganha'),('perdida','Perdida'),('arquivada','Arquivada')] %}<option value="{{s}}" {{'selected' if o[3]==s}}>{{n}}</option>{% endfor %}</select></form></div></div>{% else %}<p class="muted">Nenhuma oportunidade cadastrada.</p>{% endfor %}</section>"""
        return _pagina_operacao("Oportunidades",conteudo,clientes=clientes,linhas=linhas,salvo=bool(request.args.get("salvo")),aviso=aviso)

    @app.route("/oportunidades/<int:oportunidade_id>/status",methods=["POST"])
    @_exigir_login
    def oportunidade_status_app(ctx,ns,oportunidade_id):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        status=request.form.get("status")
        if status not in ("aberta","ganha","perdida","arquivada"): return "Status inválido.",400
        with ns["conexao_db"]() as conn:
            conn.execute("UPDATE oportunidades SET status=%s,atualizado_em=now() WHERE id=%s AND empresa_id=%s",(status,oportunidade_id,ctx["empresa_id"]))
        return redirect(url_for("oportunidades_app"))

    @app.route("/projetos",methods=["GET","POST"])
    @_exigir_login
    def projetos_app(ctx,ns):
        eid=ctx["empresa_id"]; aviso=None
        if request.method=="POST":
            if not _pode_escrever(ctx): return "Sem permissão.",403
            nome=(request.form.get("nome") or "").strip()[:180]
            try:
                cliente=int(request.form.get("cliente_id") or 0) or None
                if len(nome)<2: raise ValueError()
                with ns["conexao_db"]() as conn:
                    if cliente and not conn.execute("SELECT 1 FROM clientes WHERE id=%s AND empresa_id=%s",(cliente,eid)).fetchone(): raise ValueError()
                    conn.execute("INSERT INTO projetos(empresa_id,cliente_id,nome,descricao) VALUES(%s,%s,%s,%s)",
                        (eid,cliente,nome,(request.form.get("descricao") or "").strip()[:3000] or None))
                return redirect(url_for("projetos_app",salvo=1))
            except ValueError: aviso="Informe um nome e um cliente válido."
            except Exception as erro: print("PROJETO_ERRO",repr(erro),flush=True); aviso="Não foi possível salvar."
        with ns["conexao_db"]() as conn:
            clientes=conn.execute("SELECT id,nome FROM clientes WHERE empresa_id=%s ORDER BY nome LIMIT 300",(eid,)).fetchall()
            linhas=conn.execute("""SELECT p.id,p.nome,p.status,p.inicio,p.fim_previsto,c.nome FROM projetos p
                LEFT JOIN clientes c ON c.id=p.cliente_id AND c.empresa_id=p.empresa_id
                WHERE p.empresa_id=%s ORDER BY p.criado_em DESC LIMIT 100""",(eid,)).fetchall()
        conteudo="""<section class="card"><h2>Novo projeto</h2><form method="post"><div class="grid"><label>Nome *<input name="nome" required></label><label>Cliente<select name="cliente_id"><option value="">Sem vínculo</option>{% for c in clientes %}<option value="{{c[0]}}">{{c[1]}}</option>{% endfor %}</select></label></div><p><label>Descrição<textarea name="descricao"></textarea></label></p><button>Criar projeto</button></form></section>
        <section class="card"><h2>Projetos</h2>{% for p in linhas %}<div class="item"><div><b>{{p[1]}}</b><div class="muted">{{p[5] or 'Sem cliente'}} · {{p[3] or 'Sem início'}} · previsão {{p[4] or '—'}}</div></div><form method="post" action="{{url_for('projeto_status_app',projeto_id=p[0])}}"><select name="status" onchange="this.form.submit()">{% for s,n in [('planejamento','Planejamento'),('em_andamento','Em andamento'),('pausado','Pausado'),('concluido','Concluído'),('cancelado','Cancelado')] %}<option value="{{s}}" {{'selected' if p[2]==s}}>{{n}}</option>{% endfor %}</select></form></div>{% else %}<p class="muted">Nenhum projeto cadastrado.</p>{% endfor %}</section>"""
        return _pagina_operacao("Projetos",conteudo,clientes=clientes,linhas=linhas,salvo=bool(request.args.get("salvo")),aviso=aviso)

    @app.route("/projetos/<int:projeto_id>/status",methods=["POST"])
    @_exigir_login
    def projeto_status_app(ctx,ns,projeto_id):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        status=request.form.get("status")
        if status not in ("planejamento","em_andamento","pausado","concluido","cancelado"): return "Status inválido.",400
        with ns["conexao_db"]() as conn: conn.execute("UPDATE projetos SET status=%s,atualizado_em=now() WHERE id=%s AND empresa_id=%s",(status,projeto_id,ctx["empresa_id"]))
        return redirect(url_for("projetos_app"))

    @app.route("/chamados",methods=["GET","POST"])
    @_exigir_login
    def chamados_app(ctx,ns):
        eid=ctx["empresa_id"]; aviso=None
        if request.method=="POST":
            if not _pode_escrever(ctx): return "Sem permissão.",403
            assunto=(request.form.get("assunto") or "").strip()[:180]
            try:
                cliente=int(request.form.get("cliente_id") or 0) or None
                if len(assunto)<3: raise ValueError()
                with ns["conexao_db"]() as conn:
                    if cliente and not conn.execute("SELECT 1 FROM clientes WHERE id=%s AND empresa_id=%s",(cliente,eid)).fetchone(): raise ValueError()
                    prox=conn.execute("SELECT COUNT(*)+1 FROM chamados_suporte WHERE empresa_id=%s",(eid,)).fetchone()[0]
                    conn.execute("INSERT INTO chamados_suporte(empresa_id,cliente_id,numero,assunto,descricao,prioridade) VALUES(%s,%s,%s,%s,%s,%s)",
                        (eid,cliente,f"CH-{prox:06d}",assunto,(request.form.get("descricao") or "").strip()[:3000],request.form.get("prioridade") if request.form.get("prioridade") in ("baixa","normal","alta","urgente") else "normal"))
                return redirect(url_for("chamados_app",salvo=1))
            except ValueError: aviso="Confira assunto e cliente."
            except Exception as erro: print("CHAMADO_ERRO",repr(erro),flush=True); aviso="Não foi possível abrir o chamado."
        with ns["conexao_db"]() as conn:
            clientes=conn.execute("SELECT id,nome FROM clientes WHERE empresa_id=%s ORDER BY nome LIMIT 300",(eid,)).fetchall()
            linhas=conn.execute("""SELECT h.id,h.numero,h.assunto,h.prioridade,h.status,h.criado_em,c.nome FROM chamados_suporte h
                LEFT JOIN clientes c ON c.id=h.cliente_id AND c.empresa_id=h.empresa_id
                WHERE h.empresa_id=%s ORDER BY h.criado_em DESC LIMIT 150""",(eid,)).fetchall()
        conteudo="""<section class="card"><h2>Abrir chamado</h2><form method="post"><div class="grid"><label>Assunto *<input name="assunto" required></label><label>Cliente<select name="cliente_id"><option value="">Sem vínculo</option>{% for c in clientes %}<option value="{{c[0]}}">{{c[1]}}</option>{% endfor %}</select></label><label>Prioridade<select name="prioridade"><option>normal</option><option>baixa</option><option>alta</option><option>urgente</option></select></label></div><p><label>Descrição<textarea name="descricao"></textarea></label></p><button>Abrir chamado</button></form></section>
        <section class="card"><h2>Atendimento e SLA</h2>{% for h in linhas %}<div class="item"><div><b>{{h[1]}} · {{h[2]}}</b><div class="muted">{{h[6] or 'Sem cliente'}} · {{h[3]}} · {{h[5].strftime('%d/%m/%Y %H:%M') if h[5] else ''}}</div></div><form method="post" action="{{url_for('chamado_status_app',chamado_id=h[0])}}"><select name="status" onchange="this.form.submit()">{% for s,n in [('aberto','Aberto'),('em_atendimento','Em atendimento'),('aguardando_cliente','Aguardando cliente'),('resolvido','Resolvido'),('fechado','Fechado')] %}<option value="{{s}}" {{'selected' if h[4]==s}}>{{n}}</option>{% endfor %}</select></form></div>{% else %}<p class="muted">Nenhum chamado aberto.</p>{% endfor %}</section>"""
        return _pagina_operacao("Suporte e chamados",conteudo,clientes=clientes,linhas=linhas,salvo=bool(request.args.get("salvo")),aviso=aviso)

    @app.route("/chamados/<int:chamado_id>/status",methods=["POST"])
    @_exigir_login
    def chamado_status_app(ctx,ns,chamado_id):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        status=request.form.get("status")
        if status not in ("aberto","em_atendimento","aguardando_cliente","resolvido","fechado"): return "Status inválido.",400
        with ns["conexao_db"]() as conn: conn.execute("UPDATE chamados_suporte SET status=%s,atualizado_em=now() WHERE id=%s AND empresa_id=%s",(status,chamado_id,ctx["empresa_id"]))
        return redirect(url_for("chamados_app"))

    @app.route("/conhecimento",methods=["GET","POST"])
    @_exigir_login
    def conhecimento_app(ctx,ns):
        eid=ctx["empresa_id"]; aviso=None
        if request.method=="POST":
            if not _pode_escrever(ctx): return "Sem permissão.",403
            titulo=(request.form.get("titulo") or "").strip()[:180]; conteudo_txt=(request.form.get("conteudo") or "").strip()
            if len(titulo)<2 or len(conteudo_txt)<10: aviso="Informe título e conteúdo (mínimo 10 caracteres)."
            else:
                try:
                    with ns["conexao_db"]() as conn:
                        conn.execute("INSERT INTO base_conhecimento(empresa_id,titulo,tipo,fonte,conteudo) VALUES(%s,%s,%s,%s,%s)",
                            (eid,titulo,request.form.get("tipo") if request.form.get("tipo") in ("texto","url","faq") else "texto",(request.form.get("fonte") or "").strip()[:500],conteudo_txt[:30000]))
                    return redirect(url_for("conhecimento_app",salvo=1))
                except Exception as erro: print("CONHECIMENTO_ERRO",repr(erro),flush=True); aviso="Não foi possível salvar. Verifique a migração."
        with ns["conexao_db"]() as conn:
            linhas=conn.execute("SELECT id,titulo,tipo,fonte,ativo,criado_em FROM base_conhecimento WHERE empresa_id=%s ORDER BY criado_em DESC LIMIT 150",(eid,)).fetchall()
        conteudo="""<section class="card"><h2>Adicionar fonte de conhecimento</h2><form method="post"><div class="grid"><label>Título *<input name="titulo" required></label><label>Tipo<select name="tipo"><option value="texto">Texto</option><option value="faq">Pergunta frequente</option><option value="url">URL (referência)</option></select></label><label>Fonte / URL<input name="fonte"></label></div><p><label>Conteúdo *</label><textarea name="conteudo" required minlength="10" maxlength="30000"></textarea></p><button>Salvar conhecimento</button></form></section>
        <section class="card"><h2>Fontes cadastradas</h2>{% for k in linhas %}<div class="item"><div><b>{{k[1]}}</b><div class="muted">{{k[2]}} · {{k[3] or 'Conteúdo interno'}} · {{k[5].strftime('%d/%m/%Y') if k[5] else ''}}</div></div><form method="post" action="{{url_for('conhecimento_status_app',item_id=k[0])}}"><input type="hidden" name="ativo" value="{{'0' if k[4] else '1'}}"><button style="width:auto">{{'Desativar' if k[4] else 'Reativar'}}</button></form></div>{% else %}<p class="muted">Nenhuma fonte cadastrada.</p>{% endfor %}</section>"""
        return _pagina_operacao("Base de conhecimento da IA",conteudo,linhas=linhas,salvo=bool(request.args.get("salvo")),aviso=aviso)

    @app.route("/conhecimento/<int:item_id>/status",methods=["POST"])
    @_exigir_login
    def conhecimento_status_app(ctx,ns,item_id):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        ativo=request.form.get("ativo")=="1"
        with ns["conexao_db"]() as conn: conn.execute("UPDATE base_conhecimento SET ativo=%s,atualizado_em=now() WHERE id=%s AND empresa_id=%s",(ativo,item_id,ctx["empresa_id"]))
        return redirect(url_for("conhecimento_app"))

    @app.route("/automacoes",methods=["GET","POST"])
    @_exigir_login
    def automacoes_app(ctx,ns):
        eid=ctx["empresa_id"]; aviso=None
        if request.method=="POST":
            if not _pode_escrever(ctx): return "Sem permissão.",403
            nome=(request.form.get("nome") or "").strip()[:160]; descricao=(request.form.get("descricao") or "").strip()[:1000]
            gatilho="manual"
            tarefa=(request.form.get("tarefa") or "").strip()[:180]
            prioridade=request.form.get("prioridade") if request.form.get("prioridade") in ("baixa","normal","alta") else "normal"
            if len(nome)<2 or len(tarefa)<2: aviso="Informe nome do fluxo e título da tarefa que será criada."
            else:
                try:
                    definicao={"versao":1,"passos":[{"acao":"criar_tarefa","titulo":tarefa,"prioridade":prioridade}]}
                    with ns["conexao_db"]() as conn:
                        conn.execute("INSERT INTO fluxos_automacao(empresa_id,nome,descricao,gatilho,definicao) VALUES(%s,%s,%s,%s,%s::jsonb)",
                            (eid,nome,descricao,gatilho,json.dumps(definicao,ensure_ascii=False)))
                    return redirect(url_for("automacoes_app",salvo=1))
                except Exception as erro: print("AUTOMACAO_ERRO",repr(erro),flush=True); aviso="Não foi possível criar o fluxo."
        with ns["conexao_db"]() as conn:
            linhas=conn.execute("SELECT id,nome,descricao,gatilho,ativo,versao FROM fluxos_automacao WHERE empresa_id=%s ORDER BY criado_em DESC LIMIT 100",(eid,)).fetchall()
        conteudo="""<section class="card"><h2>Nova automação manual</h2><p class="muted">Nesta primeira etapa o fluxo cria uma tarefa interna. Ele só roda quando alguém clicar em Executar; não dispara sozinho por mensagens ou pagamentos.</p><form method="post"><div class="grid"><label>Nome *<input name="nome" required maxlength="160"></label><label>Tarefa a criar *<input name="tarefa" required maxlength="180"></label><label>Prioridade<select name="prioridade"><option value="normal">Normal</option><option value="baixa">Baixa</option><option value="alta">Alta</option></select></label></div><p><label>Descrição<textarea name="descricao" maxlength="1000"></textarea></label></p><button>Salvar fluxo</button></form></section>
        <section class="card"><h2>Fluxos</h2>{% for f in linhas %}<div class="item"><div><b>{{f[1]}}</b><div class="muted">{{f[3]}} · v{{f[5]}} · {{f[2] or ''}}</div></div><div><form method="post" action="{{url_for('automacao_executar_app',fluxo_id=f[0])}}"><button style="width:auto">Executar agora</button></form></div></div>{% else %}<p class="muted">Nenhum fluxo cadastrado.</p>{% endfor %}</section>"""
        return _pagina_operacao("Automações",conteudo,linhas=linhas,salvo=bool(request.args.get("salvo")),aviso=aviso)

    @app.route("/automacoes/<int:fluxo_id>/executar",methods=["POST"])
    @_exigir_login
    def automacao_executar_app(ctx,ns,fluxo_id):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        eid=ctx["empresa_id"]
        try:
            with ns["conexao_db"]() as conn:
                fluxo=conn.execute("SELECT definicao FROM fluxos_automacao WHERE id=%s AND empresa_id=%s",(fluxo_id,eid)).fetchone()
                if not fluxo: return "Fluxo não encontrado.",404
                definicao=fluxo[0] if isinstance(fluxo[0],dict) else json.loads(fluxo[0] or "{}")
                passos=definicao.get("passos") if isinstance(definicao,dict) else None
                if not isinstance(passos,list) or len(passos)!=1: return "Definição de fluxo inválida.",400
                passo=passos[0]
                if not isinstance(passo,dict) or passo.get("acao")!="criar_tarefa": return "Ação ainda não suportada.",400
                titulo=(passo.get("titulo") or "").strip()[:180]
                prioridade=passo.get("prioridade") if passo.get("prioridade") in ("baixa","normal","alta") else "normal"
                if len(titulo)<2: return "Título da tarefa inválido.",400
                conn.execute("INSERT INTO tarefas(empresa_id,titulo,descricao,prioridade) VALUES(%s,%s,%s,%s)",
                    (eid,titulo,"Criada pelo fluxo de automação #"+str(fluxo_id),prioridade))
                conn.execute("""INSERT INTO execucoes_automacao(empresa_id,fluxo_id,status,contexto,finalizada_em)
                    VALUES(%s,%s,'concluida',%s::jsonb,now())""",
                    (eid,fluxo_id,json.dumps({"acao":"criar_tarefa","titulo":titulo},ensure_ascii=False)))
            return redirect(url_for("automacoes_app",executado=1))
        except Exception as erro:
            print("AUTOMACAO_EXECUCAO_ERRO",repr(erro),flush=True)
            try:
                with ns["conexao_db"]() as conn:
                    conn.execute("""INSERT INTO execucoes_automacao(empresa_id,fluxo_id,status,erro,finalizada_em)
                        VALUES(%s,%s,'falhou',%s,now())""",(eid,fluxo_id,str(erro)[:1000]))
            except Exception: pass
            return "Falha ao executar o fluxo. Consulte os registros de execução.",500

    @app.route("/automacoes/<int:fluxo_id>/status",methods=["POST"])
    @_exigir_login
    def automacao_status_app(ctx,ns,fluxo_id):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        ativo=request.form.get("ativo")=="1"
        # Até o executor estar instalado, não permitir ativar fluxos que não executam ações.
        if ativo: return "O executor ainda não está habilitado. O fluxo permanece pausado.",409
        with ns["conexao_db"]() as conn: conn.execute("UPDATE fluxos_automacao SET ativo=FALSE,atualizado_em=now() WHERE id=%s AND empresa_id=%s",(fluxo_id,ctx["empresa_id"]))
        return redirect(url_for("automacoes_app"))

    @app.route("/produtos-catalogo",methods=["GET","POST"])
    @_exigir_login
    def produtos_catalogo_app(ctx,ns):
        eid=ctx["empresa_id"]; aviso=None
        if request.method=="POST":
            if not _pode_escrever(ctx): return "Sem permissão.",403
            nome=(request.form.get("nome") or "").strip()[:180]; sku=(request.form.get("sku") or "").strip()[:80] or None
            try:
                preco=float(_decimal_formulario(request.form.get("preco"), "0"))
                if len(nome)<2 or preco<0: raise ValueError()
                with ns["conexao_db"]() as conn: conn.execute("INSERT INTO produtos_catalogo(empresa_id,nome,sku,descricao,preco) VALUES(%s,%s,%s,%s,%s)",
                    (eid,nome,sku,(request.form.get("descricao") or "").strip()[:2000],preco))
                return redirect(url_for("produtos_catalogo_app",salvo=1))
            except ValueError: aviso="Confira nome e preço."
            except Exception as erro: print("PRODUTO_ERRO",repr(erro),flush=True); aviso="Não foi possível salvar o produto."
        with ns["conexao_db"]() as conn:
            linhas=conn.execute("SELECT id,nome,sku,preco,estoque,ativo FROM produtos_catalogo WHERE empresa_id=%s ORDER BY nome LIMIT 200",(eid,)).fetchall()
        conteudo="""<section class="card"><h2>Novo produto</h2><form method="post"><div class="grid"><label>Nome *<input name="nome" required></label><label>SKU<input name="sku"></label><label>Preço (R$)<input name="preco" inputmode="decimal" value="0,00"></label></div><p><label>Descrição<textarea name="descricao"></textarea></label></p><button>Salvar produto</button></form></section><section class="card"><h2>Catálogo</h2>{% for p in linhas %}<div class="item"><div><b>{{p[1]}}</b><div class="muted">{{p[2] or 'Sem SKU'}} · {{'Estoque: ' ~ p[4] if p[4] is not none else 'Estoque não controlado'}}</div></div><b>R$ {{'%.2f'|format(p[3])|replace('.',',')}}</b></div>{% else %}<p class="muted">Nenhum produto.</p>{% endfor %}</section>"""
        return _pagina_operacao("Produtos e catálogo",conteudo,linhas=linhas,salvo=bool(request.args.get("salvo")),aviso=aviso)



    # ------------------- Caixa compartilhada: notas, atribuição e consentimento -------------------
    @app.route("/chat/nota", methods=["POST"])
    @_exigir_login
    def chat_nota_app(ctx,ns):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        phone="".join(ch for ch in (request.form.get("phone") or "") if ch.isdigit())
        conteudo=(request.form.get("conteudo") or "").strip()
        if len(phone)<10 or not conteudo or len(conteudo)>5000: return "Telefone ou nota inválidos.",400
        with ns["conexao_db"]() as conn:
            existe=conn.execute("SELECT 1 FROM conversas_whatsapp WHERE empresa_id=%s AND phone=%s LIMIT 1",(ctx["empresa_id"],phone)).fetchone()
            if not existe: return "Conversa não encontrada nesta empresa.",404
            conn.execute("INSERT INTO notas_conversa(empresa_id,phone,usuario_id,conteudo) VALUES(%s,%s,%s,%s)",
                (ctx["empresa_id"],phone,ctx["usuario_id"],conteudo))
        return redirect(url_for("chat_painel",phone=phone))

    @app.route("/chat/atribuir", methods=["POST"])
    @_exigir_login
    def chat_atribuir_app(ctx,ns):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        phone="".join(ch for ch in (request.form.get("phone") or "") if ch.isdigit())
        try: usuario_id=int(request.form.get("usuario_id") or 0)
        except ValueError: return "Usuário inválido.",400
        if len(phone)<10 or usuario_id<=0: return "Conversa e usuário são obrigatórios.",400
        with ns["conexao_db"]() as conn:
            if not conn.execute("SELECT 1 FROM conversas_whatsapp WHERE empresa_id=%s AND phone=%s LIMIT 1",(ctx["empresa_id"],phone)).fetchone():
                return "Conversa não encontrada nesta empresa.",404
            if not conn.execute("SELECT 1 FROM usuarios_empresas WHERE empresa_id=%s AND usuario_id=%s AND ativo=TRUE",(ctx["empresa_id"],usuario_id)).fetchone():
                return "O usuário não pertence a esta empresa.",403
            conn.execute("UPDATE equipe_atribuicoes SET status='encerrada',encerrado_em=now() WHERE empresa_id=%s AND phone=%s AND status='ativa'",(ctx["empresa_id"],phone))
            conn.execute("INSERT INTO equipe_atribuicoes(empresa_id,phone,usuario_id,atribuido_por) VALUES(%s,%s,%s,%s)",
                (ctx["empresa_id"],phone,usuario_id,ctx["usuario_id"]))
        return redirect(url_for("chat_painel",phone=phone))

    @app.route("/chat/consentimento", methods=["POST"])
    @_exigir_login
    def chat_consentimento_app(ctx,ns):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        phone="".join(ch for ch in (request.form.get("phone") or "") if ch.isdigit())
        finalidade=request.form.get("finalidade")
        permitido=request.form.get("permitido")=="1"
        if len(phone)<10 or finalidade not in ("atendimento","marketing","notificacoes"): return "Dados inválidos.",400
        with ns["conexao_db"]() as conn:
            conn.execute("""INSERT INTO consentimentos_contato(empresa_id,phone,finalidade,permitido,origem)
                VALUES(%s,%s,%s,%s,'painel')
                ON CONFLICT(empresa_id,phone,finalidade) DO UPDATE
                SET permitido=EXCLUDED.permitido,origem=EXCLUDED.origem,registrado_em=now()""",
                (ctx["empresa_id"],phone,finalidade,permitido))
        return redirect(url_for("chat_painel",phone=phone))

    @app.route("/respostas-rapidas", methods=["GET","POST"])
    @_exigir_login
    def respostas_rapidas_app(ctx,ns):
        if not _pode_escrever(ctx) and request.method=="POST": return "Sem permissão.",403
        eid=ctx["empresa_id"]; aviso=None
        if request.method=="POST":
            atalho=(request.form.get("atalho") or "").strip().lower()[:40]
            titulo=(request.form.get("titulo") or "").strip()[:100]
            conteudo=(request.form.get("conteudo") or "").strip()[:3000]
            if not atalho or any(ch not in "abcdefghijklmnopqrstuvwxyz0123456789_-" for ch in atalho) or len(titulo)<2 or len(conteudo)<2:
                aviso="Use um atalho simples (letras, números, _ ou -), título e conteúdo."
            else:
                try:
                    with ns["conexao_db"]() as conn:
                        conn.execute("INSERT INTO respostas_rapidas(empresa_id,atalho,titulo,conteudo) VALUES(%s,%s,%s,%s)",
                            (eid,atalho,titulo,conteudo))
                    return redirect(url_for("respostas_rapidas_app",salvo=1))
                except Exception as erro: print("RESPOSTA_RAPIDA_ERRO",repr(erro),flush=True); aviso="Não foi possível salvar. O atalho pode já existir."
        with ns["conexao_db"]() as conn:
            linhas=conn.execute("SELECT id,atalho,titulo,conteudo,ativo FROM respostas_rapidas WHERE empresa_id=%s ORDER BY titulo",(eid,)).fetchall()
        conteudo_html="""<section class="card"><h2>Nova resposta rápida</h2><form method="post"><div class="grid"><label>Atalho *<input name="atalho" required placeholder="saudacao"></label><label>Título *<input name="titulo" required></label></div><p><label>Mensagem *</label><textarea name="conteudo" required maxlength="3000"></textarea></p><button>Salvar resposta</button></form></section>
        <section class="card"><h2>Biblioteca da equipe</h2>{% for r in linhas %}<div class="item"><div><b>/{{r[1]}} · {{r[2]}}</b><div class="muted">{{r[3]}}</div></div><form method="post" action="{{url_for('resposta_rapida_status_app',item_id=r[0])}}"><input type="hidden" name="ativo" value="{{'0' if r[4] else '1'}}"><button style="width:auto">{{'Desativar' if r[4] else 'Ativar'}}</button></form></div>{% else %}<p class="muted">Nenhuma resposta cadastrada.</p>{% endfor %}</section>"""
        return _pagina_operacao("Respostas rápidas",conteudo_html,linhas=linhas,salvo=bool(request.args.get("salvo")),aviso=aviso)

    @app.route("/respostas-rapidas/<int:item_id>/status", methods=["POST"])
    @_exigir_login
    def resposta_rapida_status_app(ctx,ns,item_id):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        ativo=request.form.get("ativo")=="1"
        with ns["conexao_db"]() as conn:
            conn.execute("UPDATE respostas_rapidas SET ativo=%s WHERE id=%s AND empresa_id=%s",(ativo,item_id,ctx["empresa_id"]))
        return redirect(url_for("respostas_rapidas_app"))

    @app.route("/caixa-equipe")
    @_exigir_login
    def caixa_equipe_app(ctx,ns):
        eid=ctx["empresa_id"]
        with ns["conexao_db"]() as conn:
            membros=conn.execute("""SELECT u.id,COALESCE(u.nome,u.usuario),ue.papel
                FROM usuarios_empresas ue JOIN usuarios u ON u.id=ue.usuario_id
                WHERE ue.empresa_id=%s AND ue.ativo AND u.ativo ORDER BY u.nome""",(eid,)).fetchall()
            atribuicoes=conn.execute("""SELECT a.phone,COALESCE(u.nome,u.usuario),a.criado_em
                FROM equipe_atribuicoes a JOIN usuarios u ON u.id=a.usuario_id
                WHERE a.empresa_id=%s AND a.status='ativa' ORDER BY a.criado_em DESC LIMIT 100""",(eid,)).fetchall()
        conteudo_html="""<section class="card"><h2>Conversas atribuídas</h2>{% for a in atribuicoes %}<div class="item"><div><b>{{a[0]}}</b><div class="muted">{{a[1]}} · {{a[2].strftime('%d/%m/%Y %H:%M') if a[2] else ''}}</div></div><a href="{{url_for('chat_painel',phone=a[0])}}">Abrir</a></div>{% else %}<p class="muted">Nenhuma conversa atribuída.</p>{% endfor %}</section><section class="card"><h2>Equipe habilitada</h2>{% for m in membros %}<div class="item"><b>{{m[1]}}</b><span class="muted">{{m[2]}}</span></div>{% endfor %}</section>"""
        return _pagina_operacao("Caixa da equipe",conteudo_html,membros=membros,atribuicoes=atribuicoes)



    # -------------------- Campanhas com proteção de consentimento --------------------
    @app.route("/campanhas", methods=["GET","POST"])
    @_exigir_login
    def campanhas_app(ctx,ns):
        eid=ctx["empresa_id"]; aviso=None
        if request.method=="POST":
            if not _pode_escrever(ctx): return "Sem permissão.",403
            nome=(request.form.get("nome") or "").strip()[:160]
            modelo=(request.form.get("mensagem") or "").strip()[:3000]
            if len(nome)<2 or len(modelo)<2: aviso="Informe nome e mensagem da campanha."
            else:
                try:
                    with ns["conexao_db"]() as conn:
                        campanha=conn.execute("""INSERT INTO campanhas(empresa_id,nome,canal,modelo,status,criada_por)
                            VALUES(%s,%s,'whatsapp',%s,'rascunho',%s) RETURNING id""",
                            (eid,nome,modelo,ctx["usuario_id"])).fetchone()
                        cid=campanha[0]
                        # Somente contatos com consentimento explícito de marketing ativo.
                        conn.execute("""INSERT INTO campanha_destinatarios(empresa_id,campanha_id,phone)
                            SELECT %s,%s,c.telefone
                              FROM clientes c
                              JOIN consentimentos_contato cc ON cc.empresa_id=c.empresa_id
                               AND cc.phone=c.telefone AND cc.finalidade='marketing' AND cc.permitido=TRUE
                             WHERE c.empresa_id=%s AND c.telefone IS NOT NULL AND length(c.telefone)>=10
                            ON CONFLICT(empresa_id,campanha_id,phone) DO NOTHING""",(eid,cid,eid))
                    return redirect(url_for("campanhas_app",salvo=1))
                except Exception as erro: print("CAMPANHA_ERRO",repr(erro),flush=True); aviso="Não foi possível criar a campanha."
        with ns["conexao_db"]() as conn:
            linhas=conn.execute("""SELECT c.id,c.nome,c.status,c.criado_em,
                (SELECT COUNT(*) FROM campanha_destinatarios d WHERE d.empresa_id=c.empresa_id AND d.campanha_id=c.id),
                c.modelo FROM campanhas c WHERE c.empresa_id=%s ORDER BY c.criado_em DESC LIMIT 100""",(eid,)).fetchall()
            elegiveis=conn.execute("""SELECT COUNT(*) FROM clientes c JOIN consentimentos_contato cc
                ON cc.empresa_id=c.empresa_id AND cc.phone=c.telefone AND cc.finalidade='marketing' AND cc.permitido=TRUE
                WHERE c.empresa_id=%s AND c.telefone IS NOT NULL""",(eid,)).fetchone()[0]
        conteudo_html="""<section class="card"><h2>Nova campanha (rascunho)</h2><p class="muted">A lista inclui somente contatos com consentimento explícito para marketing. Criar uma campanha não envia mensagens.</p><form method="post"><label>Nome *<input name="nome" required maxlength="160"></label><p><label>Mensagem/modelo *</label><textarea name="mensagem" required maxlength="3000"></textarea></p><button>Criar rascunho e preparar destinatários</button></form><p class="muted">Contatos atualmente elegíveis: {{elegiveis}}</p></section>
        <section class="card"><h2>Campanhas</h2>{% for c in linhas %}<div class="item"><div><b>{{c[1]}}</b><div class="muted">{{c[2]}} · {{c[3].strftime('%d/%m/%Y') if c[3] else ''}} · {{c[4]}} destinatários elegíveis</div><div class="muted">{{c[5][:120]}}</div></div></div>{% else %}<p class="muted">Nenhuma campanha criada.</p>{% endfor %}</section>"""
        return _pagina_operacao("Campanhas e consentimento",conteudo_html,linhas=linhas,elegiveis=elegiveis,salvo=bool(request.args.get("salvo")),aviso=aviso)



    # -------------------------- Agentes IA e ferramentas autorizáveis --------------------------
    @app.route("/agentes-ia", methods=["GET","POST"])
    @_exigir_login
    def agentes_ia_app(ctx,ns):
        eid=ctx["empresa_id"]; aviso=None
        ferramentas=("consultar_cliente","criar_oportunidade","criar_orcamento","criar_tarefa","abrir_chamado","gerar_pix")
        if request.method=="POST":
            if not _pode_escrever(ctx): return "Sem permissão.",403
            nome=(request.form.get("nome") or "").strip()[:120]
            objetivo=(request.form.get("objetivo") or "").strip()[:500]
            instrucoes=(request.form.get("instrucoes") or "").strip()[:8000]
            if len(nome)<2 or len(instrucoes)<10: aviso="Informe nome e instruções (mínimo 10 caracteres)."
            else:
                try:
                    with ns["conexao_db"]() as conn:
                        conn.execute("""INSERT INTO agentes_ia(empresa_id,nome,objetivo,instrucoes,modelo,ativo,exige_aprovacao)
                            VALUES(%s,%s,%s,%s,%s,TRUE,TRUE)""",
                            (eid,nome,objetivo,instrucoes,(request.form.get("modelo") or "gemini").strip()[:60]))
                    return redirect(url_for("agentes_ia_app",salvo=1))
                except Exception as erro: print("AGENTE_IA_ERRO",repr(erro),flush=True); aviso="Não foi possível criar o agente."
        with ns["conexao_db"]() as conn:
            agentes=conn.execute("""SELECT id,nome,objetivo,modelo,ativo,exige_aprovacao
                FROM agentes_ia WHERE empresa_id=%s ORDER BY criado_em DESC LIMIT 100""",(eid,)).fetchall()
            tools=conn.execute("""SELECT id,agente_id,ferramenta,habilitada,exige_confirmacao
                FROM agentes_ia_ferramentas WHERE empresa_id=%s ORDER BY agente_id,ferramenta""",(eid,)).fetchall()
        conteudo_html="""<section class="card"><h2>Criar agente</h2><p class="muted">Agentes são perfis de IA. Ferramentas começam desativadas e exigem confirmação. Ainda não executam ações no sistema.</p><form method="post"><div class="grid"><label>Nome *<input name="nome" required maxlength="120"></label><label>Modelo<input name="modelo" value="gemini"></label><label>Objetivo<input name="objetivo" maxlength="500"></label></div><p><label>Instruções *</label><textarea name="instrucoes" required minlength="10" maxlength="8000"></textarea></p><button>Criar agente</button></form></section>
        <section class="card"><h2>Agentes configurados</h2>{% for a in agentes %}<div class="item"><div><b>{{a[1]}}</b><div class="muted">{{a[2] or 'Sem objetivo'}} · {{a[3]}} · {{'Ativo' if a[4] else 'Pausado'}} · {{'Aprovação obrigatória' if a[5] else 'Sem aprovação'}}</div><form method="post" action="{{url_for('agente_status_app',agente_id=a[0])}}"><input type="hidden" name="ativo" value="{{'0' if a[4] else '1'}}"><button style="width:auto">{{'Pausar' if a[4] else 'Ativar'}}</button></form>
        <form method="post" action="{{url_for('agente_ferramenta_app',agente_id=a[0])}}"><label>Ferramenta<select name="ferramenta">{% for f in ferramentas %}<option value="{{f}}">{{f}}</option>{% endfor %}</select></label><input type="hidden" name="habilitada" value="1"><button style="width:auto">Habilitar com confirmação</button></form>
        {% for t in tools if t[1]==a[0] %}<div class="muted">{{t[2]}} · {{'Habilitada' if t[3] else 'Desativada'}} · confirmação {{'obrigatória' if t[4] else 'não exigida'}}</div>{% endfor %}
        </div></div>{% else %}<p class="muted">Nenhum agente cadastrado.</p>{% endfor %}</section>"""
        return _pagina_operacao("Agentes de IA",conteudo_html,agentes=agentes,tools=tools,ferramentas=ferramentas,salvo=bool(request.args.get("salvo")),aviso=aviso)

    @app.route("/agentes-ia/<int:agente_id>/status",methods=["POST"])
    @_exigir_login
    def agente_status_app(ctx,ns,agente_id):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        ativo=request.form.get("ativo")=="1"
        with ns["conexao_db"]() as conn:
            conn.execute("UPDATE agentes_ia SET ativo=%s WHERE id=%s AND empresa_id=%s",(ativo,agente_id,ctx["empresa_id"]))
        return redirect(url_for("agentes_ia_app"))

    @app.route("/agentes-ia/<int:agente_id>/ferramenta",methods=["POST"])
    @_exigir_login
    def agente_ferramenta_app(ctx,ns,agente_id):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        permitidas=("consultar_cliente","criar_oportunidade","criar_orcamento","criar_tarefa","abrir_chamado","gerar_pix")
        ferramenta=request.form.get("ferramenta")
        habilitada=request.form.get("habilitada")=="1"
        if ferramenta not in permitidas: return "Ferramenta inválida.",400
        with ns["conexao_db"]() as conn:
            if not conn.execute("SELECT 1 FROM agentes_ia WHERE id=%s AND empresa_id=%s",(agente_id,ctx["empresa_id"])).fetchone():
                return "Agente não encontrado.",404
            conn.execute("""INSERT INTO agentes_ia_ferramentas(empresa_id,agente_id,ferramenta,habilitada,exige_confirmacao)
                VALUES(%s,%s,%s,%s,TRUE)
                ON CONFLICT(empresa_id,agente_id,ferramenta) DO UPDATE SET habilitada=EXCLUDED.habilitada,exige_confirmacao=TRUE""",
                (ctx["empresa_id"],agente_id,ferramenta,habilitada))
        return redirect(url_for("agentes_ia_app"))



    # -------------------------- Governança: fila de aprovações da IA --------------------------
    @app.route("/aprovacoes-ia")
    @_exigir_login
    def aprovacoes_ia_app(ctx,ns):
        with ns["conexao_db"]() as conn:
            linhas=conn.execute("""SELECT x.id,x.acao,x.phone,x.argumentos,x.status,x.criado_em,a.nome
                FROM execucoes_ia x LEFT JOIN agentes_ia a ON a.id=x.agente_id AND a.empresa_id=x.empresa_id
                WHERE x.empresa_id=%s ORDER BY x.criado_em DESC LIMIT 150""",(ctx["empresa_id"],)).fetchall()
        conteudo_html="""<section class="card"><h2>Revisão humana</h2><p class="muted">Ações aprovadas podem executar somente ferramentas permitidas e habilitadas, com argumentos validados. Nesta versão: criar tarefa, consultar cliente, criar oportunidade e abrir chamado.</p>{% for x in linhas %}<div class="item"><div><b>#{{x[0]}} · {{x[1]}}</b><div class="muted">{{x[6] or 'Agente removido'}} · {{x[2] or 'Sem telefone'}} · {{x[5].strftime('%d/%m/%Y %H:%M') if x[5] else ''}}</div><pre style="white-space:pre-wrap;max-width:100%;overflow-wrap:anywhere">{{x[3]}}</pre><span class="muted">Status: {{x[4]}}</span></div>{% if x[4]=='aguardando_aprovacao' %}<div><form method="post" action="{{url_for('decidir_aprovacao_ia_app',execucao_id=x[0])}}"><input type="hidden" name="decisao" value="aprovar"><button style="width:auto">Aprovar</button></form><form method="post" action="{{url_for('decidir_aprovacao_ia_app',execucao_id=x[0])}}"><input type="hidden" name="decisao" value="rejeitar"><button style="width:auto">Rejeitar</button></form></div>{% endif %}{% if x[4]=='aprovada' %}<form method="post" action="{{url_for('executar_aprovacao_ia_app',execucao_id=x[0])}}"><button style="width:auto">Executar ação aprovada</button></form>{% endif %}</div>{% else %}<p class="muted">Nenhuma solicitação de ação registrada.</p>{% endfor %}</section>"""
        return _pagina_operacao("Aprovações da IA",conteudo_html,linhas=linhas)

    @app.route("/aprovacoes-ia/<int:execucao_id>",methods=["POST"])
    @_exigir_login
    def decidir_aprovacao_ia_app(ctx,ns,execucao_id):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        decisao=request.form.get("decisao")
        if decisao not in ("aprovar","rejeitar"): return "Decisão inválida.",400
        novo="aprovada" if decisao=="aprovar" else "rejeitada"
        with ns["conexao_db"]() as conn:
            cur=conn.execute("""UPDATE execucoes_ia SET status=%s,aprovado_por=%s
                WHERE id=%s AND empresa_id=%s AND status='aguardando_aprovacao'""",
                (novo,ctx["usuario_id"],execucao_id,ctx["empresa_id"]))
            if cur.rowcount:
                conn.execute("INSERT INTO auditoria(empresa_id,usuario_id,acao,detalhe) VALUES(%s,%s,%s,%s::jsonb)",
                    (ctx["empresa_id"],ctx["usuario_id"],"ia_acao_"+novo,json.dumps({"execucao_id":execucao_id},ensure_ascii=False)))
        return redirect(url_for("aprovacoes_ia_app"))



    @app.route("/aprovacoes-ia/<int:execucao_id>/executar",methods=["POST"])
    @_exigir_login
    def executar_aprovacao_ia_app(ctx,ns,execucao_id):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        eid=ctx["empresa_id"]
        try:
            with ns["conexao_db"]() as conn:
                registro=conn.execute("""SELECT x.acao,x.argumentos,x.agente_id,x.phone,
                    a.ativo,COALESCE(a.exige_aprovacao,TRUE),f.habilitada,f.exige_confirmacao
                    FROM execucoes_ia x
                    JOIN agentes_ia a ON a.id=x.agente_id AND a.empresa_id=x.empresa_id
                    JOIN agentes_ia_ferramentas f ON f.empresa_id=x.empresa_id
                        AND f.agente_id=x.agente_id AND f.ferramenta=x.acao
                    WHERE x.id=%s AND x.empresa_id=%s AND x.status='aprovada'
                    FOR UPDATE OF x""",(execucao_id,eid)).fetchone()
                if not registro: return "Ação não encontrada, não aprovada ou sem ferramenta habilitada.",409
                acao,args,agente_id,phone,agente_ativo,exige_aprovacao,ferramenta_habilitada,exige_confirmacao=registro
                if not agente_ativo or not ferramenta_habilitada: return "Agente ou ferramenta desativados.",409
                if exige_aprovacao and not exige_confirmacao: return "Configuração de confirmação inconsistente.",409
                if isinstance(args,str): args=json.loads(args or "{}")
                if not isinstance(args,dict): return "Argumentos inválidos.",400
                if acao=="criar_tarefa":
                    titulo=(args.get("titulo") or "").strip()
                    descricao=(args.get("descricao") or "").strip()[:2000] or None
                    prioridade=args.get("prioridade","normal")
                    if not isinstance(titulo,str) or not 2<=len(titulo)<=180 or prioridade not in ("baixa","normal","alta"):
                        return "Argumentos da tarefa inválidos.",400
                    prazo=args.get("prazo") or None
                    if prazo and (not isinstance(prazo,str) or len(prazo)>40): return "Prazo inválido.",400
                    tarefa=conn.execute("""INSERT INTO tarefas(empresa_id,titulo,descricao,prazo,prioridade)
                        VALUES(%s,%s,%s,%s,%s) RETURNING id""",(eid,titulo,descricao,prazo,prioridade)).fetchone()
                    resultado={"tipo":"tarefa","id":tarefa[0],"titulo":titulo}
                elif acao=="consultar_cliente":
                    cliente_id=args.get("cliente_id")
                    telefone=(args.get("telefone") or phone or "").strip()
                    if cliente_id is not None:
                        if not str(cliente_id).isdigit(): return "Identificador de cliente inválido.",400
                        cliente=conn.execute("SELECT id,nome,telefone,email FROM clientes WHERE id=%s AND empresa_id=%s",(int(cliente_id),eid)).fetchone()
                    elif telefone:
                        cliente=conn.execute("SELECT id,nome,telefone,email FROM clientes WHERE empresa_id=%s AND telefone=%s ORDER BY id DESC LIMIT 1",(eid,telefone)).fetchone()
                    else: return "Informe cliente_id ou telefone.",400
                    resultado={"tipo":"cliente","encontrado":bool(cliente)}
                    if cliente: resultado.update({"id":cliente[0],"nome":cliente[1],"telefone":cliente[2],"email":cliente[3]})
                elif acao=="criar_oportunidade":
                    titulo=(args.get("titulo") or "").strip()
                    if not 2<=len(titulo)<=180: return "Título da oportunidade inválido.",400
                    cliente_id=args.get("cliente_id")
                    if cliente_id is not None:
                        if not str(cliente_id).isdigit() or not conn.execute("SELECT 1 FROM clientes WHERE id=%s AND empresa_id=%s",(int(cliente_id),eid)).fetchone():
                            return "Cliente não pertence a esta empresa.",400
                        cliente_id=int(cliente_id)
                    else: cliente_id=None
                    valor=args.get("valor",0)
                    try: valor=float(valor)
                    except (TypeError,ValueError): return "Valor da oportunidade inválido.",400
                    if valor<0 or valor>100000000: return "Valor da oportunidade fora do limite.",400
                    origem=(args.get("origem") or "agente_ia").strip()[:80]
                    op=conn.execute("""INSERT INTO oportunidades(empresa_id,cliente_id,titulo,valor,origem)
                        VALUES(%s,%s,%s,%s,%s) RETURNING id""",(eid,cliente_id,titulo,valor,origem)).fetchone()
                    resultado={"tipo":"oportunidade","id":op[0],"titulo":titulo,"valor":valor}
                elif acao=="abrir_chamado":
                    assunto=(args.get("assunto") or "").strip()
                    descricao=(args.get("descricao") or "").strip()[:3000] or None
                    prioridade=args.get("prioridade","normal")
                    if not 3<=len(assunto)<=180 or prioridade not in ("baixa","normal","alta","urgente"):
                        return "Argumentos do chamado inválidos.",400
                    cliente_id=args.get("cliente_id")
                    if cliente_id is not None:
                        if not str(cliente_id).isdigit() or not conn.execute("SELECT 1 FROM clientes WHERE id=%s AND empresa_id=%s",(int(cliente_id),eid)).fetchone():
                            return "Cliente não pertence a esta empresa.",400
                        cliente_id=int(cliente_id)
                    else: cliente_id=None
                    conn.execute("SELECT pg_advisory_xact_lock(%s)",(int(eid),))
                    prox=conn.execute("SELECT COUNT(*)+1 FROM chamados_suporte WHERE empresa_id=%s",(eid,)).fetchone()[0]
                    numero="CH-"+str(prox).zfill(6)
                    chamado=conn.execute("""INSERT INTO chamados_suporte(empresa_id,cliente_id,numero,assunto,descricao,prioridade)
                        VALUES(%s,%s,%s,%s,%s,%s) RETURNING id""",(eid,cliente_id,numero,assunto,descricao,prioridade)).fetchone()
                    resultado={"tipo":"chamado","id":chamado[0],"numero":numero,"assunto":assunto}
                else:
                    return "Ferramenta ainda não implementada.",400
                conn.execute("""UPDATE execucoes_ia SET status='executada',resultado=%s::jsonb,executado_em=now()
                    WHERE id=%s AND empresa_id=%s AND status='aprovada'""",
                    (json.dumps(resultado,ensure_ascii=False,default=str),execucao_id,eid))
                conn.execute("""INSERT INTO auditoria(empresa_id,usuario_id,acao,detalhe)
                    VALUES(%s,%s,'ia_acao_executada',%s::jsonb)""",
                    (eid,ctx["usuario_id"],json.dumps({"execucao_id":execucao_id,"agente_id":agente_id,"ferramenta":acao,"resultado":resultado},ensure_ascii=False,default=str)))
        except Exception as erro:
            print("EXECUCAO_IA_ERRO",repr(erro),flush=True)
            return "Falha ao executar a ação. Nenhuma confirmação de sucesso foi registrada.",500
        return redirect(url_for("aprovacoes_ia_app",executado=1))


    # -------------------------- CRM: histórico completo do cliente --------------------------
    @app.route("/clientes/<int:cliente_id>/historico",methods=["GET","POST"])
    @_exigir_login
    def cliente_historico_app(ctx,ns,cliente_id):
        eid=ctx["empresa_id"]; aviso=None
        with ns["conexao_db"]() as conn:
            cliente=conn.execute("SELECT id,nome,telefone,email,endereco FROM clientes WHERE id=%s AND empresa_id=%s",(cliente_id,eid)).fetchone()
            if not cliente: return "Cliente não encontrado.",404
            if request.method=="POST":
                if not _pode_escrever(ctx): return "Sem permissão.",403
                tipo=request.form.get("tipo")
                titulo=(request.form.get("titulo") or "").strip()[:180]
                conteudo=(request.form.get("conteudo") or "").strip()[:5000]
                if tipo not in ("nota","ligacao","mensagem","reuniao","email") or len(titulo)<1:
                    aviso="Informe um título e tipo válido."
                else:
                    conn.execute("INSERT INTO atividades_cliente(empresa_id,cliente_id,usuario_id,tipo,titulo,conteudo) VALUES(%s,%s,%s,%s,%s,%s)",
                        (eid,cliente_id,ctx["usuario_id"],tipo,titulo,conteudo or None))
                    return redirect(url_for("cliente_historico_app",cliente_id=cliente_id,salvo=1))
            atividades=conn.execute("""SELECT a.tipo,a.titulo,a.conteudo,a.criado_em,COALESCE(u.nome,u.usuario)
                FROM atividades_cliente a LEFT JOIN usuarios u ON u.id=a.usuario_id
                WHERE a.empresa_id=%s AND a.cliente_id=%s ORDER BY a.criado_em DESC LIMIT 200""",(eid,cliente_id)).fetchall()
            oportunidades=conn.execute("SELECT titulo,valor,status,criado_em FROM oportunidades WHERE empresa_id=%s AND cliente_id=%s ORDER BY criado_em DESC LIMIT 20",(eid,cliente_id)).fetchall()
            ordens=conn.execute("SELECT numero,titulo,status,criado_em FROM ordens_servico WHERE empresa_id=%s AND cliente_id=%s ORDER BY criado_em DESC LIMIT 20",(eid,cliente_id)).fetchall()
        conteudo_html="""<section class="card"><h2>Dados do cliente</h2><b>{{cliente[1]}}</b><p class="muted">{{cliente[2] or 'Sem telefone'}} · {{cliente[3] or 'Sem e-mail'}}</p><p class="muted">{{cliente[4] or 'Sem endereço'}}</p></section>
        <section class="card"><h2>Registrar interação</h2><form method="post"><div class="grid"><label>Tipo<select name="tipo"><option value="nota">Nota</option><option value="ligacao">Ligação</option><option value="mensagem">Mensagem</option><option value="reuniao">Reunião</option><option value="email">E-mail</option></select></label><label>Título *<input name="titulo" required maxlength="180"></label></div><p><label>Detalhes<textarea name="conteudo" maxlength="5000"></textarea></label></p><button>Salvar no histórico</button></form></section>
        <section class="card"><h2>Histórico de interações</h2>{% for a in atividades %}<div class="item"><div><b>{{a[1]}}</b><div class="muted">{{a[0]}} · {{a[4] or 'Sistema'}} · {{a[3].strftime('%d/%m/%Y %H:%M') if a[3] else ''}}</div>{% if a[2] %}<p>{{a[2]}}</p>{% endif %}</div></div>{% else %}<p class="muted">Ainda não há interações registradas.</p>{% endfor %}</section>
        <section class="card"><h2>Oportunidades</h2>{% for o in oportunidades %}<div class="item"><div><b>{{o[0]}}</b><div class="muted">{{o[2]}} · {{o[3].strftime('%d/%m/%Y') if o[3] else ''}}</div></div><b>R$ {{'%.2f'|format(o[1])|replace('.',',')}}</b></div>{% else %}<p class="muted">Sem oportunidades.</p>{% endfor %}</section>
        <section class="card"><h2>Ordens de serviço</h2>{% for o in ordens %}<div class="item"><div><b>{{o[0]}} · {{o[1]}}</b><div class="muted">{{o[2]}} · {{o[3].strftime('%d/%m/%Y') if o[3] else ''}}</div></div></div>{% else %}<p class="muted">Sem ordens de serviço.</p>{% endfor %}</section>"""
        return _pagina_operacao("Histórico do cliente",conteudo_html,cliente=cliente,atividades=atividades,oportunidades=oportunidades,ordens=ordens,salvo=bool(request.args.get("salvo")),aviso=aviso)



    # ------------------------------- Pedidos e itens -------------------------------
    @app.route("/pedidos",methods=["GET","POST"])
    @_exigir_login
    def pedidos_app(ctx,ns):
        eid=ctx["empresa_id"]; aviso=None
        if request.method=="POST":
            if not _pode_escrever(ctx): return "Sem permissão.",403
            try:
                cliente=int(request.form.get("cliente_id") or 0) or None
                produto=int(request.form.get("produto_id") or 0)
                quantidade=float((request.form.get("quantidade") or "1").replace(",","."))
                desconto=float(_decimal_formulario(request.form.get("desconto"), "0"))
                if produto<=0 or quantidade<=0 or quantidade>100000 or desconto<0: raise ValueError()
                with ns["conexao_db"]() as conn:
                    if cliente and not conn.execute("SELECT 1 FROM clientes WHERE id=%s AND empresa_id=%s",(cliente,eid)).fetchone(): raise ValueError()
                    item=conn.execute("SELECT nome,preco FROM produtos_catalogo WHERE id=%s AND empresa_id=%s AND ativo=TRUE",(produto,eid)).fetchone()
                    if not item: raise ValueError()
                    total_bruto=round(float(item[1])*quantidade,2)
                    if desconto>total_bruto: raise ValueError()
                    conn.execute("SELECT pg_advisory_xact_lock(%s)",(int(eid),))
                    prox=conn.execute("SELECT COUNT(*)+1 FROM pedidos WHERE empresa_id=%s",(eid,)).fetchone()[0]
                    numero=f"PED-{prox:06d}"
                    pedido=conn.execute("""INSERT INTO pedidos(empresa_id,cliente_id,numero,subtotal,desconto,total)
                        VALUES(%s,%s,%s,%s,%s,%s) RETURNING id""",
                        (eid,cliente,numero,total_bruto,desconto,total_bruto-desconto)).fetchone()
                    conn.execute("""INSERT INTO itens_pedido(empresa_id,pedido_id,produto_id,descricao,quantidade,valor_unitario,total)
                        VALUES(%s,%s,%s,%s,%s,%s,%s)""",
                        (eid,pedido[0],produto,item[0],quantidade,item[1],total_bruto))
                return redirect(url_for("pedidos_app",salvo=1))
            except ValueError: aviso="Confira cliente, produto, quantidade e desconto."
            except Exception as erro: print("PEDIDO_ERRO",repr(erro),flush=True); aviso="Não foi possível criar o pedido. Verifique a migração."
        with ns["conexao_db"]() as conn:
            clientes=conn.execute("SELECT id,nome FROM clientes WHERE empresa_id=%s ORDER BY nome LIMIT 300",(eid,)).fetchall()
            produtos=conn.execute("SELECT id,nome,preco FROM produtos_catalogo WHERE empresa_id=%s AND ativo=TRUE ORDER BY nome LIMIT 300",(eid,)).fetchall()
            linhas=conn.execute("""SELECT p.id,p.numero,p.status,p.total,p.criado_em,c.nome,
                (SELECT string_agg(i.descricao || ' × ' || i.quantidade::text, ', ') FROM itens_pedido i WHERE i.empresa_id=p.empresa_id AND i.pedido_id=p.id)
                FROM pedidos p LEFT JOIN clientes c ON c.id=p.cliente_id AND c.empresa_id=p.empresa_id
                WHERE p.empresa_id=%s ORDER BY p.criado_em DESC LIMIT 150""",(eid,)).fetchall()
        conteudo_html="""<section class="card"><h2>Novo pedido</h2><form method="post"><div class="grid"><label>Cliente<select name="cliente_id"><option value="">Cliente avulso</option>{% for c in clientes %}<option value="{{c[0]}}">{{c[1]}}</option>{% endfor %}</select></label><label>Produto *<select name="produto_id" required>{% for p in produtos %}<option value="{{p[0]}}">{{p[1]}} · R$ {{'%.2f'|format(p[2])|replace('.',',')}}</option>{% endfor %}</select></label><label>Quantidade<input name="quantidade" type="number" min="0.001" step="0.001" value="1" required></label><label>Desconto (R$)<input name="desconto" inputmode="decimal" value="0,00"></label></div><button>Criar pedido</button></form>{% if not produtos %}<p class="muted">Cadastre produtos no catálogo antes de criar pedidos.</p>{% endif %}</section>
        <section class="card"><h2>Pedidos recentes</h2>{% for p in linhas %}<div class="item"><div><b>{{p[1]}} · {{p[5] or 'Cliente avulso'}}</b><div class="muted">{{p[6] or 'Sem itens'}} · {{p[4].strftime('%d/%m/%Y') if p[4] else ''}}</div><form method="post" action="{{url_for('pedido_status_app',pedido_id=p[0])}}"><select name="status" onchange="this.form.submit()">{% for s,n in [('rascunho','Rascunho'),('aguardando_pagamento','Aguardando pagamento'),('pago','Pago'),('em_preparacao','Em preparação'),('enviado','Enviado'),('concluido','Concluído'),('cancelado','Cancelado')] %}<option value="{{s}}" {{'selected' if p[2]==s}}>{{n}}</option>{% endfor %}</select></form></div><b>R$ {{'%.2f'|format(p[3])|replace('.',',')}}</b></div>{% else %}<p class="muted">Nenhum pedido.</p>{% endfor %}</section>"""
        return _pagina_operacao("Pedidos",conteudo_html,clientes=clientes,produtos=produtos,linhas=linhas,salvo=bool(request.args.get("salvo")),aviso=aviso)

    @app.route("/pedidos/<int:pedido_id>/status",methods=["POST"])
    @_exigir_login
    def pedido_status_app(ctx,ns,pedido_id):
        if not _pode_escrever(ctx): return "Sem permissão.",403
        status=request.form.get("status")
        if status not in ("rascunho","aguardando_pagamento","pago","em_preparacao","enviado","concluido","cancelado"): return "Status inválido.",400
        with ns["conexao_db"]() as conn:
            conn.execute("UPDATE pedidos SET status=%s WHERE id=%s AND empresa_id=%s",(status,pedido_id,ctx["empresa_id"]))
        return redirect(url_for("pedidos_app"))



    # ----------------------- Preferências e consentimentos de contato -----------------------
    @app.route("/consentimentos",methods=["GET","POST"])
    @_exigir_login
    def consentimentos_app(ctx,ns):
        eid=ctx["empresa_id"]; aviso=None
        if request.method=="POST":
            if not _pode_escrever(ctx): return "Sem permissão.",403
            phone="".join(ch for ch in (request.form.get("phone") or "") if ch.isdigit())
            finalidade=request.form.get("finalidade")
            permitido=request.form.get("permitido")=="1"
            origem=(request.form.get("origem") or "painel").strip()[:120]
            if len(phone)<10 or finalidade not in ("atendimento","marketing","notificacoes"):
                aviso="Informe telefone válido e finalidade."
            else:
                with ns["conexao_db"]() as conn:
                    conn.execute("""INSERT INTO consentimentos_contato(empresa_id,phone,finalidade,permitido,origem)
                        VALUES(%s,%s,%s,%s,%s)
                        ON CONFLICT(empresa_id,phone,finalidade) DO UPDATE SET
                        permitido=EXCLUDED.permitido,origem=EXCLUDED.origem,registrado_em=now()""",
                        (eid,phone,finalidade,permitido,origem))
                return redirect(url_for("consentimentos_app",salvo=1))
        with ns["conexao_db"]() as conn:
            linhas=conn.execute("""SELECT cc.phone,cc.finalidade,cc.permitido,cc.origem,cc.registrado_em,c.nome
                FROM consentimentos_contato cc LEFT JOIN clientes c
                ON c.empresa_id=cc.empresa_id AND c.telefone=cc.phone
                WHERE cc.empresa_id=%s ORDER BY cc.registrado_em DESC LIMIT 300""",(eid,)).fetchall()
        conteudo_html="""<section class="card"><h2>Registrar preferência</h2><p class="muted">Guarde a origem e a finalidade. O contato pode revogar a autorização posteriormente.</p><form method="post"><div class="grid"><label>Telefone *</label><input name="phone" required inputmode="numeric" placeholder="DDD + número"><label>Finalidade<select name="finalidade"><option value="atendimento">Atendimento</option><option value="marketing">Marketing</option><option value="notificacoes">Notificações</option></select></label><label>Preferência<select name="permitido"><option value="1">Autorizou</option><option value="0">Não autorizou / revogou</option></select></label><label>Origem<input name="origem" value="painel" maxlength="120"></label></div><button>Salvar preferência</button></form></section>
        <section class="card"><h2>Registro de consentimentos</h2>{% for c in linhas %}<div class="item"><div><b>{{c[5] or c[0]}}</b><div class="muted">{{c[1]}} · {{c[3] or 'Origem não informada'}} · {{c[4].strftime('%d/%m/%Y %H:%M') if c[4] else ''}}</div></div><span class="pilula {{'ok' if c[2] else 'av'}}">{{'Autorizado' if c[2] else 'Revogado / não autorizado'}}</span></div>{% else %}<p class="muted">Nenhum registro ainda.</p>{% endfor %}</section>"""
        return _pagina_operacao("Consentimentos e preferências",conteudo_html,linhas=linhas,salvo=bool(request.args.get("salvo")),aviso=aviso)



    # ------------------------- Orçamentos detalhados e impressão -------------------------
    @app.route("/orcamentos/<string:numero>",methods=["GET","POST"])
    @_exigir_login
    def orcamento_detalhe_app(ctx,ns,numero):
        eid=ctx["empresa_id"]; aviso=None
        with ns["conexao_db"]() as conn:
            orc=conn.execute("""SELECT o.id,o.numero,o.titulo,o.descricao,o.status,o.subtotal,o.desconto,o.total,o.validade,
                c.nome,c.telefone,c.email,c.endereco
                FROM orcamentos o LEFT JOIN clientes c ON c.id=o.cliente_id AND c.empresa_id=o.empresa_id
                WHERE o.empresa_id=%s AND o.numero=%s""",(eid,numero)).fetchone()
            if not orc: return "Orçamento não encontrado.",404
            if request.method=="POST":
                if not _pode_escrever(ctx): return "Sem permissão.",403
                descricao=(request.form.get("descricao") or "").strip()[:500]
                try:
                    quantidade=float((request.form.get("quantidade") or "1").replace(",","."))
                    valor=_decimal_formulario(request.form.get("valor_unitario"), "0")
                    servico=int(request.form.get("servico_id") or 0) or None
                    if len(descricao)<2 or quantidade<=0 or quantidade>10000 or valor<0: raise ValueError()
                    if servico and not conn.execute("SELECT 1 FROM servicos_empresa WHERE id=%s AND empresa_id=%s AND ativo=TRUE",(servico,eid)).fetchone(): raise ValueError()
                    total_item=(Decimal(str(quantidade))*valor).quantize(Decimal("0.01"))
                    subtotal_atual=Decimal(str(conn.execute("SELECT COALESCE(SUM(total),0) FROM orcamento_itens WHERE empresa_id=%s AND orcamento_id=%s",(eid,orc[0])).fetchone()[0] or 0))
                    novo_subtotal=subtotal_atual+total_item
                    desconto_atual=Decimal(str(orc[6] or 0))
                    if novo_subtotal < desconto_atual: raise ValueError()
                    conn.execute("""INSERT INTO orcamento_itens(empresa_id,orcamento_id,servico_id,descricao,quantidade,valor_unitario,total)
                        VALUES(%s,%s,%s,%s,%s,%s,%s)""",(eid,orc[0],servico,descricao,quantidade,valor,total_item))
                    conn.execute("""UPDATE orcamentos SET subtotal=%s,total=%s-desconto,
                        atualizado_em=now() WHERE id=%s AND empresa_id=%s""",(novo_subtotal,novo_subtotal,orc[0],eid))
                    return redirect(url_for("orcamento_detalhe_app",numero=numero,salvo=1))
                except ValueError: aviso="Confira descrição, quantidade, valor e serviço."
                except Exception as erro: print("ORCAMENTO_ITEM_ERRO",repr(erro),flush=True); aviso="Não foi possível adicionar o item."
            itens=conn.execute("SELECT id,descricao,quantidade,valor_unitario,total FROM orcamento_itens WHERE empresa_id=%s AND orcamento_id=%s ORDER BY id",(eid,orc[0])).fetchall()
            servicos=conn.execute("SELECT id,nome,preco_base FROM servicos_empresa WHERE empresa_id=%s AND ativo=TRUE ORDER BY nome LIMIT 200",(eid,)).fetchall()
        corpo="""<section class="card"><h2>{{orc[1]}} · {{orc[2]}}</h2><p class="muted">{{orc[9] or 'Cliente não informado'}} · {{orc[10] or ''}} · {{orc[11] or ''}}</p><p>{{orc[3] or ''}}</p><p class="muted">{{orc[12] or ''}}</p><span class="muted">Status: {{orc[4]}}</span></section>
        <section class="card"><h2>Adicionar item</h2><form method="post"><div class="grid"><label>Serviço cadastrado<select name="servico_id"><option value="">Item manual</option>{% for s in servicos %}<option value="{{s[0]}}">{{s[1]}}{% if s[2] is not none %} · R$ {{'%.2f'|format(s[2])|replace('.',',')}}{% endif %}</option>{% endfor %}</select></label><label>Descrição *</label><input name="descricao" required maxlength="500"><label>Quantidade<input name="quantidade" value="1" inputmode="decimal"></label><label>Valor unitário (R$)<input name="valor_unitario" value="0,00" inputmode="decimal"></label></div><button>Adicionar item</button></form></section>
        <section class="card"><h2>Itens do orçamento</h2>{% for i in itens %}<div class="item"><div><b>{{i[1]}}</b><div class="muted">{{i[2]}} × R$ {{'%.2f'|format(i[3])|replace('.',',')}}</div></div><b>R$ {{'%.2f'|format(i[4])|replace('.',',')}}</b></div>{% else %}<p class="muted">Adicione os itens que compõem a proposta.</p>{% endfor %}<div class="item"><b>Subtotal</b><b>R$ {{'%.2f'|format(orc[5])|replace('.',',')}}</b></div><div class="item"><b>Desconto</b><b>R$ {{'%.2f'|format(orc[6])|replace('.',',')}}</b></div><div class="item"><b>Total</b><b>R$ {{'%.2f'|format(orc[7])|replace('.',',')}}</b></div></section><button type="button" onclick="window.print()">Imprimir / Salvar PDF</button><style>@media print{.navinf,form,button{display:none!important}body{background:white!important;color:black!important}.card{break-inside:avoid;border:1px solid #bbb!important}}</style>"""
        return _pagina_operacao("Orçamento detalhado",corpo,orc=orc,itens=itens,servicos=servicos,aviso=aviso,salvo=bool(request.args.get("salvo")))



_gancho_instalado = False


def instalar_gancho():
    """Faz o Flask registrar estas rotas automaticamente quando o app.py criar o app."""
    global _gancho_instalado
    if _gancho_instalado:
        return
    _gancho_instalado = True
    original = Flask.__init__

    def novo_init(self, *args, **kwargs):
        original(self, *args, **kwargs)
        if not getattr(self, "_visual_app_ok", False):
            self._visual_app_ok = True
            try:
                registrar(self)
            except Exception as erro:  # nunca derruba o sistema por causa do visual
                print("VISUAL_APP_ERRO", repr(erro), flush=True)

    Flask.__init__ = novo_init
