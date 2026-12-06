# -*- coding: utf-8 -*-
"""Visual novo do aplicativo: menu inferior, início, Meu negócio, Vendas, Ajustes e os módulos
(Produtos, Agenda, Turmas, Ingressos, Personalidade da IA).
As telas dos módulos são PRÉVIAS com dados de exemplo; elas serão ligadas uma a uma."""

# ---------------------------------------------------------------------------
# Ramos: o que a pessoa escolhe (palavra-chave ampla) e o módulo que cada um liga.
# ---------------------------------------------------------------------------
RAMOS = [
    ("vendas", "Vendas e delivery", "Pizzaria, hamburgueria, churrasco, loja, doces, qualquer produto", "produtos"),
    ("agenda", "Agenda e serviços", "Clínica, podologia, salão, barbearia", "agenda"),
    ("aulas", "Aulas e mensalidades", "Escola de dança, academia, cursos", "turmas"),
    ("eventos", "Eventos e ingressos", "Shows, festas, palestras", "ingressos"),
    ("geral", "Atendimento geral", "Qualquer outro negócio", ""),
]
MODULOS = {
    "produtos": ("Produtos", "Itens, categorias e valores. A IA soma o pedido e envia o link de pagamento."),
    "agenda": ("Agenda", "Serviços, profissionais e horários, com agendamento pelo WhatsApp."),
    "turmas": ("Turmas", "Turmas, alunos e mensalidades, com cobrança automática."),
    "ingressos": ("Ingressos", "Eventos, lotes e lista de quem pagou (nome e CPF)."),
    "oportunidades": ("Pipeline comercial", "Negócios, clientes, valores previstos e acompanhamento."),
    "projetos": ("Projetos", "Projetos, clientes, prazos e execução."),
    "chamados": ("Suporte", "Chamados, prioridades, atendimento e SLA."),
    "conhecimento": ("Base de conhecimento", "Fontes e respostas para orientar a IA da empresa."),
    "automacoes": ("Automações", "Cadastro e controle de fluxos de atendimento e negócio."),
    "respostas": ("Respostas rápidas", "Biblioteca de mensagens padronizadas para a equipe."),
    "equipe": ("Caixa da equipe", "Atribuição e acompanhamento de conversas por atendente."),
    "campanhas": ("Campanhas", "Comunicação com contatos que autorizaram receber marketing."),
    "agentes": ("Agentes de IA", "Perfis de atendimento e ferramentas com aprovação obrigatória."),
    "aprovacoes": ("Aprovações da IA", "Revisão humana e trilha de auditoria das ações propostas."),
    "pedidos": ("Pedidos", "Itens, valores, descontos e acompanhamento do pedido."),
    "consentimentos": ("Consentimentos", "Preferências, autorizações e revogações de contato."),
}

# ---------------------------------------------------------------------------
# CSS e menu inferior (injetados em TODAS as telas do painel)
# ---------------------------------------------------------------------------
CSS_NAV = r"""
.navinf { position: fixed; left: 0; right: 0; bottom: 0; z-index: 30; display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); background: var(--card); border-top: 1px solid var(--borda); padding: 6px 2px calc(6px + env(safe-area-inset-bottom, 0px)); }
.navinf a { display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 4px 0; font-size: 11px; color: var(--txt2); }
.navinf a svg { width: 24px; height: 24px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.navinf a.ativo { color: var(--verde); font-weight: 600; }
body { padding-bottom: calc(66px + env(safe-area-inset-bottom, 0px)); }
.app { height: calc(100vh - 66px - env(safe-area-inset-bottom, 0px)) !important; height: calc(100dvh - 66px - env(safe-area-inset-bottom, 0px)) !important; }
@media (max-width: 800px) {
  .app[data-chat="1"] { height: 100vh !important; height: 100dvh !important; }
  .app[data-chat="1"] ~ .navinf { display: none; }
  body:has(.app[data-chat="1"]) { padding-bottom: 0; }
}
@media (min-width: 900px) {
  .navinf { top: 0; bottom: 0; right: auto; width: 88px; grid-template-columns: 1fr; grid-auto-rows: min-content; align-content: start; gap: 6px; padding: 16px 4px; border-top: 0; border-right: 1px solid var(--borda); }
  body { padding-bottom: 0; padding-left: 88px; }
  .app { height: 100vh !important; height: 100dvh !important; }
}
"""

