import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class IntegratedPlatformSchemaTests(unittest.TestCase):
    def test_integrated_platform_migration_is_additive_and_tenant_scoped(self):
        sql = (ROOT / "migrations/20261206_004_plataforma_integrada.sql").read_text(encoding="utf-8").lower()
        expected = (
            "funis_venda", "etapas_funil", "oportunidades", "atividades_cliente",
            "etiquetas", "clientes_etiquetas", "notas_conversa", "equipe_atribuicoes",
            "respostas_rapidas", "consentimentos_contato", "campanhas", "campanha_destinatarios",
            "base_conhecimento", "agentes_ia", "agentes_ia_ferramentas", "execucoes_ia",
            "fluxos_automacao", "execucoes_automacao", "projetos", "chamados_suporte",
            "produtos_catalogo", "pedidos", "itens_pedido", "assinaturas_clientes",
            "campos_personalizados",
        )
        for table in expected:
            self.assertIn(f"public.{table}", sql)
            self.assertIn(f"'{table}'", sql)
        self.assertIn("empresa_id bigint not null references public.empresas(id)", sql)
        self.assertIn("enable row level security", sql)
        self.assertIn("revoke all on table", sql)
        self.assertNotIn("drop table", sql)
        self.assertNotIn("truncate", sql)

if __name__ == "__main__":
    unittest.main()
