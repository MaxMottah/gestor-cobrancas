# -*- coding: utf-8 -*-
"""Visual do painel (CSS e telas HTML). Editar aqui NÃO mexe na lógica do sistema."""

# ---------------------------------------------------------------------------
# VISUAL (CSS compartilhado entre as telas)
# ---------------------------------------------------------------------------
BASE_CSS = r"""
:root { --verde:#0F6E56; --verde-esc:#085041; --bg:#f0f2f5; --card:#ffffff; --txt:#111b21; --txt2:#54656f; --borda:#e1e5e8; --bolha-in:#ffffff; --bolha-out:#d9fdd3; --chat-bg:#efeae2; --campo:#f0f2f5; --ok-bg:#dcfce7; --ok-txt:#166534; --av-bg:#e6f1fb; --av-txt:#0c447c; --perigo:#dc2626; }
@media (prefers-color-scheme: dark) {
  :root { --bg:#0b141a; --card:#111b21; --txt:#e9edef; --txt2:#8696a0; --borda:#222d34; --bolha-in:#202c33; --bolha-out:#005c4b; --chat-bg:#0b141a; --campo:#202c33; --ok-bg:#064e3b; --ok-txt:#a7f3d0; --av-bg:#0c447c; --av-txt:#b5d4f4; }
}
* { box-sizing: border-box; }
html, body { margin: 0; }
body { font-family: -apple-system, "Segoe UI", Roboto, Arial, sans-serif; background: var(--bg); color: var(--txt); font-size: 15px; }
a { color: inherit; text-decoration: none; }
button, input, select { font: inherit; color: inherit; }
.topo { background: var(--verde); color: #fff; padding: 12px 14px; display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.topo strong { font-size: 17px; font-weight: 600; }
.topo-acoes { display: flex; gap: 8px; align-items: center; }
.topo-acoes a { background: rgba(255,255,255,0.18); color: #fff; padding: 7px 12px; border-radius: 18px; font-size: 13px; }
.tag { display: inline-block; font-size: 11px; padding: 2px 8px; border-radius: 10px; font-weight: 600; }
.tag.verde { background: #dcfce7; color: #166534; }
.tag.amar { background: #fef3c7; color: #92400e; }
.tag.verm { background: #fee2e2; color: #991b1b; }
.tag.azul { background: #dbeafe; color: #1e40af; }
.avatar { width: 44px; height: 44px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 600; font-size: 14px; flex: none; }
"""