NAV_HTML = r"""
<nav class="navinf" aria-label="Menu principal">
  <a href="{{ url_for('index') }}" class="{{ 'ativo' if aba_ativa == 'inicio' else '' }}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/></svg>Início</a>
  <a href="{{ url_for('chat_painel') }}" class="{{ 'ativo' if aba_ativa == 'conversas' else '' }}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>Conversas</a>
  <a href="{{ url_for('vendas_app') }}" class="{{ 'ativo' if aba_ativa == 'vendas' else '' }}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6"/></svg>Vendas</a>
  <a href="{{ url_for('negocio_app') }}" class="{{ 'ativo' if aba_ativa == 'negocio' else '' }}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9l1-5h14l1 5"/><path d="M4 9a2.5 2.5 0 0 0 5 0 2.5 2.5 0 0 0 6 0 2.5 2.5 0 0 0 5 0"/><path d="M5 12v8h14v-8"/></svg>Meu negócio</a>
  <a href="{{ url_for('ajustes_app') }}" class="{{ 'ativo' if aba_ativa == 'ajustes' else '' }}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/></svg>Ajustes</a>
</nav>
"""

PWA_HEAD = r"""
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" type="image/png" href="/icone-192.png">
<link rel="apple-touch-icon" href="/icone-192.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
"""

PWA_SCRIPT = r"""
<script>
if ("serviceWorker" in navigator) { window.addEventListener("load", function () { navigator.serviceWorker.register("/sw.js").catch(function () {}); }); }
</script>
"""


def injetar_navegacao(tpl):
    """Coloca o menu inferior, o CSS dele e os itens de aplicativo instalável em uma tela."""
    tpl = tpl.replace("</style>", CSS_NAV + "</style>", 1)
    tpl = tpl.replace("</head>", PWA_HEAD + "</head>", 1)
    tpl = tpl.replace("</body>", NAV_HTML + PWA_SCRIPT + "</body>", 1)
    return tpl


