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
        ):
            self.assertIn(f'@app.route("{path}"', routes)
            self.assertIn(f'"{endpoint}"', routes)
        for module in ("oportunidades", "projetos", "chamados", "conhecimento", "automacoes"):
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

if __name__ == "__main__":
    unittest.main()
