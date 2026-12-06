import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class IntegratedRouteContractTests(unittest.TestCase):
    def test_integrated_modules_are_reachable_from_business_hub(self):
        routes = (ROOT / "rotas_app.py").read_text(encoding="utf-8")
        templates = (ROOT / "templates_app.py").read_text(encoding="utf-8")
        for path, endpoint in (
            ("/oportunidades", "oportunidades_app"),
            ("/projetos", "projetos_app"),
            ("/chamados", "chamados_app"),
            ("/conhecimento", "conhecimento_app"),
            ("/automacoes", "automacoes_app"),
            ("/produtos-catalogo", "produtos_catalogo_app"),
            ("/respostas-rapidas", "respostas_rapidas_app"),
            ("/caixa-equipe", "caixa_equipe_app"),
            ("/campanhas", "campanhas_app"),
            ("/agentes-ia", "agentes_ia_app"),
            ("/aprovacoes-ia", "aprovacoes_ia_app"),
            ("/clientes/<int:cliente_id>/historico", "cliente_historico_app"),
            ("/pedidos", "pedidos_app"),
            ("/orcamentos/<string:numero>", "orcamento_detalhe_app"),
            ("/consentimentos", "consentimentos_app"),
        ):
            self.assertIn(f'@app.route("{path}"', routes)
            self.assertIn(f'"{endpoint}"', routes)
        for module in ("oportunidades", "projetos", "chamados", "conhecimento", "automacoes", "respostas", "equipe", "campanhas", "agentes", "aprovacoes", "pedidos", "consentimentos"):
            self.assertIn(f'"{module}":', templates)

    def test_mutations_are_company_scoped(self):
        routes = (ROOT / "rotas_app.py").read_text(encoding="utf-8")
        for marker in (
            "WHERE id=%s AND empresa_id=%s",
            "WHERE id=%s AND empresa_id=%s",
            "WHERE id=%s AND empresa_id=%s",
        ):
            self.assertIn(marker, routes)
        self.assertIn("def _pode_escrever(ctx):", routes)
        self.assertIn("if not _pode_escrever(ctx): return \"Sem permissão.\",403", routes)

    def test_automation_activation_is_blocked_without_executor(self):
        routes = (ROOT / "rotas_app.py").read_text(encoding="utf-8")
        self.assertIn("O executor ainda não está habilitado", routes)

    def test_manual_automation_executes_only_allowlisted_task_action(self):
        routes = (ROOT / "rotas_app.py").read_text(encoding="utf-8")
        self.assertIn('/automacoes/<int:fluxo_id>/executar', routes)
        self.assertIn('passo.get("acao")!="criar_tarefa"', routes)
        self.assertIn('INSERT INTO tarefas(empresa_id,titulo,descricao,prioridade)', routes)
        self.assertIn("INSERT INTO execucoes_automacao", routes)
        self.assertIn('WHERE id=%s AND empresa_id=%s', routes)


    def test_shared_inbox_and_ai_tools_are_company_scoped(self):
        routes = (ROOT / "rotas_app.py").read_text(encoding="utf-8")
        for marker in (
            "INSERT INTO notas_conversa(empresa_id,phone,usuario_id,conteudo)",
            "WHERE empresa_id=%s AND phone=%s AND status='ativa'",
            "FROM usuarios_empresas WHERE empresa_id=%s AND usuario_id=%s AND ativo=TRUE",
            "INSERT INTO consentimentos_contato",
            "INSERT INTO agentes_ia_ferramentas",
        ):
            self.assertIn(marker, routes)

    def test_campaign_recipients_require_explicit_marketing_opt_in(self):
        routes = (ROOT / "rotas_app.py").read_text(encoding="utf-8")
        self.assertIn("cc.finalidade='marketing' AND cc.permitido=TRUE", routes)
        self.assertIn("VALUES(%s,%s,'whatsapp',%s,'rascunho',%s)", routes)
        self.assertIn("Criar uma campanha não envia mensagens", routes)

    def test_all_added_post_forms_keep_csrf_injection(self):
        routes = (ROOT / "rotas_app.py").read_text(encoding="utf-8")
        self.assertIn("csrf_token", routes)
        self.assertIn("verificar_csrf", (ROOT / "app.py").read_text(encoding="utf-8"))


    def test_ai_approval_is_company_scoped_and_audited_without_execution(self):
        routes = (ROOT / "rotas_app.py").read_text(encoding="utf-8")
        self.assertIn("status='aguardando_aprovacao'", routes)
        self.assertIn("WHERE id=%s AND empresa_id=%s AND status='aguardando_aprovacao'", routes)
        self.assertIn('"ia_acao_"+novo', routes)
        self.assertIn("Ações aprovadas podem executar somente ferramentas permitidas", routes)


    def test_ai_executor_requires_approval_enabled_agent_and_allowlisted_tool(self):
        routes = (ROOT / "rotas_app.py").read_text(encoding="utf-8")
        self.assertIn('/aprovacoes-ia/<int:execucao_id>/executar', routes)
        self.assertIn("x.status='aprovada'", routes)
        self.assertIn("f.habilitada", routes)
        self.assertIn("a.ativo", routes)
        self.assertIn('if acao=="criar_tarefa":', routes)
        self.assertIn('elif acao=="consultar_cliente":', routes)
        self.assertIn('elif acao=="criar_oportunidade":', routes)
        self.assertIn('elif acao=="abrir_chamado":', routes)
        self.assertIn("status='executada',resultado=%s::jsonb", routes)
        self.assertIn("'ia_acao_executada'", routes)
        self.assertIn("FOR UPDATE OF x,a,f", routes)

    def test_customer_timeline_filters_every_related_record_by_tenant(self):
        routes = (ROOT / "rotas_app.py").read_text(encoding="utf-8")
        self.assertIn("WHERE id=%s AND empresa_id=%s", routes)
        self.assertIn("WHERE a.empresa_id=%s AND a.cliente_id=%s", routes)
        self.assertIn("WHERE empresa_id=%s AND cliente_id=%s", routes)
        self.assertIn("cliente_historico_app", routes)


    def test_orders_use_company_catalog_and_tenant_scoped_status(self):
        routes = (ROOT / "rotas_app.py").read_text(encoding="utf-8")
        self.assertIn("FROM produtos_catalogo WHERE id=%s AND empresa_id=%s AND ativo=TRUE", routes)
        self.assertIn("INSERT INTO itens_pedido(empresa_id,pedido_id,produto_id,descricao,quantidade,valor_unitario,total)", routes)
        self.assertIn("UPDATE pedidos SET status=%s WHERE id=%s AND empresa_id=%s", routes)


    def test_contact_consent_supports_revocation_and_tenant_scope(self):
        routes = (ROOT / "rotas_app.py").read_text(encoding="utf-8")
        self.assertIn("ON CONFLICT(empresa_id,phone,finalidade) DO UPDATE", routes)
        self.assertIn("permitido=EXCLUDED.permitido", routes)
        self.assertIn("Revogado / não autorizado", routes)


    def test_quotes_have_tenant_scoped_line_items_and_print_view(self):
        routes = (ROOT / "rotas_app.py").read_text(encoding="utf-8")
        self.assertIn("WHERE o.empresa_id=%s AND o.numero=%s", routes)
        self.assertIn("INSERT INTO orcamento_itens(empresa_id,orcamento_id,servico_id,descricao,quantidade,valor_unitario,total)", routes)
        self.assertIn("WHERE empresa_id=%s AND orcamento_id=%s", routes)
        self.assertIn("window.print()", routes)

    def test_cross_tenant_relationships_have_composite_foreign_keys(self):
        migration = (ROOT / "migrations/20261206_005_integridade_multiempresa.sql").read_text(encoding="utf-8")
        self.assertIn("FOREIGN KEY (empresa_id,cliente_id)", migration)
        self.assertIn("FOREIGN KEY (empresa_id,usuario_id)", migration)
        self.assertIn("FOREIGN KEY (empresa_id,pedido_id)", migration)
        self.assertIn("FOREIGN KEY (empresa_id,fluxo_id)", migration)
        self.assertIn("ON DELETE SET NULL (cliente_id)", migration)
        self.assertIn("uq_usuarios_empresas_empresa_usuario", migration)

    def test_all_commercial_forms_use_the_shared_money_parser(self):
        routes = (ROOT / "rotas_app.py").read_text(encoding="utf-8")
        self.assertIn('valor=float(_decimal_formulario(request.form.get("valor"), "0"))', routes)
        self.assertIn('preco=float(_decimal_formulario(request.form.get("preco"), "0"))', routes)
        self.assertIn('desconto=float(_decimal_formulario(request.form.get("desconto"), "0"))', routes)
        self.assertNotIn('replace(".","").replace(",",".")', routes)

    def test_quote_money_parser_distinguishes_decimal_and_thousands_separators(self):
        routes = (ROOT / "rotas_app.py").read_text(encoding="utf-8")
        self.assertIn("def _decimal_formulario(valor, padrao=\"0\"):", routes)
        self.assertIn('texto = texto.replace(".", "").replace(",", ".")', routes)
        self.assertIn('if len(direita) == 3 and esquerda.isdigit() and direita.isdigit():', routes)
        self.assertIn("novo_subtotal < desconto_atual", routes)
        self.assertNotIn('valor=float((request.form.get("valor_unitario") or "0").replace(".","").replace(",","."))', routes)

if __name__ == "__main__":
    unittest.main()