# ---------------------------------------------------------------------------
# CSS das telas novas
# ---------------------------------------------------------------------------
CSS_PAGINAS = r"""
:root { --verde:#0F6E56; --verde-esc:#085041; --bg:#f0f2f5; --card:#ffffff; --txt:#111b21; --txt2:#54656f; --borda:#e1e5e8; --campo:#f0f2f5; --ok-bg:#dcfce7; --ok-txt:#166534; --av-bg:#fef3c7; --av-txt:#92400e; --perigo:#dc2626; }
@media (prefers-color-scheme: dark) {
  :root { --bg:#0b141a; --card:#111b21; --txt:#e9edef; --txt2:#8696a0; --borda:#222d34; --campo:#202c33; --ok-bg:#064e3b; --ok-txt:#a7f3d0; --av-bg:#422006; --av-txt:#fde68a; }
}
* { box-sizing: border-box; }
html, body { margin: 0; }
body { font-family: -apple-system, "Segoe UI", Roboto, Arial, sans-serif; background: var(--bg); color: var(--txt); font-size: 15px; }
a { color: inherit; text-decoration: none; }
button, input, select, textarea { font: inherit; color: inherit; }
.pagina { max-width: 720px; margin: 0 auto; }
.topo2 { background: var(--verde); color: #fff; padding: 14px 16px; display: flex; align-items: center; gap: 12px; padding-top: calc(14px + env(safe-area-inset-top, 0px)); }
.topo2 h1 { margin: 0; font-size: 18px; font-weight: 600; flex: 1; }
.topo2 .sub { font-size: 12px; opacity: .85; font-weight: 400; display: block; }
.topo2 .voltar { font-size: 22px; line-height: 1; padding: 0 4px; }
.conteudo { padding: 14px; display: flex; flex-direction: column; gap: 14px; }
.cartao { background: var(--card); border: 1px solid var(--borda); border-radius: 14px; padding: 14px 16px; }
.cartao h2 { margin: 0 0 10px; font-size: 15px; font-weight: 600; }
.mut { color: var(--txt2); font-size: 13px; }
.grade2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
.metrica { background: var(--card); border: 1px solid var(--borda); border-radius: 14px; padding: 12px 14px; }
.metrica small { display: block; color: var(--txt2); font-size: 12px; }
.metrica b { font-size: 22px; font-weight: 600; }
.linha { display: flex; align-items: center; gap: 12px; padding: 11px 0; border-top: 1px solid var(--borda); }
.linha:first-child { border-top: 0; }
.linha .meio { flex: 1; min-width: 0; }
.linha .meio small { display: block; color: var(--txt2); font-size: 12px; }
.linha .dir { font-weight: 600; font-size: 14px; white-space: nowrap; }
.barra { height: 6px; background: var(--campo); border-radius: 3px; margin: 4px 0 8px; overflow: hidden; }
.barra i { display: block; height: 6px; background: var(--verde); border-radius: 3px; }
.passo .marca { width: 22px; height: 22px; border-radius: 50%; border: 2px solid var(--borda); flex: none; display: flex; align-items: center; justify-content: center; font-size: 13px; }
.passo.feito .marca { background: var(--verde); border-color: var(--verde); color: #fff; }
.pilula { display: inline-block; border-radius: 12px; padding: 3px 10px; font-size: 12px; font-weight: 600; }
.pilula.verde { background: var(--verde); color: #fff; }
.pilula.ok { background: var(--ok-bg); color: var(--ok-txt); }
.pilula.av { background: var(--av-bg); color: var(--av-txt); }
.pilula.cinza { background: var(--campo); color: var(--txt2); }
.atalhos { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
.atalho { background: var(--card); border: 1px solid var(--borda); border-radius: 14px; padding: 14px; display: flex; flex-direction: column; gap: 4px; }
.atalho b { font-size: 14px; }
.atalho small { color: var(--txt2); font-size: 12px; line-height: 1.35; }
.atalho:active { border-color: var(--verde); }
.previa { background: var(--av-bg); color: var(--av-txt); border-radius: 12px; padding: 10px 14px; font-size: 13px; }
.btn { display: block; width: 100%; text-align: center; padding: 12px; border-radius: 10px; border: 1px solid var(--borda); background: var(--campo); font-weight: 600; font-size: 15px; cursor: pointer; }
.btn.prim { background: var(--verde); border-color: var(--verde); color: #fff; }
.btn.peq { display: inline-block; width: auto; padding: 8px 14px; font-size: 13px; }
.campo label { display: block; font-size: 12px; color: var(--txt2); margin: 0 0 5px; }
.campo input, .campo textarea, .campo select { width: 100%; padding: 11px 12px; border: 1px solid var(--borda); background: var(--campo); border-radius: 10px; font-size: 16px; }
.campo textarea { min-height: 84px; resize: vertical; }
.chips { display: flex; flex-wrap: wrap; gap: 6px; }
.chip { border: 0; background: var(--campo); border-radius: 16px; padding: 7px 13px; font-size: 13px; cursor: pointer; }
.chip.sel { background: var(--verde); color: #fff; }
.seg { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; }
.seg button { border: 1px solid var(--borda); background: var(--card); border-radius: 8px; padding: 9px 4px; font-size: 13px; cursor: pointer; }
.seg button.sel { border: 2px solid var(--verde); padding: 8px 3px; font-weight: 600; }
.chave { display: flex; align-items: center; justify-content: space-between; gap: 10px; background: var(--campo); border-radius: 10px; padding: 10px 12px; }
.bolha { max-width: 86%; border-radius: 12px; padding: 8px 12px; font-size: 14px; line-height: 1.4; }
.bolha.in { align-self: flex-start; background: var(--campo); }
.bolha.out { align-self: flex-end; background: var(--ok-bg); color: var(--txt); }
.conversa-ex { display: flex; flex-direction: column; gap: 8px; }
.aviso { position: fixed; left: 50%; transform: translateX(-50%); bottom: calc(84px + env(safe-area-inset-bottom, 0px)); background: #111b21; color: #fff; padding: 9px 16px; border-radius: 18px; font-size: 14px; z-index: 50; max-width: 90%; text-align: center; }
.aviso[hidden] { display: none; }
[hidden] { display: none !important; }
.grade-horas { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 6px; }
.grade-horas span { text-align: center; border: 1px solid var(--borda); border-radius: 8px; padding: 8px 0; font-size: 13px; }
.grade-horas span.ocup { background: var(--campo); color: var(--txt2); text-decoration: line-through; }
"""

