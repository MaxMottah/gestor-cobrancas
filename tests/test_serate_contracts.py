import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class SerateMigrationContractTests(unittest.TestCase):
    def read(self, path):
        return (ROOT / path).read_text(encoding="utf-8")

    def test_client_and_service_tables_are_tenant_scoped(self):
        clients = self.read("migrations/20261206_001_crm_clientes.sql").lower()
        services = self.read("migrations/20261206_002_servicos_empresa.sql").lower()
        for sql, table in ((clients, "clientes"), (services, "servicos_empresa")):
            self.assertIn(f"create table if not exists public.{table}", sql)
            self.assertIn("empresa_id bigint not null references public.empresas(id)", sql)
            self.assertIn("enable row level security", sql)
            self.assertIn("revoke all on table", sql)

    def test_operational_tables_have_tenant_scope_and_rls(self):
        sql = self.read("migrations/20261206_003_operacao_comercial.sql").lower()
        for table in ("orcamentos", "orcamento_itens", "ordens_servico", "tarefas", "agenda_compromissos"):
            self.assertIn(f"'{table}'", sql)
            self.assertIn(f"public.{table}", sql)
        self.assertIn("enable row level security", sql)
        self.assertIn("revoke all on table", sql)

    def test_new_post_forms_use_the_existing_session_csrf_token(self):
        routes = self.read("rotas_app.py")
        self.assertIn('csrf = ns["csrf_token"]()', routes)
        self.assertIn('name="csrf_token" value="{{csrf}}"', routes)
        self.assertIn('name="csrf_token" value="\' + csrf + \'"', routes)
        self.assertNotIn("from flask_wtf.csrf import generate_csrf", routes)

    def test_routes_filter_by_active_company(self):
        routes = self.read("rotas_app.py")
        for path in ("/clientes", "/servicos", "/orcamentos", "/ordens-servico", "/tarefas", "/agenda"):
            self.assertIn(f'@app.route("{path}"', routes)
        self.assertIn("WHERE empresa_id=%s", routes)
        self.assertIn("def tarefa_status_app(ctx,ns,tarefa_id):", routes)
        self.assertIn("def orcamento_status_app(ctx,ns,numero):", routes)

if __name__ == "__main__":
    unittest.main()