LOGIN_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0F6E56">
<meta name="csrf-token" content="{{ csrf_token() }}">
<title>Serate Serviços - Entrar</title>
<style>
/*BASE*/
body { min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 20px; }
.caixa { width: 100%; max-width: 380px; background: var(--card); border: 1px solid var(--borda); border-radius: 16px; padding: 28px 24px; }
.logo { width: 60px; height: 60px; border-radius: 50%; background: var(--verde); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 26px; margin: 0 auto 12px; }
h1 { margin: 0 0 4px; text-align: center; font-size: 22px; font-weight: 600; }
.sub { text-align: center; color: var(--txt2); font-size: 14px; margin-bottom: 20px; }
label { display: block; font-size: 13px; color: var(--txt2); margin: 12px 0 4px; }
input { width: 100%; padding: 12px; border: 1px solid var(--borda); background: var(--campo); border-radius: 10px; font-size: 16px; }
input:focus { outline: 2px solid var(--verde); }
button { width: 100%; margin-top: 20px; padding: 13px; border: 0; border-radius: 10px; background: var(--verde); color: #fff; font-weight: 600; font-size: 16px; cursor: pointer; }
.erro { background: #fee2e2; color: #991b1b; padding: 10px; border-radius: 8px; font-size: 13px; margin-bottom: 8px; text-align: center; }
</style>
</head>
<body>
<div class="caixa">
  <div class="logo">⚡</div>
  <h1>Serate Serviços</h1>
  <div class="sub">Painel de atendimento</div>
  {% if erro %}<div class="erro">{{ erro }}</div>{% endif %}
  <form method="POST">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
    <input type="hidden" name="next" value="{{ next_url or '' }}">
    <label>Usuário</label>
    <input type="text" name="usuario" required autofocus autocomplete="username">
    <label>Senha</label>
    <input type="password" name="senha" required autocomplete="current-password">
    <button type="submit">Entrar</button>
  </form>
</div>
</body>
</html>
"""

DASHBOARD_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0F6E56">
<meta name="csrf-token" content="{{ csrf_token() }}">
<title>{{ empresa_nome }} - Painel</title>
<style>
/*BASE*/
.painel { max-width: 1120px; margin: 0 auto; padding: 22px 16px 36px; }
.painel-topo { display:flex; align-items:center; justify-content:space-between; gap:12px; margin-bottom:22px; }
.marca { display:flex; align-items:center; gap:12px; min-width:0; }
.marca-icone { width:48px; height:48px; flex:none; border-radius:14px; display:flex; align-items:center; justify-content:center; background:var(--verde); color:#fff; font-size:25px; }
.marca h1 { margin:0; font-size:20px; line-height:1.2; }
.marca p { margin:4px 0 0; color:var(--txt2); font-size:13px; }
.sair { background:var(--card); border:1px solid var(--borda); border-radius:10px; padding:9px 13px; font-size:13px; }
.boas-vindas { margin:0 0 18px; }
.boas-vindas h2 { margin:0 0 5px; font-size:21px; }
.boas-vindas p { margin:0; color:var(--txt2); font-size:14px; }
.grade-painel { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; }
.modulo { min-height:132px; background:var(--card); border:1px solid var(--borda); border-radius:16px; padding:17px; display:flex; flex-direction:column; gap:12px; transition:transform .15s ease,border-color .15s ease; }
a.modulo:hover { transform:translateY(-2px); border-color:var(--verde); }
.modulo-topo { display:flex; align-items:center; justify-content:space-between; gap:8px; }
.modulo-icone { width:42px; height:42px; border-radius:12px; display:flex; align-items:center; justify-content:center; background:var(--campo); font-size:21px; }
.modulo-seta { color:var(--txt2); font-size:19px; }
.modulo strong { font-size:15px; }
.modulo small { color:var(--txt2); font-size:12px; line-height:1.4; }
.modulo.breve { opacity:.78; }
.selo-breve { font-size:10px; background:var(--campo); color:var(--txt2); padding:4px 7px; border-radius:20px; }
.painel-rodape { margin-top:20px; padding:14px 16px; border:1px solid var(--borda); border-radius:14px; color:var(--txt2); font-size:13px; background:var(--card); }
@media(max-width:720px) { .grade-painel { grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px; } .painel { padding:17px 12px 28px; } .modulo { min-height:124px; padding:14px; } }
@media(max-width:380px) { .grade-painel { grid-template-columns:1fr; } .modulo { min-height:unset; } }
</style>
</head>
<body>
<div class="painel">
  <header class="painel-topo">
    <div class="marca">
      <div class="marca-icone">⚡</div>
      <div><h1>{{ empresa_nome|upper }}</h1><p>{{ empresa_sub }}</p></div>
    </div>
    <a class="sair" href="{{ url_for('logout') }}">Sair</a>
  </header>
  <section class="boas-vindas">
    <h2>Painel administrativo</h2>
    <p>Gerencie seus atendimentos e acompanhe a operação da {{ empresa_nome }}.</p>
  </section>
  <main class="grade-painel">
    <a class="modulo" href="{{ url_for('chat_painel') }}"><div class="modulo-topo"><span class="modulo-icone">💬</span><span class="modulo-seta">›</span></div><strong>Conversas</strong><small>Atendimento pelo WhatsApp</small></a>
    <div class="modulo breve"><div class="modulo-topo"><span class="modulo-icone">👥</span><span class="selo-breve">Em preparação</span></div><strong>Clientes</strong><small>Cadastro e histórico de clientes</small></div>
    <div class="modulo breve"><div class="modulo-topo"><span class="modulo-icone">🛠️</span><span class="selo-breve">Em preparação</span></div><strong>Serviços e preços</strong><small>Catálogo, valores e edição dos serviços</small></div>
    <div class="modulo breve"><div class="modulo-topo"><span class="modulo-icone">📄</span><span class="selo-breve">Em preparação</span></div><strong>Orçamentos</strong><small>Criação e acompanhamento de propostas</small></div>
    <a class="modulo" href="{{ url_for('cobrancas') }}"><div class="modulo-topo"><span class="modulo-icone">💳</span><span class="modulo-seta">›</span></div><strong>Cobranças</strong><small>Pix, pagamentos e histórico de cobranças</small></a>
    <div class="modulo breve"><div class="modulo-topo"><span class="modulo-icone">🤖</span><span class="selo-breve">Em preparação</span></div><strong>Inteligência artificial</strong><small>Instruções e conhecimento da atendente</small></div>
    <div class="modulo breve"><div class="modulo-topo"><span class="modulo-icone">📊</span><span class="selo-breve">Em preparação</span></div><strong>Relatórios</strong><small>Atendimentos, serviços e faturamento</small></div>
    {% if eh_admin %}<a class="modulo" href="{{ url_for('admin_painel') }}"><div class="modulo-topo"><span class="modulo-icone">⚙️</span><span class="modulo-seta">›</span></div><strong>Administração</strong><small>Usuários, permissões e empresas</small></a>{% else %}<div class="modulo breve"><div class="modulo-topo"><span class="modulo-icone">⚙️</span><span class="selo-breve">Só admin</span></div><strong>Administração</strong><small>Usuários, permissões e empresas</small></div>{% endif %}
  </main>
  <div class="painel-rodape">{{ empresa_nome }} · Painel de gestão · {{ usuario_nome }} ({{ papel }}){% if varias_empresas %} · <a href="{{ url_for('escolher_empresa') }}" style="text-decoration:underline">trocar empresa</a>{% endif %}</div>
</div>
</body>
</html>
"""

CHAT_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0F6E56">
<meta name="csrf-token" content="{{ csrf_token() }}">
<title>{{ empresa_nome }} - Conversas</title>
<style>
/*BASE*/
.app { display: flex; height: 100vh; height: 100dvh; max-width: 1200px; margin: 0 auto; background: var(--card); }
.lista { width: 340px; border-right: 1px solid var(--borda); display: flex; flex-direction: column; position: relative; min-height: 0; }
.conversa { flex: 1; display: flex; flex-direction: column; min-width: 0; min-height: 0; background: var(--chat-bg); }
.busca { padding: 10px 12px 6px; }
.busca input { width: 100%; padding: 10px 14px; border: 0; background: var(--campo); border-radius: 20px; font-size: 15px; }
.filtros { display: flex; gap: 6px; padding: 6px 12px 10px; overflow-x: auto; border-bottom: 1px solid var(--borda); }
.filtros button { border: 0; background: var(--campo); color: var(--txt); border-radius: 16px; padding: 5px 12px; font-size: 13px; white-space: nowrap; cursor: pointer; }
.filtros button.ativo { background: var(--verde); color: #fff; }
.contatos { flex: 1; overflow-y: auto; }
.contato { display: flex; gap: 12px; padding: 12px; border-bottom: 1px solid var(--borda); cursor: pointer; }
.contato:hover { background: var(--campo); }
.contato.ativo { background: var(--campo); }
.contato .meio { flex: 1; min-width: 0; }
.linha1, .linha2 { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.nome { font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.hora { font-size: 12px; color: var(--txt2); flex: none; }
.hora.novo { color: var(--verde); font-weight: 600; }
.previa { font-size: 13px; color: var(--txt2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.contador { background: var(--verde); color: #fff; border-radius: 10px; font-size: 11px; padding: 1px 7px; flex: none; }
.etiquetas { margin-top: 4px; display: flex; gap: 6px; }
.vazio { padding: 24px 16px; color: var(--txt2); text-align: center; font-size: 14px; }
.fab { position: absolute; right: 16px; bottom: 16px; width: 52px; height: 52px; border-radius: 50%; border: 0; background: var(--verde); color: #fff; font-size: 26px; cursor: pointer; box-shadow: 0 2px 8px rgba(0,0,0,0.25); }
.nova { position: absolute; left: 0; right: 0; bottom: 0; background: var(--card); border-top: 1px solid var(--borda); padding: 14px; z-index: 5; }
.nova[hidden] { display: none; }
.nova input { width: 100%; padding: 11px; border: 1px solid var(--borda); background: var(--campo); border-radius: 10px; font-size: 16px; }
.nova .botoes { display: flex; gap: 8px; margin-top: 10px; }
.nova button { flex: 1; padding: 11px; border-radius: 10px; border: 1px solid var(--borda); background: var(--campo); cursor: pointer; }
.nova button.prim { background: var(--verde); color: #fff; border-color: var(--verde); font-weight: 600; }
.cab { background: var(--verde); color: #fff; padding: 10px 12px; display: flex; align-items: center; gap: 10px; }
.cab .info { flex: 1; min-width: 0; line-height: 1.3; }
.cab .info b { display: block; font-size: 16px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.cab .info small { font-size: 12px; opacity: 0.85; }
.cab .avatar { width: 38px; height: 38px; font-size: 13px; }
.voltar { display: none; font-size: 22px; padding: 0 4px; }
.btn-ia { border: 0; border-radius: 16px; padding: 6px 12px; font-size: 12px; cursor: pointer; background: rgba(255,255,255,0.22); color: #fff; }
.msgs { flex: 1; overflow-y: auto; padding: 12px; display: flex; flex-direction: column; gap: 6px; min-height: 0; }
.dia { align-self: center; font-size: 12px; color: var(--txt2); background: var(--card); border-radius: 8px; padding: 2px 10px; margin: 6px 0; }
.bolha { max-width: 82%; padding: 7px 10px; border-radius: 12px; font-size: 15px; line-height: 1.4; box-shadow: 0 1px 1px rgba(0,0,0,0.08); word-break: break-word; }
.bolha.in { align-self: flex-start; background: var(--bolha-in); border-bottom-left-radius: 3px; }
.bolha.out { align-self: flex-end; background: var(--bolha-out); border-bottom-right-radius: 3px; }
.bolha .txt { white-space: pre-wrap; }
.bolha .meta { font-size: 11px; color: var(--txt2); text-align: right; margin-top: 3px; }
.pix { white-space: normal; margin: 8px 0 2px; background: var(--card); border: 1px solid var(--borda); border-radius: 8px; padding: 8px; }
.pix code { display: block; font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 11px; word-break: break-all; max-height: 54px; overflow: hidden; }
.pix button { margin-top: 6px; width: 100%; border: 0; border-radius: 6px; padding: 7px; background: var(--verde); color: #fff; font-weight: 600; cursor: pointer; }
.atalhos { display: flex; gap: 8px; padding: 8px 10px 0; background: var(--card); border-top: 1px solid var(--borda); overflow-x: auto; }
.atalhos a, .atalhos button { border: 1px solid var(--borda); background: var(--campo); border-radius: 16px; padding: 5px 12px; font-size: 13px; white-space: nowrap; cursor: pointer; }
.rapidas { background: var(--card); padding: 8px 10px 0; display: flex; flex-direction: column; gap: 6px; }
.rapidas[hidden] { display: none; }
.rapidas button { text-align: left; border: 1px solid var(--borda); background: var(--campo); border-radius: 10px; padding: 8px 10px; font-size: 14px; cursor: pointer; }
.envio { display: flex; gap: 8px; padding: 8px 10px calc(10px + env(safe-area-inset-bottom, 0px)); background: var(--card); }
.envio input { flex: 1; padding: 11px 14px; border: 0; background: var(--campo); border-radius: 22px; font-size: 16px; }
.envio button { width: 44px; height: 44px; border-radius: 50%; border: 0; background: var(--verde); color: #fff; font-size: 18px; cursor: pointer; }
.sem-conversa { flex: 1; display: flex; align-items: center; justify-content: center; color: var(--txt2); text-align: center; padding: 20px; }
.aviso { position: fixed; left: 50%; transform: translateX(-50%); bottom: 90px; background: #111b21; color: #fff; padding: 8px 16px; border-radius: 18px; font-size: 14px; z-index: 20; }
.aviso[hidden] { display: none; }
@media (max-width: 800px) {
  .lista { width: 100%; border-right: 0; }
  .app[data-chat="1"] .lista { display: none; }
  .app[data-chat="0"] .conversa { display: none; }
  .voltar { display: inline-block; }
  .bolha { max-width: 88%; }
}
</style>
</head>
<body>
<div class="app" id="app" data-chat="{{ '1' if phone_ativo else '0' }}">

  <aside class="lista">
    <div class="topo">
      <strong>{{ empresa_nome }}</strong>
      <div class="topo-acoes">
        <a href="{{ url_for('index') }}">⌂ Painel</a>
        <a href="{{ url_for('cobrancas') }}">🧾 Cobranças</a>
        <a href="{{ url_for('logout') }}">Sair</a>
      </div>
    </div>
    <div class="busca"><input id="busca" type="search" placeholder="Buscar nome ou número"></div>
    <div class="filtros" id="filtros">
      <button type="button" data-f="todas" class="ativo">Todas</button>
      <button type="button" data-f="nao_lidas">Não lidas</button>
      <button type="button" data-f="pago">Pagas</button>
      <button type="button" data-f="pendente">Pendentes</button>
    </div>
    <div class="contatos" id="contatos"></div>
    <button class="fab" id="fab" type="button" aria-label="Nova conversa">+</button>
    <div class="nova" id="nova" hidden>
      <input id="nova-fone" type="tel" inputmode="numeric" placeholder="DDD + número, ex: 91999998888">
      <div class="botoes">
        <button type="button" id="nova-cancelar">Cancelar</button>
        <button type="button" class="prim" id="nova-abrir">Abrir conversa</button>
      </div>
    </div>
  </aside>

  <main class="conversa">
    {% if phone_ativo %}
    <div class="cab">
      <a class="voltar" href="{{ url_for('chat_painel') }}" aria-label="Voltar">←</a>
      <div class="avatar" id="cab-avatar"></div>
      <div class="info">
        <b id="cab-nome"></b>
        <small id="cab-sub"></small>
      </div>
      <form method="POST" action="{{ url_for('alternar_pausa', phone=phone_ativo) }}" style="margin:0;">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
        <button type="submit" class="btn-ia" id="btn-ia">{{ '▶ Reativar IA' if pausado_ativo else '⏸ Pausar IA' }}</button>
      </form>
    </div>
    <div class="msgs" id="msgs"></div>
    <div class="atalhos">
      <a href="{{ url_for('cobrancas', phone=phone_ativo, nome=nome_ativo or '') }}">🧾 Gerar Pix</a>
      <button type="button" id="btn-rapidas">Respostas rápidas</button>
    </div>
    <div class="rapidas" id="rapidas" hidden>
      <button type="button">Olá! Tudo bem? Pode me mandar uma foto ou vídeo do local?</button>
      <button type="button">Qual o endereço e o melhor dia e horário para a visita?</button>
      <button type="button">Qualquer dúvida é só chamar por aqui. Obrigado!</button>
    </div>
    <form class="envio" id="envio" autocomplete="off">
      <input id="texto" type="text" placeholder="Digite uma mensagem" required>
      <button type="submit" aria-label="Enviar">➤</button>
    </form>
    {% else %}
    <div class="sem-conversa">Escolha uma conversa na lista<br>ou toque em + para abrir um número novo.</div>
    {% endif %}
  </main>
</div>
<div class="aviso" id="aviso" hidden></div>

<script>
(function () {
  var PHONE = {{ phone_ativo|tojson }};
  var CSRF = document.querySelector('meta[name="csrf-token"]').content;
  var NOME_ATIVO = {{ (nome_ativo or '')|tojson }};
  var contatos = {{ contatos|tojson }};
  var mensagens = {{ mensagens|tojson }};
  var pausado = {{ pausado_ativo|tojson }};
  var filtro = "todas";
  var termo = "";
  var CORES = [["#e6f1fb","#0c447c"],["#eeedfe","#3c3489"],["#e1f5ee","#085041"],["#faece7","#712b13"],["#fbeaf0","#72243e"],["#faeeda","#633806"]];

  function $(id) { return document.getElementById(id); }
  function esc(s) { return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }

  function dataUtc(s) {
    if (!s) return null;
    var d = new Date(String(s).replace(" ", "T") + "Z");
    return isNaN(d.getTime()) ? null : d;
  }
  function mesmoDia(a, b) { return a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate(); }
  function fmtHora(d) { return d.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" }); }
  function fmtLista(s) {
    var d = dataUtc(s); if (!d) return "";
    var hoje = new Date(), ontem = new Date(); ontem.setDate(hoje.getDate() - 1);
    if (mesmoDia(d, hoje)) return fmtHora(d);
    if (mesmoDia(d, ontem)) return "Ontem";
    return d.toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" });
  }
  function fmtDia(d) {
    var hoje = new Date(), ontem = new Date(); ontem.setDate(hoje.getDate() - 1);
    if (mesmoDia(d, hoje)) return "Hoje";
    if (mesmoDia(d, ontem)) return "Ontem";
    return d.toLocaleDateString("pt-BR", { day: "2-digit", month: "long" });
  }
  function fmtFone(p) {
    var n = String(p || "").replace(/\D/g, "");
    if (n.length === 13 && n.indexOf("55") === 0) return "+55 " + n.slice(2, 4) + " " + n.slice(4, 9) + "-" + n.slice(9);
    if (n.length === 12 && n.indexOf("55") === 0) return "+55 " + n.slice(2, 4) + " " + n.slice(4, 8) + "-" + n.slice(8);
    if (n.length === 11) return "(" + n.slice(0, 2) + ") " + n.slice(2, 7) + "-" + n.slice(7);
    if (n.length === 10) return "(" + n.slice(0, 2) + ") " + n.slice(2, 6) + "-" + n.slice(6);
    return p;
  }
  function titulo(c) { return c.nome ? c.nome : fmtFone(c.phone); }
  function iniciais(nome, fone) {
    var limpo = String(nome || "").replace(/[^A-Za-zÀ-ÿ ]/g, "").trim();
    if (!limpo) return String(fone || "").replace(/\D/g, "").slice(-2) || "#";
    var p = limpo.split(/ +/);
    return (p[0][0] + (p.length > 1 ? p[p.length - 1][0] : "")).toUpperCase();
  }
  function corDe(fone) {
    var n = parseInt(String(fone || "0").replace(/\D/g, "").slice(-3) || "0", 10);
    return CORES[n % CORES.length];
  }
  function avatarHtml(nome, fone, extra) {
    var c = corDe(fone);
    return '<div class="avatar" ' + (extra || "") + ' style="background:' + c[0] + ';color:' + c[1] + '">' + esc(iniciais(nome, fone)) + "</div>";
  }

  function fmtTexto(t) {
    var s = esc(t);
    s = s.replace(/\*([^*\n]+)\*/g, "<b>$1</b>");
    s = s.replace(/`([^`]{15,})`/g, '<div class="pix"><code>$1</code><button type="button" class="copiar">Copiar código Pix</button></div>');
    return s;
  }

  function avisar(texto) {
    var a = $("aviso"); a.textContent = texto; a.hidden = false;
    setTimeout(function () { a.hidden = true; }, 2600);
  }

  function renderContatos() {
    var box = $("contatos");
    var q = termo.toLowerCase().trim();
    var lista = contatos.filter(function (c) {
      if (filtro === "nao_lidas" && !(c.nao_lidas > 0)) return false;
      if (filtro === "pago" && c.tag !== "pago") return false;
      if (filtro === "pendente" && c.tag !== "pendente") return false;
      if (q) {
        var alvo = (c.nome + " " + c.phone + " " + fmtFone(c.phone) + " " + c.message).toLowerCase();
        if (alvo.indexOf(q) === -1) return false;
      }
      return true;
    });
    if (!lista.length) {
      box.innerHTML = '<div class="vazio">' + (contatos.length ? "Nenhuma conversa encontrada." : "Nenhuma conversa ainda. Toque em + para abrir um número ou aguarde uma mensagem no WhatsApp.") + "</div>";
      return;
    }
    box.innerHTML = lista.map(function (c) {
      var ativo = c.phone === PHONE ? " ativo" : "";
      var prefixo = c.role !== "cliente" ? "Você: " : "";
      var tag = c.tag === "pago" ? '<span class="tag verde">Pago</span>' : (c.tag === "pendente" ? '<span class="tag amar">Pendente</span>' : "");
      var pausa = c.pausado ? '<span class="tag azul">IA pausada</span>' : "";
      var cont = c.nao_lidas > 0 ? '<span class="contador">' + c.nao_lidas + "</span>" : "";
      return '<a class="contato' + ativo + '" href="/chat?phone=' + encodeURIComponent(c.phone) + '">' +
        avatarHtml(c.nome, c.phone) +
        '<div class="meio">' +
          '<div class="linha1"><span class="nome">' + esc(titulo(c)) + '</span><span class="hora' + (c.nao_lidas > 0 ? " novo" : "") + '">' + esc(fmtLista(c.created_at)) + "</span></div>" +
          '<div class="linha2"><span class="previa">' + esc(prefixo + c.message.replace(/\*|`/g, "")) + "</span>" + cont + "</div>" +
          ((tag || pausa) ? '<div class="etiquetas">' + tag + pausa + "</div>" : "") +
        "</div></a>";
    }).join("");
  }

  function renderCabecalho() {
    if (!PHONE) return;
    var atual = contatos.filter(function (c) { return c.phone === PHONE; })[0];
    var nome = (atual && atual.nome) || NOME_ATIVO || "";
    $("cab-nome").textContent = nome || fmtFone(PHONE);
    $("cab-sub").textContent = (nome ? fmtFone(PHONE) + " · " : "") + (pausado ? "IA pausada (você responde)" : "IA respondendo");
    var c = corDe(PHONE);
    var av = $("cab-avatar");
    av.textContent = iniciais(nome, PHONE);
    av.style.background = c[0]; av.style.color = c[1];
    $("btn-ia").textContent = pausado ? "▶ Reativar IA" : "⏸ Pausar IA";
  }

  var ultimoIdMsg = -1;
  function renderMensagens(forcarFim) {
    var box = $("msgs");
    if (!box) return;
    var maior = mensagens.length ? mensagens[mensagens.length - 1].id : 0;
    if (maior === ultimoIdMsg && !forcarFim) return;
    ultimoIdMsg = maior;
    var perto = (box.scrollHeight - box.scrollTop - box.clientHeight) < 120;
    if (!mensagens.length) {
      box.innerHTML = '<div class="vazio">Nenhuma mensagem com este número ainda.</div>';
      return;
    }
    var html = "", diaAnterior = null;
    mensagens.forEach(function (m) {
      var d = dataUtc(m.created_at);
      if (d && (!diaAnterior || !mesmoDia(d, diaAnterior))) {
        html += '<div class="dia">' + esc(fmtDia(d)) + "</div>";
        diaAnterior = d;
      }
      var entrada = m.role === "cliente";
      var quem = entrada ? "" : (m.role === "atendente" ? "Você · " : "IA · ");
      html += '<div class="bolha ' + (entrada ? "in" : "out") + '"><div class="txt">' + fmtTexto(m.message) + '</div><div class="meta">' + quem + (d ? esc(fmtHora(d)) : "") + "</div></div>";
    });
    box.innerHTML = html;
    if (perto || forcarFim) box.scrollTop = box.scrollHeight;
  }

  async function atualizar(forcar) {
    if (document.hidden && !forcar) return;
    try {
      var url = "/api/chat/mensagens" + (PHONE ? "?phone=" + encodeURIComponent(PHONE) : "");
      var r = await fetch(url, { cache: "no-store" });
      if (r.status === 401) { location.href = "/login"; return; }
      if (!r.ok) return;
      var d = await r.json();
      contatos = d.contatos || [];
      if (PHONE) { mensagens = d.mensagens || []; pausado = !!d.pausado; }
      renderContatos();
      renderCabecalho();
      renderMensagens(false);
    } catch (e) { console.log("Falha ao atualizar:", e); }
  }

  $("busca").addEventListener("input", function (e) { termo = e.target.value; renderContatos(); });
  $("filtros").addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    filtro = b.getAttribute("data-f");
    Array.prototype.forEach.call($("filtros").children, function (x) { x.classList.toggle("ativo", x === b); });
    renderContatos();
  });

  $("fab").addEventListener("click", function () { $("nova").hidden = false; $("nova-fone").focus(); });
  $("nova-cancelar").addEventListener("click", function () { $("nova").hidden = true; });
  function abrirNumero() {
    var n = $("nova-fone").value.replace(/\D/g, "");
    if (n.length === 10 || n.length === 11) n = "55" + n;
    if (n.length < 12) { avisar("Digite DDD + número"); return; }
    location.href = "/chat?phone=" + n;
  }
  $("nova-abrir").addEventListener("click", abrirNumero);
  $("nova-fone").addEventListener("keydown", function (e) { if (e.key === "Enter") abrirNumero(); });

  if (PHONE) {
    $("msgs").addEventListener("click", function (e) {
      var b = e.target.closest(".copiar"); if (!b) return;
      var codigo = b.parentNode.querySelector("code").textContent;
      var ok = function () { avisar("Código Pix copiado"); };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(codigo).then(ok, function () { avisar("Não deu para copiar"); });
      } else {
        var t = document.createElement("textarea"); t.value = codigo; document.body.appendChild(t); t.select();
        try { document.execCommand("copy"); ok(); } catch (x) { avisar("Não deu para copiar"); }
        document.body.removeChild(t);
      }
    });

    $("btn-rapidas").addEventListener("click", function () { var r = $("rapidas"); r.hidden = !r.hidden; });
    $("rapidas").addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b) return;
      $("texto").value = b.textContent; $("rapidas").hidden = true; $("texto").focus();
    });

    var enviando = false;
    $("envio").addEventListener("submit", async function (e) {
      e.preventDefault();
      var t = $("texto").value.trim();
      if (!t || enviando) return;
      enviando = true;
      try {
        var r = await fetch("/api/chat/enviar", { method: "POST", headers: { "Content-Type": "application/json", "X-CSRF-Token": CSRF }, body: JSON.stringify({ phone: PHONE, mensagem: t }) });
        var d = await r.json();
        if (d.ok) { $("texto").value = ""; await atualizar(true); renderMensagens(true); }
        else { avisar(d.erro || "Falha ao enviar. Veja os logs."); }
      } catch (x) { avisar("Falha de conexão"); }
      enviando = false;
    });

    renderCabecalho();
    renderMensagens(true);
  }

  renderContatos();
  setInterval(function () { atualizar(false); }, 4000);
})();
</script>
</body>
</html>
"""

COBRANCAS_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0F6E56">
<meta name="csrf-token" content="{{ csrf_token() }}">
<title>{{ empresa_nome }} - Cobranças</title>
<style>
/*BASE*/
.pagina { max-width: 640px; margin: 0 auto; padding: 0 0 40px; }
.conteudo { padding: 14px; }
.cartao { background: var(--card); border: 1px solid var(--borda); border-radius: 14px; padding: 16px; margin-bottom: 14px; }
h2 { font-size: 17px; margin: 0 0 12px; font-weight: 600; }
label { display: block; font-size: 13px; color: var(--txt2); margin: 14px 0 5px; }
input, select { width: 100%; padding: 11px 12px; border: 1px solid var(--borda); background: var(--campo); border-radius: 10px; font-size: 16px; }
input:focus, select:focus { outline: 2px solid var(--verde); }
[hidden] { display: none !important; }
.cats { display: flex; gap: 6px; overflow-x: auto; margin-bottom: 10px; }
.cats button { border: 0; background: var(--campo); border-radius: 16px; padding: 6px 14px; font-size: 13px; white-space: nowrap; cursor: pointer; }
.cats button.ativo { background: var(--verde); color: #fff; }
.servicos { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
.servico { text-align: left; border: 1px solid var(--borda); background: var(--card); border-radius: 10px; padding: 10px; font-size: 14px; cursor: pointer; }
.servico small { display: block; color: var(--txt2); margin-top: 2px; }
.servico.sel { border: 2px solid var(--verde); padding: 9px; }
.servico.outro { border-style: dashed; color: var(--verde); }
.duas { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
.btn { display: block; width: 100%; text-align: center; padding: 13px; border-radius: 10px; border: 1px solid var(--borda); background: var(--campo); font-size: 15px; font-weight: 600; cursor: pointer; margin-top: 10px; }
.btn.prim { background: var(--verde); border-color: var(--verde); color: #fff; }
.btn.peq { padding: 8px 12px; font-size: 13px; margin-top: 0; }
.erro { color: var(--perigo); font-size: 13px; margin-top: 10px; }
.msg-ok { background: var(--ok-bg); color: var(--ok-txt); padding: 11px 14px; border-radius: 10px; margin-bottom: 14px; font-size: 14px; }
.abas { display: flex; gap: 6px; margin-bottom: 12px; }
.abas button { flex: 1; padding: 9px; border: 0; border-radius: 10px; background: var(--campo); cursor: pointer; font-weight: 600; }
.abas button.ativo { background: var(--verde); color: #fff; }
.item { border: 1px solid var(--borda); border-radius: 12px; padding: 12px; margin-bottom: 10px; }
.item .linha { display: flex; justify-content: space-between; gap: 8px; align-items: center; }
.item .mut { color: var(--txt2); font-size: 13px; margin-top: 2px; }
.item .acoes { display: flex; gap: 8px; margin-top: 10px; }
.item .acoes form { flex: 1; margin: 0; }
.item .acoes .btn { margin-top: 0; }
.msgbox { background: var(--campo); border-radius: 8px; padding: 8px 10px; font-size: 13px; margin-top: 6px; white-space: pre-wrap; word-break: break-word; }
details summary { cursor: pointer; font-size: 13px; color: var(--txt2); margin-top: 8px; }
.perigo summary { color: var(--perigo); }
.btn.vermelho { background: var(--perigo); border-color: var(--perigo); color: #fff; }
</style>
</head>
<body>
<div class="pagina">
  <div class="topo">
    <strong>Cobranças</strong>
    <div class="topo-acoes">
      <a href="{{ url_for('index') }}">⌂ Painel</a>
      <a href="{{ url_for('chat_painel') }}">💬 Conversas</a>
      <a href="{{ url_for('logout') }}">Sair</a>
    </div>
  </div>

  <div class="conteudo">
    {% if aviso %}<div class="msg-ok">{{ aviso }}</div>{% endif %}

    <form method="POST" id="form-cob" class="cartao" autocomplete="off">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      <h2>Nova cobrança</h2>
      <input type="hidden" name="client_name" id="client_name">
      <input type="hidden" name="client_phone" id="client_phone">
      <input type="hidden" name="service_desc" id="service_desc">

      <label style="margin-top:0">Cliente</label>
      <select id="cliente_sel">
        <option value="">Escolha um cliente</option>
        {% for c in clientes %}
        <option value="{{ c.phone }}" data-nome="{{ c.nome }}" {% if c.phone == phone_pre %}selected{% endif %}>{{ c.nome }}{% if c.nome != c.phone %} · {{ c.phone }}{% endif %}</option>
        {% endfor %}
        <option value="__novo__">+ Novo cliente</option>
      </select>
      <div id="novo-cliente" hidden>
        <label>Nome do cliente</label>
        <input id="novo_nome" type="text" placeholder="Carlos Silva">
        <label>WhatsApp (DDD + número)</label>
        <input id="novo_fone" type="tel" inputmode="numeric" placeholder="91999998888">
      </div>

      <label>Serviço</label>
      <div class="cats" id="cats"></div>
      <div class="servicos" id="servicos"></div>
      <div id="outro-box" hidden>
        <label>Descreva o serviço</label>
        <input id="outro_desc" type="text" placeholder="Ex: Troca de tomada da cozinha">
      </div>

      <div class="duas">
        <div>
          <label>Valor (R$)</label>
          <input type="text" inputmode="decimal" name="amount" id="amount" placeholder="350,00">
        </div>
        <div>
          <label>Vencimento</label>
          <input type="date" name="due_date" id="due_date" value="{{ hoje }}">
        </div>
      </div>

      <div class="erro" id="erro" hidden></div>
      <button class="btn prim" type="submit" name="acao" value="enviar_pix_agora">Enviar Pix agora no WhatsApp</button>
      <button class="btn" type="submit" name="acao" value="cadastrar">Agendar lembrete de cobrança</button>
    </form>

    <div class="abas">
      <button type="button" class="ativo" data-aba="faturas">Faturas</button>
      <button type="button" data-aba="pagamentos">Pagamentos Pix</button>
    </div>

    <div id="aba-faturas">
      {% for f in faturas %}
      <div class="item">
        <div class="linha">
          <strong>{{ f[1] }}</strong>
          {% if f[5] == 'pago' %}<span class="tag verde">Pago</span>
          {% elif f[4] < hoje %}<span class="tag verm">Atrasado</span>
          {% elif f[5] == 'enviado' %}<span class="tag azul">Enviado</span>
          {% else %}<span class="tag amar">Pendente</span>{% endif %}
        </div>
        <div>{{ f[2] }}</div>
        <div class="mut">R$ {{ "%.2f"|format(f[3]) }} · vence {{ f[4][8:10] }}/{{ f[4][5:7] }}/{{ f[4][0:4] }}</div>
        {% if f[6] %}<details><summary>Ver mensagem do lembrete</summary><div class="msgbox">{{ f[6] }}</div></details>{% endif %}
        <div class="acoes">
          {% if f[5] != 'pago' %}
          <form method="POST">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
            <input type="hidden" name="acao" value="gerar_pix_fatura">
            <input type="hidden" name="fatura_id" value="{{ f[0] }}">
            <button type="submit" class="btn peq prim">Gerar Pix e enviar</button>
          </form>
          {% endif %}
          <a class="btn peq" style="flex:1" href="{{ url_for('chat_painel', phone=f[7]) }}">Abrir conversa</a>
        </div>
      </div>
      {% else %}
      <div class="mut" style="text-align:center;color:var(--txt2)">Nenhuma fatura registrada.</div>
      {% endfor %}
    </div>

    <div id="aba-pagamentos" hidden>
      {% for p in pagamentos %}
      <div class="item">
        <div class="linha">
          <strong>{{ p[2] or 'Pagador não informado' }}</strong>
          {% if p[4] == 'approved' %}<span class="tag verde">Confirmado</span>{% else %}<span class="tag amar">{{ p[4] }}</span>{% endif %}
        </div>
        <div>{{ p[5] }}</div>
        <div class="mut">R$ {{ "%.2f"|format(p[3]) }} · WhatsApp {{ p[1] or '-' }} · ID {{ p[0] }}</div>
        <div class="mut">Atualizado: <span data-utc="{{ p[6] }}">{{ p[6] }}</span></div>
      </div>
      {% else %}
      <div class="mut" style="text-align:center;color:var(--txt2)">Nenhum Pix gerado ainda.</div>
      {% endfor %}
    </div>

    <details class="cartao perigo" style="margin-top:20px">
      <summary>Configurações</summary>
      <form method="POST" onsubmit="return confirm('Apagar TODAS as faturas? Isso não dá para desfazer.');">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
        <input type="hidden" name="acao" value="apagar_tudo">
        <button type="submit" class="btn vermelho">Apagar todas as faturas</button>
      </form>
    </details>
  </div>
</div>

<script>
(function () {
  var CATALOGO = {{ catalogo|tojson }};
  var PRE_NOME = {{ nome_pre|tojson }};
  var categoria = Object.keys(CATALOGO)[0];
  var servicoSel = null;
  var outro = false;

  function $(id) { return document.getElementById(id); }
  function esc(s) { return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }

  function renderCats() {
    $("cats").innerHTML = Object.keys(CATALOGO).map(function (c) {
      return '<button type="button" data-c="' + esc(c) + '" class="' + (c === categoria ? "ativo" : "") + '">' + esc(c) + "</button>";
    }).join("");
  }
  function renderServicos() {
    var html = CATALOGO[categoria].map(function (s, i) {
      var sel = (!outro && servicoSel && servicoSel.cat === categoria && servicoSel.i === i) ? " sel" : "";
      var preco = s[1] > 0 ? "R$ " + String(s[1]).replace(".", ",") : "valor na hora";
      return '<button type="button" class="servico' + sel + '" data-i="' + i + '">' + esc(s[0]) + "<small>" + preco + "</small></button>";
    }).join("");
    html += '<button type="button" class="servico outro' + (outro ? " sel" : "") + '" data-outro="1">+ Outro serviço</button>';
    $("servicos").innerHTML = html;
    $("outro-box").hidden = !outro;
  }

  $("cats").addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    categoria = b.getAttribute("data-c"); renderCats(); renderServicos();
  });
  $("servicos").addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    if (b.getAttribute("data-outro")) { outro = true; servicoSel = null; renderServicos(); $("outro_desc").focus(); return; }
    outro = false;
    var i = parseInt(b.getAttribute("data-i"), 10);
    servicoSel = { cat: categoria, i: i };
    var preco = CATALOGO[categoria][i][1];
    if (preco > 0) $("amount").value = String(preco).replace(".", ",");
    renderServicos();
  });

  $("cliente_sel").addEventListener("change", function () {
    $("novo-cliente").hidden = this.value !== "__novo__";
  });
  if ($("cliente_sel").value === "__novo__") $("novo-cliente").hidden = false;

  function mostrarErro(t) { var e = $("erro"); e.textContent = t; e.hidden = false; }

  var enviado = false;
  $("form-cob").addEventListener("submit", function (e) {
    if (enviado) { e.preventDefault(); return; }
    var sel = $("cliente_sel"), nome = "", fone = "";
    if (sel.value === "__novo__") {
      nome = $("novo_nome").value.trim();
      fone = $("novo_fone").value.replace(/\D/g, "");
    } else if (sel.value) {
      fone = sel.value;
      nome = sel.options[sel.selectedIndex].getAttribute("data-nome") || "";
      if (nome === fone && PRE_NOME) nome = PRE_NOME;
      if (nome === fone) nome = "Cliente";
    }
    if (!fone || fone.length < 10) { e.preventDefault(); mostrarErro("Escolha o cliente (ou informe nome e WhatsApp)."); return; }
    if (!nome) { e.preventDefault(); mostrarErro("Informe o nome do cliente."); return; }
    var desc = "";
    if (outro) desc = $("outro_desc").value.trim();
    else if (servicoSel) desc = CATALOGO[servicoSel.cat][servicoSel.i][0];
    if (!desc) { e.preventDefault(); mostrarErro("Escolha o serviço."); return; }
    var valor = parseFloat($("amount").value.replace(/\./g, "").replace(",", "."));
    if (!(valor > 0)) { e.preventDefault(); mostrarErro("Informe o valor."); return; }
    if (!$("due_date").value) { e.preventDefault(); mostrarErro("Informe o vencimento."); return; }
    $("client_name").value = nome; $("client_phone").value = fone; $("service_desc").value = desc;
    $("amount").value = String(valor);
    enviado = true;
  });

  document.querySelectorAll(".abas button").forEach(function (b) {
    b.addEventListener("click", function () {
      var aba = b.getAttribute("data-aba");
      document.querySelectorAll(".abas button").forEach(function (x) { x.classList.toggle("ativo", x === b); });
      $("aba-faturas").hidden = aba !== "faturas";
      $("aba-pagamentos").hidden = aba !== "pagamentos";
    });
  });

  document.querySelectorAll("[data-utc]").forEach(function (el) {
    var d = new Date(el.getAttribute("data-utc").replace(" ", "T") + "Z");
    if (!isNaN(d.getTime())) el.textContent = d.toLocaleString("pt-BR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
  });

  renderCats(); renderServicos();
})();
</script>
</body>
</html>
"""


ESCOLHER_EMPRESA_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0F6E56">
<meta name="csrf-token" content="{{ csrf_token() }}">
<title>Escolher empresa</title>
<style>
/*BASE*/
body { min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 20px; }
.caixa { width: 100%; max-width: 420px; background: var(--card); border: 1px solid var(--borda); border-radius: 16px; padding: 24px; }
h1 { margin: 0 0 14px; font-size: 20px; }
.emp { display: flex; width: 100%; justify-content: space-between; align-items: center; gap: 10px; margin-top: 10px; padding: 13px 14px; border: 1px solid var(--borda); border-radius: 12px; background: var(--campo); cursor: pointer; font-size: 15px; }
.emp small { color: var(--txt2); }
</style>
</head>
<body>
<div class="caixa">
  <h1>Escolha a empresa</h1>
  {% for e in empresas %}
  <form method="POST" action="{{ url_for('escolher_empresa') }}">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
    <input type="hidden" name="empresa_id" value="{{ e[0] }}">
    <button class="emp" type="submit"><strong>{{ e[1] }}</strong><small>{{ e[2] }}</small></button>
  </form>
  {% endfor %}
  <p style="margin-top:16px"><a href="{{ url_for('logout') }}" style="color:var(--txt2)">Sair</a></p>
</div>
</body>
</html>
"""


ADMIN_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0F6E56">
<meta name="csrf-token" content="{{ csrf_token() }}">
<title>Administração</title>
<style>
/*BASE*/
.pagina { max-width: 720px; margin: 0 auto; padding: 0 0 40px; }
.conteudo { padding: 14px; }
.cartao { background: var(--card); border: 1px solid var(--borda); border-radius: 14px; padding: 16px; margin-bottom: 14px; }
h2 { font-size: 17px; margin: 0 0 12px; font-weight: 600; }
label { display: block; font-size: 13px; color: var(--txt2); margin: 12px 0 5px; }
input, select { width: 100%; padding: 11px 12px; border: 1px solid var(--borda); background: var(--campo); border-radius: 10px; font-size: 16px; }
.btn { display: block; width: 100%; text-align: center; padding: 12px; border-radius: 10px; border: 1px solid var(--borda); background: var(--campo); font-size: 15px; font-weight: 600; cursor: pointer; margin-top: 12px; }
.btn.prim { background: var(--verde); border-color: var(--verde); color: #fff; }
.msg-ok { background: var(--ok-bg); color: var(--ok-txt); padding: 11px 14px; border-radius: 10px; margin-bottom: 14px; font-size: 14px; }
.linha { display: flex; gap: 8px; align-items: center; justify-content: space-between; flex-wrap: wrap; padding: 10px 0; border-top: 1px solid var(--borda); }
.linha:first-of-type { border-top: 0; }
.linha form { display: flex; gap: 6px; align-items: center; margin: 0; }
.linha select { width: auto; padding: 8px; font-size: 14px; }
.linha .btn { margin: 0; padding: 8px 12px; font-size: 13px; width: auto; }
.mut { color: var(--txt2); font-size: 13px; }
</style>
</head>
<body>
<div class="pagina">
  <div class="topo">
    <strong>Administração</strong>
    <div class="topo-acoes">
      <a href="{{ url_for('index') }}">⌂ Painel</a>
      <a href="{{ url_for('logout') }}">Sair</a>
    </div>
  </div>
  <div class="conteudo">
    {% if aviso %}<div class="msg-ok">{{ aviso }}</div>{% endif %}

    <div class="cartao">
      <h2>Empresa atual</h2>
      <div><strong>{{ empresa_nome }}</strong> <span class="mut">· {{ empresa_info[0] }} · plano {{ empresa_info[1] }} · assinatura {{ empresa_info[2] }}{% if empresa_info[3] %} · teste até {{ empresa_info[3] }}{% endif %}</span></div>
      {% if varias_empresas %}
      <form method="POST" action="{{ url_for('trocar_empresa') }}" style="margin-top:12px">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
        <label>Trocar para</label>
        <select name="empresa_id">{% for e in minhas_empresas %}<option value="{{ e[0] }}">{{ e[1] }} ({{ e[2] }})</option>{% endfor %}</select>
        <button class="btn" type="submit">Trocar empresa</button>
      </form>
      {% endif %}
    </div>

    <div class="cartao">
      <h2>Usuários desta empresa</h2>
      {% for u in usuarios %}
      <div class="linha">
        <div><strong>{{ u[2] or u[1] }}</strong> <span class="mut">({{ u[1] }}){% if not u[4] %} · desativado{% endif %}</span></div>
        <form method="POST" action="{{ url_for('admin_alterar_vinculo') }}">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
          <input type="hidden" name="usuario_id" value="{{ u[0] }}">
          <select name="papel">{% for p in papeis %}<option value="{{ p }}" {% if p == u[3] %}selected{% endif %}>{{ p }}</option>{% endfor %}</select>
          <select name="ativo"><option value="1" {% if u[4] %}selected{% endif %}>ativo</option><option value="0" {% if not u[4] %}selected{% endif %}>desativado</option></select>
          <button class="btn" type="submit">Salvar</button>
        </form>
      </div>
      {% endfor %}
    </div>

    <form method="POST" action="{{ url_for('admin_criar_usuario') }}" class="cartao" autocomplete="off">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      <h2>Novo usuário</h2>
      <label>Usuário (login)</label><input name="usuario" required>
      <label>Nome</label><input name="nome">
      <label>Senha (mínimo 8 caracteres)</label><input name="senha" type="password" required minlength="8">
      <label>Papel</label>
      <select name="papel">{% for p in papeis %}<option value="{{ p }}" {% if p == 'atendente' %}selected{% endif %}>{{ p }}</option>{% endfor %}</select>
      <button class="btn prim" type="submit">Criar usuário</button>
      <p class="mut">dono/admin: tudo · atendente: conversas e cobranças · leitura: só visualizar.</p>
    </form>

    <form method="POST" action="{{ url_for('conta_senha') }}" class="cartao" autocomplete="off">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      <h2>Minha senha</h2>
      <label>Senha atual</label><input name="senha_atual" type="password" required>
      <label>Nova senha (mínimo 8 caracteres)</label><input name="senha_nova" type="password" required minlength="8">
      <button class="btn" type="submit">Trocar minha senha</button>
    </form>

    {% if eh_superadmin %}
    <div class="cartao">
      <h2>Todas as empresas (somente superadmin)</h2>
      {% for e in empresas_todas %}
      <div class="linha"><div><strong>{{ e[1] }}</strong> <span class="mut">#{{ e[0] }} · {{ e[2] }} · {{ e[3] }} · {{ e[4] }}{% if not e[5] %} · inativa{% endif %}</span></div></div>
      {% endfor %}
    </div>
    <form method="POST" action="{{ url_for('admin_criar_empresa') }}" class="cartao" autocomplete="off">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      <h2>Nova empresa</h2>
      <label>Nome da empresa</label><input name="nome" required>
      <label>Segmento</label>
      <select name="segmento">{% for s in segmentos %}<option value="{{ s }}">{{ s }}</option>{% endfor %}</select>
      <button class="btn prim" type="submit">Criar empresa (teste de 14 dias)</button>
      <p class="mut">Você vira dono da nova empresa. WhatsApp, Mercado Pago e Gemini próprios serão ligados na próxima etapa.</p>
    </form>
    <form method="POST" action="{{ url_for('admin_vincular') }}" class="cartao" autocomplete="off">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      <h2>Vincular usuário existente a uma empresa</h2>
      <label>Usuário (login)</label><input name="usuario" required>
      <label>Empresa</label>
      <select name="empresa_id">{% for e in empresas_todas %}<option value="{{ e[0] }}">{{ e[1] }}</option>{% endfor %}</select>
      <label>Papel</label>
      <select name="papel">{% for p in papeis %}<option value="{{ p }}">{{ p }}</option>{% endfor %}</select>
      <button class="btn" type="submit">Vincular</button>
    </form>
    {% endif %}
  </div>
</div>
</body>
</html>
"""

LOGIN_TEMPLATE = LOGIN_TEMPLATE.replace("/*BASE*/", BASE_CSS)
DASHBOARD_TEMPLATE = DASHBOARD_TEMPLATE.replace("/*BASE*/", BASE_CSS)
CHAT_TEMPLATE = CHAT_TEMPLATE.replace("/*BASE*/", BASE_CSS)
COBRANCAS_TEMPLATE = COBRANCAS_TEMPLATE.replace("/*BASE*/", BASE_CSS)
# (correção) estas duas telas também precisam do CSS base
ESCOLHER_EMPRESA_TEMPLATE = ESCOLHER_EMPRESA_TEMPLATE.replace("/*BASE*/", BASE_CSS)
ADMIN_TEMPLATE = ADMIN_TEMPLATE.replace("/*BASE*/", BASE_CSS)

# ---------------------------------------------------------------------------
# VISUAL NOVO DO APLICATIVO: início novo, menu inferior em todas as telas do painel
# e aplicativo instalável (as rotas novas entram por rotas_app.instalar_gancho()).
# ---------------------------------------------------------------------------
import templates_app as _app_visual
import rotas_app as _rotas_app

DASHBOARD_TEMPLATE = _app_visual.HOME_TEMPLATE
CHAT_TEMPLATE = _app_visual.injetar_navegacao(CHAT_TEMPLATE)
COBRANCAS_TEMPLATE = _app_visual.injetar_navegacao(COBRANCAS_TEMPLATE)
ADMIN_TEMPLATE = _app_visual.injetar_navegacao(ADMIN_TEMPLATE)
_rotas_app.instalar_gancho()