JS_PAGINAS = r"""
<script>
(function () {
  var aviso = document.getElementById("aviso"), t;
  function avisar(m) { aviso.textContent = m; aviso.hidden = false; clearTimeout(t); t = setTimeout(function () { aviso.hidden = true; }, 2600); }
  document.querySelectorAll("[data-breve]").forEach(function (el) {
    el.addEventListener("click", function (e) { e.preventDefault(); avisar("Em breve: vamos ligar esta função na próxima etapa."); });
  });
  document.querySelectorAll("[data-grupo]").forEach(function (g) {
    g.addEventListener("click", function (e) {
      var b = e.target.closest("[data-sel]"); if (!b) return;
      g.querySelectorAll("[data-sel]").forEach(function (x) { x.classList.toggle("sel", x === b); });
    });
  });
  var tg = document.getElementById("avancado-toggle"), caixa = document.getElementById("avancado-caixa");
  if (tg && caixa) tg.addEventListener("change", function () { caixa.hidden = !tg.checked; });
})();
</script>
"""

SHELL = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0F6E56">
<meta name="csrf-token" content="{{ csrf_token() }}">
<title>__TITULO__ - {{ empresa_nome }}</title>
<style>
""" + CSS_PAGINAS + r"""
</style>
</head>
<body>
<div class="pagina">
  <header class="topo2">__VOLTAR__<h1>__CABECALHO__</h1></header>
  <main class="conteudo">
__CORPO__
  </main>
</div>
<div class="aviso" id="aviso" hidden></div>
""" + JS_PAGINAS + r"""
</body>
</html>
"""


def _pagina(titulo, corpo, voltar=None, cabecalho=None):
    v = ""
    if voltar:
        v = '<a class="voltar" href="{{ url_for(\'%s\') }}" aria-label="Voltar">←</a>' % voltar
    t = (SHELL.replace("__TITULO__", titulo)
              .replace("__CABECALHO__", cabecalho or titulo)
              .replace("__VOLTAR__", v)
              .replace("__CORPO__", corpo))
    return injetar_navegacao(t)


# ---------------------------------------------------------------------------
# INÍCIO
# ---------------------------------------------------------------------------
HOME_TEMPLATE = _pagina("Início", r"""
    <div class="grade2">
      <div class="metrica"><small>Conversas hoje</small><b>{{ home.conversas_hoje }}</b></div>
      <div class="metrica"><small>Vendas hoje</small><b>R$ {{ home.vendas_hoje_txt }}</b></div>
    </div>

    {% if home.passos_feitos < home.passos|length %}
    <div class="cartao">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <h2 style="margin:0">Primeiros passos</h2><span class="mut">{{ home.passos_feitos }} de {{ home.passos|length }}</span>
      </div>
      <div class="barra"><i style="width: {{ (home.passos_feitos * 100 / home.passos|length)|round|int }}%"></i></div>
      {% for p in home.passos %}
      <a class="linha passo {{ 'feito' if p.feito else '' }}" href="{{ p.href }}">
        <span class="marca">{{ '✓' if p.feito else '' }}</span>
        <span class="meio">{{ p.titulo }}{% if p.breve %} <span class="pilula cinza">Em breve</span>{% endif %}</span>
        {% if p.proximo %}<span class="pilula verde">Agora</span>{% endif %}
      </a>
      {% endfor %}
    </div>
    {% endif %}

    <div class="atalhos">
      <a class="atalho" href="{{ url_for('cobrancas') }}"><b>Nova cobrança</b><small>Enviar Pix pelo WhatsApp</small></a>
      <a class="atalho" href="{{ url_for('personalidade_app') }}"><b>Personalidade da IA</b><small>Como a IA conversa</small></a>
      <a class="atalho" href="{{ url_for('chat_painel') }}"><b>Conversas</b><small>Atender clientes</small></a>
      <a class="atalho" href="{{ url_for('ajustes_app') }}"><b>Conectar contas</b><small>WhatsApp e pagamentos</small></a>
    </div>

    <div class="cartao">
      <h2>Últimas conversas</h2>
      {% for c in home.ultimas %}
      <a class="linha" href="{{ url_for('chat_painel', phone=c.phone) }}">
        <span class="meio"><b>{{ c.nome or c.phone }}</b><small>{{ c.message[:60] }}</small></span>
        {% if c.nao_lidas %}<span class="pilula verde">{{ c.nao_lidas }}</span>{% endif %}
      </a>
      {% else %}
      <div class="mut">Nenhuma conversa ainda. Quando um cliente escrever no WhatsApp, ela aparece aqui.</div>
      {% endfor %}
    </div>
