-- Integridade multiempresa: nenhuma FK pode atravessar o limite de tenant.
-- A migração 004 criou FKs por ID; estas chaves compostas reforçam empresa_id + registro.
CREATE UNIQUE INDEX IF NOT EXISTS uq_clientes_empresa_id_id ON public.clientes(empresa_id,id);
CREATE UNIQUE INDEX IF NOT EXISTS uq_funis_empresa_id_id ON public.funis_venda(empresa_id,id);
CREATE UNIQUE INDEX IF NOT EXISTS uq_etapas_empresa_id_id ON public.etapas_funil(empresa_id,id);
CREATE UNIQUE INDEX IF NOT EXISTS uq_etiquetas_empresa_id_id ON public.etiquetas(empresa_id,id);
CREATE UNIQUE INDEX IF NOT EXISTS uq_campanhas_empresa_id_id ON public.campanhas(empresa_id,id);
CREATE UNIQUE INDEX IF NOT EXISTS uq_agentes_empresa_id_id ON public.agentes_ia(empresa_id,id);
CREATE UNIQUE INDEX IF NOT EXISTS uq_fluxos_empresa_id_id ON public.fluxos_automacao(empresa_id,id);
CREATE UNIQUE INDEX IF NOT EXISTS uq_produtos_empresa_id_id ON public.produtos_catalogo(empresa_id,id);
CREATE UNIQUE INDEX IF NOT EXISTS uq_pedidos_empresa_id_id ON public.pedidos(empresa_id,id);
CREATE UNIQUE INDEX IF NOT EXISTS uq_ordens_empresa_id_id ON public.ordens_servico(empresa_id,id);
CREATE UNIQUE INDEX IF NOT EXISTS uq_usuarios_empresas_empresa_usuario ON public.usuarios_empresas(empresa_id,usuario_id);

ALTER TABLE public.etapas_funil
 ADD CONSTRAINT fk_etapas_funil_tenant FOREIGN KEY (empresa_id,funil_id)
 REFERENCES public.funis_venda(empresa_id,id) ON DELETE CASCADE;
ALTER TABLE public.oportunidades
 ADD CONSTRAINT fk_oportunidades_cliente_tenant FOREIGN KEY (empresa_id,cliente_id)
 REFERENCES public.clientes(empresa_id,id) ON DELETE SET NULL (cliente_id),
 ADD CONSTRAINT fk_oportunidades_funil_tenant FOREIGN KEY (empresa_id,funil_id)
 REFERENCES public.funis_venda(empresa_id,id) ON DELETE SET NULL (funil_id),
 ADD CONSTRAINT fk_oportunidades_etapa_tenant FOREIGN KEY (empresa_id,etapa_id)
 REFERENCES public.etapas_funil(empresa_id,id) ON DELETE SET NULL (etapa_id),
 ADD CONSTRAINT fk_oportunidades_responsavel_tenant FOREIGN KEY (empresa_id,responsavel_id)
 REFERENCES public.usuarios_empresas(empresa_id,usuario_id) ON DELETE SET NULL (responsavel_id);
ALTER TABLE public.atividades_cliente
 ADD CONSTRAINT fk_atividades_cliente_tenant FOREIGN KEY (empresa_id,cliente_id)
 REFERENCES public.clientes(empresa_id,id) ON DELETE CASCADE,
 ADD CONSTRAINT fk_atividades_usuario_tenant FOREIGN KEY (empresa_id,usuario_id)
 REFERENCES public.usuarios_empresas(empresa_id,usuario_id) ON DELETE SET NULL (usuario_id);
ALTER TABLE public.clientes_etiquetas
 ADD CONSTRAINT fk_clientes_etiquetas_cliente_tenant FOREIGN KEY (empresa_id,cliente_id)
 REFERENCES public.clientes(empresa_id,id) ON DELETE CASCADE,
 ADD CONSTRAINT fk_clientes_etiquetas_etiqueta_tenant FOREIGN KEY (empresa_id,etiqueta_id)
 REFERENCES public.etiquetas(empresa_id,id) ON DELETE CASCADE;
ALTER TABLE public.notas_conversa
 ADD CONSTRAINT fk_notas_conversa_usuario_tenant FOREIGN KEY (empresa_id,usuario_id)
 REFERENCES public.usuarios_empresas(empresa_id,usuario_id) ON DELETE SET NULL (usuario_id);