""", cabecalho="{{ empresa_nome }}")

# ---------------------------------------------------------------------------
# MEU NEGÓCIO (central)
# ---------------------------------------------------------------------------
NEGOCIO_TEMPLATE = _pagina("Meu negócio", r"""
    <div class="cartao">
      <div class="mut">Seu ramo</div>
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-top:4px;">
        <div><b style="font-size:17px">{{ negocio.ramo_nome }}</b><div class="mut">{{ negocio.ramo_desc }}</div></div>
        <a class="btn peq" href="{{ url_for('personalidade_app') }}">Mudar</a>
      </div>
    </div>

    <div class="atalhos">
      <a class="atalho" href="{{ url_for('personalidade_app') }}" style="grid-column: 1 / -1;"><b>Personalidade da IA</b><small>Nome, jeito de falar, horário e regras do seu negócio.</small></a>
    </div>

    {% if negocio.modulo_principal %}
    <div class="mut" style="margin:2px 2px -6px">Do seu ramo</div>
    <div class="atalhos">
      <a class="atalho" href="{{ url_for(negocio.modulo_principal.rota) }}" style="grid-column: 1 / -1;"><b>{{ negocio.modulo_principal.nome }} <span class="pilula cinza">Prévia</span></b><small>{{ negocio.modulo_principal.desc }}</small></a>
    </div>
    {% endif %}

    <div class="mut" style="margin:2px 2px -6px">Outros módulos</div>
    <div class="atalhos">
      {% for m in negocio.outros %}
      <a class="atalho" href="{{ url_for(m.rota) }}"><b>{{ m.nome }}</b><small>{{ m.desc }}</small></a>
      {% endfor %}
    </div>
    <div class="mut" style="margin:8px 2px -6px">Relacionamento e catálogo</div>
    <div class="atalhos">
      <a class="atalho" href="{{ url_for('clientes_app') }}"><b>Clientes</b><small>Cadastro e histórico da base de clientes.</small></a>
      <a class="atalho" href="{{ url_for('servicos_empresa_app') }}"><b>Serviços</b><small>Catálogo, categorias e preços de referência.</small></a>
    </div>
    <div class="mut" style="margin:8px 2px -6px">Gestão da operação</div>
    <div class="atalhos">
      <a class="atalho" href="{{ url_for('orcamentos_app') }}"><b>Orçamentos</b><small>Monte propostas e acompanhe valores.</small></a>
      <a class="atalho" href="{{ url_for('ordens_servico_app') }}"><b>Ordens de serviço</b><small>Organize serviços abertos e execução.</small></a>
      <a class="atalho" href="{{ url_for('agenda_operacional_app') }}"><b>Agenda</b><small>Compromissos e visitas técnicas.</small></a>
      <a class="atalho" href="{{ url_for('tarefas_app') }}"><b>Tarefas</b><small>Prazos, prioridades e andamento.</small></a>
    </div>
    <div class="mut">Você pode usar qualquer módulo, mesmo fora do seu ramo. Eles são ligados um a um, começando pelos mais pedidos.</div>
""")

# ---------------------------------------------------------------------------
# PERSONALIDADE DA IA (prévia: o formulário ainda não grava)
# ---------------------------------------------------------------------------
PERSONALIDADE_TEMPLATE = _pagina("Personalidade da IA", r"""
    <div class="previa">Prévia: os campos já estão aqui, mas ainda não gravam. Vamos ligar o salvamento na próxima etapa.</div>

    <div class="cartao campo">
      <label>Ramo do negócio</label>
      <div class="chips" data-grupo>
        {% for r in ramos %}<button type="button" class="chip {{ 'sel' if r[0] == ramo_atual else '' }}" data-sel>{{ r[1] }}</button>{% endfor %}
      </div>
      <div class="mut" style="margin-top:8px">Ao escolher, a IA já vem com um modelo pronto para o ramo. Exemplos: pizzaria, hamburgueria, churrasco, loja (Vendas e delivery); clínica, podologia, salão (Agenda e serviços).</div>
    </div>

    <div class="cartao campo" style="display:flex;flex-direction:column;gap:14px">
      <div><label>Nome do atendente</label><input type="text" value="" placeholder="Ex.: Zé da Pizzaria"></div>
      <div>
        <label>Jeito de falar</label>
        <div class="seg" data-grupo>
          <button type="button" class="sel" data-sel>Amigável</button><button type="button" data-sel>Formal</button><button type="button" data-sel>Direto</button>
        </div>
      </div>
      <div class="grade2">
        <div><label>Horário de atendimento</label><input type="text" placeholder="Ex.: 18h às 23h"></div>
        <div><label>Entrega / endereço</label><input type="text" placeholder="Ex.: entrega R$ 6"></div>
      </div>
      <div><label>Regras do seu negócio</label><textarea placeholder="Ex.: Pedido mínimo R$ 30. Não fazemos troca de sabor depois de pronto."></textarea></div>
    </div>

    <div class="cartao campo">
      <div class="chave">
        <div><b style="font-size:14px">Modo avançado</b><div class="mut">Editar o texto completo da IA</div></div>
        <input type="checkbox" id="avancado-toggle" style="width:auto">
      </div>
      <div id="avancado-caixa" hidden style="margin-top:10px">
        <label>Instruções completas</label>
        <textarea style="min-height:180px" placeholder="Aqui ficará o texto completo que orienta a IA. Mudanças aqui valem no lugar do modelo do ramo."></textarea>
      </div>
    </div>

    <div class="grade2">
      <a class="btn" href="#" data-breve>Testar conversa</a>
      <a class="btn prim" href="#" data-breve>Salvar</a>
    </div>
""", voltar="negocio_app")

# ---------------------------------------------------------------------------
# PRODUTOS (vendas e delivery)
# ---------------------------------------------------------------------------
PRODUTOS_TEMPLATE = _pagina("Produtos", r"""
    <div class="previa">Prévia com dados de exemplo. Em breve você cadastra os seus itens aqui e a IA passa a usá-los nos pedidos.</div>

    <div class="cartao">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
        <h2 style="margin:0">Itens e valores</h2><a class="btn prim peq" href="#" data-breve>+ Novo item</a>
      </div>
      <div class="chips" data-grupo style="margin-bottom:6px">
        <button type="button" class="chip sel" data-sel>Pizzas</button><button type="button" class="chip" data-sel>Lanches</button><button type="button" class="chip" data-sel>Bebidas</button><button type="button" class="chip" data-sel>+ Categoria</button>
      </div>
      <div class="linha"><span class="meio"><b>Pizza calabresa</b><small>Grande, 8 fatias</small></span><span class="dir">R$ 42,00</span></div>
      <div class="linha"><span class="meio"><b>Pizza quatro queijos</b><small>Grande, 8 fatias</small></span><span class="dir">R$ 48,00</span></div>
      <div class="linha"><span class="meio"><b>Refrigerante 2 litros</b><small>Em falta hoje</small></span><span class="dir"><span class="pilula av">Pausado</span> R$ 14,00</span></div>
    </div>

    <div class="cartao">
      <h2>Como o cliente vê no WhatsApp</h2>
      <div class="conversa-ex">
        <div class="bolha in">Quero 2 calabresa e 1 quatro queijos</div>
        <div class="bolha out">Fechado! 2 x calabresa (R$ 84,00) + 1 x quatro queijos (R$ 48,00).<br>Entrega: R$ 6,00<br><b>Total: R$ 138,00</b><br><span class="pilula verde" style="margin-top:6px">Pagar com Pix ou cartão</span></div>
      </div>
      <div class="mut" style="margin-top:10px">A conta é feita pelo sistema, nunca pela IA, para o valor sair sempre certo.</div>
    </div>