ALTER TABLE public.equipe_atribuicoes
 ADD CONSTRAINT fk_equipe_usuario_tenant FOREIGN KEY (empresa_id,usuario_id)
 REFERENCES public.usuarios_empresas(empresa_id,usuario_id) ON DELETE CASCADE,
 ADD CONSTRAINT fk_equipe_atribuido_por_tenant FOREIGN KEY (empresa_id,atribuido_por)
 REFERENCES public.usuarios_empresas(empresa_id,usuario_id) ON DELETE SET NULL (atribuido_por);
ALTER TABLE public.campanhas
 ADD CONSTRAINT fk_campanhas_criada_por_tenant FOREIGN KEY (empresa_id,criada_por)
 REFERENCES public.usuarios_empresas(empresa_id,usuario_id) ON DELETE SET NULL (criada_por);
ALTER TABLE public.base_conhecimento
 ADD CONSTRAINT fk_base_conhecimento_usuario_tenant FOREIGN KEY (empresa_id,criado_por)
 REFERENCES public.usuarios_empresas(empresa_id,usuario_id) ON DELETE SET NULL (criado_por);
ALTER TABLE public.agentes_ia_ferramentas
 ADD CONSTRAINT fk_agentes_ferramentas_agente_tenant FOREIGN KEY (empresa_id,agente_id)
 REFERENCES public.agentes_ia(empresa_id,id) ON DELETE CASCADE;
ALTER TABLE public.execucoes_ia
 ADD CONSTRAINT fk_execucoes_ia_agente_tenant FOREIGN KEY (empresa_id,agente_id)
 REFERENCES public.agentes_ia(empresa_id,id) ON DELETE SET NULL (agente_id),
 ADD CONSTRAINT fk_execucoes_ia_aprovador_tenant FOREIGN KEY (empresa_id,aprovado_por)
 REFERENCES public.usuarios_empresas(empresa_id,usuario_id) ON DELETE SET NULL (aprovado_por);
ALTER TABLE public.fluxos_automacao
 ADD CONSTRAINT fk_fluxos_criado_por_tenant FOREIGN KEY (empresa_id,criado_por)
 REFERENCES public.usuarios_empresas(empresa_id,usuario_id) ON DELETE SET NULL (criado_por);
ALTER TABLE public.execucoes_automacao
 ADD CONSTRAINT fk_execucoes_automacao_fluxo_tenant FOREIGN KEY (empresa_id,fluxo_id)
 REFERENCES public.fluxos_automacao(empresa_id,id) ON DELETE CASCADE;
ALTER TABLE public.projetos
 ADD CONSTRAINT fk_projetos_cliente_tenant FOREIGN KEY (empresa_id,cliente_id)
 REFERENCES public.clientes(empresa_id,id) ON DELETE SET NULL (cliente_id),
 ADD CONSTRAINT fk_projetos_os_tenant FOREIGN KEY (empresa_id,ordem_servico_id)
 REFERENCES public.ordens_servico(empresa_id,id) ON DELETE SET NULL (ordem_servico_id);
ALTER TABLE public.chamados_suporte
 ADD CONSTRAINT fk_chamados_cliente_tenant FOREIGN KEY (empresa_id,cliente_id)
 REFERENCES public.clientes(empresa_id,id) ON DELETE SET NULL (cliente_id),
 ADD CONSTRAINT fk_chamados_responsavel_tenant FOREIGN KEY (empresa_id,responsavel_id)
 REFERENCES public.usuarios_empresas(empresa_id,usuario_id) ON DELETE SET NULL (responsavel_id);
ALTER TABLE public.pedidos
 ADD CONSTRAINT fk_pedidos_cliente_tenant FOREIGN KEY (empresa_id,cliente_id)
 REFERENCES public.clientes(empresa_id,id) ON DELETE SET NULL (cliente_id);
ALTER TABLE public.itens_pedido
 ADD CONSTRAINT fk_itens_pedido_pedido_tenant FOREIGN KEY (empresa_id,pedido_id)
 REFERENCES public.pedidos(empresa_id,id) ON DELETE CASCADE,
 ADD CONSTRAINT fk_itens_pedido_produto_tenant FOREIGN KEY (empresa_id,produto_id)
 REFERENCES public.produtos_catalogo(empresa_id,id) ON DELETE SET NULL (produto_id);
ALTER TABLE public.assinaturas_clientes
 ADD CONSTRAINT fk_assinaturas_cliente_tenant FOREIGN KEY (empresa_id,cliente_id)
 REFERENCES public.clientes(empresa_id,id) ON DELETE CASCADE;