""", voltar="negocio_app")

# ---------------------------------------------------------------------------
# AGENDA (clínica, podologia, salão)
# ---------------------------------------------------------------------------
AGENDA_TEMPLATE = _pagina("Agenda", r"""
    <div class="previa">Prévia com dados de exemplo. Em breve a IA agenda os horários direto no WhatsApp, sem conflito.</div>

    <div class="cartao">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
        <h2 style="margin:0">Serviços</h2><a class="btn prim peq" href="#" data-breve>+ Novo serviço</a>
      </div>
      <div class="linha"><span class="meio"><b>Consulta de podologia</b><small>40 minutos</small></span><span class="dir">R$ 90,00</span></div>
      <div class="linha"><span class="meio"><b>Retorno</b><small>20 minutos</small></span><span class="dir">R$ 50,00</span></div>
    </div>

    <div class="cartao">
      <h2>Horários de quinta-feira</h2>
      <div class="grade-horas">
        <span>08:00</span><span class="ocup">08:40</span><span>09:20</span><span class="ocup">10:00</span>
        <span>10:40</span><span>14:00</span><span class="ocup">14:40</span><span>15:20</span>
      </div>
      <div class="mut" style="margin-top:10px">Riscados: já agendados. A IA só oferece horários livres.</div>
    </div>

    <div class="cartao">
      <h2>Agendamentos de hoje</h2>
      <div class="linha"><span class="meio"><b>Maria Souza</b><small>Consulta de podologia</small></span><span class="dir">08:40</span></div>
      <div class="linha"><span class="meio"><b>João Lima</b><small>Retorno</small></span><span class="dir">10:00</span></div>
    </div>
""", voltar="negocio_app")

# ---------------------------------------------------------------------------
# TURMAS (escola de dança, academia, cursos)
# ---------------------------------------------------------------------------
TURMAS_TEMPLATE = _pagina("Turmas", r"""
    <div class="previa">Prévia com dados de exemplo. Em breve você cadastra turmas e alunos, e a IA cobra as mensalidades.</div>

    <div class="cartao">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
        <h2 style="margin:0">Turmas</h2><a class="btn prim peq" href="#" data-breve>+ Nova turma</a>
      </div>
      <div class="linha"><span class="meio"><b>Ballet infantil</b><small>Seg e qua, 18h · 12 alunos</small></span><span class="dir">R$ 120/mês</span></div>
      <div class="linha"><span class="meio"><b>Jazz adulto</b><small>Ter e qui, 19h30 · 8 alunos</small></span><span class="dir">R$ 150/mês</span></div>
    </div>

    <div class="cartao">
      <h2>Mensalidades</h2>
      <div class="grade2" style="margin-bottom:8px">
        <div class="metrica"><small>Pagas</small><b>17</b></div>
        <div class="metrica"><small>Em atraso</small><b>3</b></div>
      </div>
      <a class="btn" href="#" data-breve>Cobrar quem está em atraso</a>
    </div>
""", voltar="negocio_app")

# ---------------------------------------------------------------------------
# INGRESSOS (eventos)
# ---------------------------------------------------------------------------
INGRESSOS_TEMPLATE = _pagina("Ingressos", r"""
    <div class="previa">Prévia com dados de exemplo. Em breve a IA vende os ingressos e guarda nome e CPF de quem pagou.</div>

    <div class="cartao">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
        <h2 style="margin:0">Evento: Festa de aniversário</h2><a class="btn prim peq" href="#" data-breve>+ Evento</a>
      </div>
      <div class="linha"><span class="meio"><b>1º lote</b><small>Vendidos 80 de 100</small></span><span class="dir">R$ 40,00</span></div>
      <div class="barra"><i style="width:80%"></i></div>
      <div class="linha"><span class="meio"><b>2º lote</b><small>Vendidos 0 de 150</small></span><span class="dir">R$ 55,00</span></div>
    </div>

    <div class="cartao">
      <h2>Quem pagou</h2>
      <div class="linha"><span class="meio"><b>Ana Paula Costa</b><small>CPF ***.456.789-**</small></span><span class="pilula ok">Pago</span></div>
      <div class="linha"><span class="meio"><b>Carlos Mendes</b><small>CPF ***.321.654-**</small></span><span class="pilula ok">Pago</span></div>
      <div class="linha"><span class="meio"><b>Beatriz Rocha</b><small>CPF ***.987.123-**</small></span><span class="pilula av">Aguardando</span></div>
      <a class="btn" href="#" data-breve style="margin-top:8px">Exportar lista</a>
    </div>
    <div class="mut">O CPF é dado pessoal protegido pela LGPD: o sistema guarda só o necessário, mostra parcialmente e só quem tem permissão enxerga.</div>
""", voltar="negocio_app")

# ---------------------------------------------------------------------------
# VENDAS (dados reais de pagamentos + atalhos)
# ---------------------------------------------------------------------------
VENDAS_TEMPLATE = _pagina("Vendas", r"""
    <div class="grade2">
      <div class="metrica"><small>Recebido hoje</small><b>R$ {{ vendas.hoje_txt }}</b></div>
      <div class="metrica"><small>Pix gerados hoje</small><b>{{ vendas.gerados_hoje }}</b></div>
    </div>

    <a class="btn prim" href="{{ url_for('cobrancas') }}">Nova cobrança e Pix</a>

    <div class="cartao">
      <h2>Últimos pagamentos</h2>
      {% for p in vendas.ultimos %}
      <div class="linha">
        <span class="meio"><b>{{ p.pagador or 'Pagador não informado' }}</b><small>{{ p.descricao }}</small></span>
        <span class="dir">R$ {{ p.valor_txt }} {% if p.status == 'approved' %}<span class="pilula ok">Pago</span>{% else %}<span class="pilula av">Pendente</span>{% endif %}</span>
      </div>
      {% else %}
      <div class="mut">Nenhum pagamento ainda.</div>
      {% endfor %}
      <a class="btn" href="{{ url_for('cobrancas') }}" style="margin-top:10px">Ver faturas e histórico</a>
    </div>

    <div class="cartao">
      <h2>Pedidos <span class="pilula cinza">Em breve</span></h2>
      <div class="mut">Quando o módulo Produtos estiver ligado, os pedidos feitos pelo WhatsApp aparecem aqui, com o status de pagamento por Pix ou cartão.</div>
    </div>
""")

# ---------------------------------------------------------------------------
# AJUSTES
# ---------------------------------------------------------------------------
AJUSTES_TEMPLATE = _pagina("Ajustes", r"""
    <div class="cartao">
      <h2>Conectar contas</h2>
      {% for c in ajustes.contas %}
      <div class="linha">
        <span class="meio"><b>{{ c.nome }}</b><small>{{ c.desc }}</small></span>
        {% if c.conectado %}<span class="pilula ok">Conectado</span>{% else %}<a class="btn peq" href="#" data-breve>Conectar</a>{% endif %}
      </div>
      {% endfor %}
      <div class="mut" style="margin-top:8px">Na próxima etapa você conecta as suas contas aqui mesmo, com as chaves guardadas com segurança.</div>
    </div>

    <div class="cartao">
      <h2>Conta e equipe</h2>
      {% if eh_admin %}<a class="linha" href="{{ url_for('admin_painel') }}"><span class="meio"><b>Usuários e permissões</b><small>Quem acessa e o que pode fazer</small></span><span class="mut">›</span></a>{% endif %}
      {% if varias_empresas %}<a class="linha" href="{{ url_for('escolher_empresa') }}"><span class="meio"><b>Trocar de empresa</b></span><span class="mut">›</span></a>{% endif %}
      <div class="linha"><span class="meio"><b>Plano</b><small>{{ ajustes.plano_txt }}</small></span></div>
    </div>

    <div class="cartao">
      <h2>Instalar no celular</h2>
      <div class="mut">No Android (Chrome): menu ⋮ e "Instalar app". No iPhone (Safari): botão Compartilhar e "Adicionar à Tela de Início". Depois ele abre como um aplicativo.</div>
    </div>

    <a class="btn" href="{{ url_for('logout') }}">Sair</a>
""")
