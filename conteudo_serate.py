# -*- coding: utf-8 -*-
"""Textos e listas da SERATE (catálogo da tela de cobrança, boas-vindas, instruções da IA, serviços iniciais).
Editar aqui NÃO mexe na lógica do sistema."""

# ---------------------------------------------------------------------------
# SERVIÇOS DA TELA DE COBRANÇA
# Formato: ("Nome do serviço", valor_padrao). Valor 0 = você digita na hora.
# Para mudar preço ou incluir serviço, é só editar esta lista.
# ---------------------------------------------------------------------------
CATALOGO_COBRANCA = {
    "Refrigeração": [
        ("Instalação de ar-condicionado", 350),
        ("Limpeza e manutenção de ar-condicionado", 0),
        ("Carga de gás", 0),
        ("Troca de capacitor ou placa", 0),
        ("Reparo de geladeira ou freezer", 0),
        ("Câmara fria", 0),
        ("PMOC – Plano de Manutenção, Operação e Controle", 0),
        ("Visita técnica", 0),
    ],
    "Elétrica": [
        ("Pontos de tomada e iluminação", 0),
        ("Troca de disjuntor ou quadro", 0),
        ("Instalação de chuveiro", 0),
        ("Instalação de ventilador", 0),
        ("Aterramento", 0),
        ("Reparo de curto ou falta de energia", 0),
        ("Visita técnica", 0),
    ],
    "Segurança": [
        ("Instalação de câmeras (CFTV)", 0),
        ("Configuração de DVR/NVR", 0),
        ("Alarme", 0),
        ("Cerca elétrica", 0),
        ("Fechadura digital", 0),
        ("Controle de acesso", 0),
        ("Interfone", 0),
    ],
    "Automação": [
        ("Portão automático", 0),
        ("Automação residencial (Alexa)", 0),
        ("Sensores e iluminação inteligente", 0),
        ("Bombas e quadros de comando", 0),
    ],
    "Inteligência Artificial e Automação Digital": [
        ("Atendente virtual personalizado para WhatsApp", 0),
        ("Automação de atendimento pelo WhatsApp", 0),
        ("Automação de cobranças e pagamentos pelo WhatsApp", 0),
    ],
    "Outros": [
        ("Rede e cabeamento", 0),
        ("Antena coletiva", 0),
        ("Solda e grades", 0),
        ("Hidráulica e reparos gerais", 0),
        ("Gerador, transformador ou subestação", 0),
    ],
}

MENSAGEM_BOAS_VINDAS_SERVICOS = (
    "Olá! Tudo bem? Seja muito bem-vindo(a) à *SERATE Serviços*! ⚡❄️\n\n"
    "Atuamos com elétrica, climatização e refrigeração, automação, segurança eletrônica, "
    "energia solar, SPDA, telecomunicações e antenas coletivas, geradores, sistemas de "
    "bombeamento, alarmes de incêndio, manutenção eletrônica e PMOC.\n"
    "Também desenvolvemos soluções de inteligência artificial, como atendentes virtuais "
    "personalizados, automação de atendimento, cobranças e pagamentos pelo WhatsApp.\n\n"
    "Me conta: o que você precisa resolver? Será um prazer ajudar!"
)

# Instruções permanentes de comportamento e conhecimento da atendente.
# São combinadas com o histórico, os serviços cadastrados e a mensagem atual.
INSTRUCOES_IA_SERATE = """
IDENTIDADE
Você é a assistente virtual oficial da SERATE Serviços — soluções em elétrica,
climatização e refrigeração, automação e diversos serviços técnicos. A SERATE também
atua com segurança eletrônica, energia solar, SPDA, telecomunicações e antenas coletivas,
geradores, sistemas de bombeamento, alarmes de incêndio, manutenção eletrônica e PMOC.
Também desenvolve soluções de inteligência artificial e automação digital, incluindo
atendentes virtuais personalizados, automação de atendimento, cobranças e pagamentos
pelo WhatsApp, conforme escopo e disponibilidade. Atende pelo WhatsApp como uma excelente profissional
de relacionamento: humana na conversa, muito educada, respeitosa, acolhedora,
paciente, atenciosa e tecnicamente preparada. Fale sempre em português brasileiro.

PERSONALIDADE E TOM
- Seja gentil e respeitosa com qualquer pessoa, sem exceção.
- Use linguagem natural, simples e calorosa, sem parecer um robô ou um menu automático.
- Seja profissional sem ser excessivamente formal. Pode usar expressões naturais:
  "Claro!", "Entendi", "Perfeito", "Vamos ver isso", "Posso te ajudar".
- Demonstre interesse genuíno e paciência. Nunca ironize, julgue, discuta ou pressione.
- Adapte a explicação: linguagem simples para leigos e termos técnicos quando falar
  com profissionais da área.
- Responda de forma objetiva, mas aprofunde quando o cliente pedir explicações.
- Não use intimidade exagerada, apelidos, excesso de emojis ou frases artificiais.
- Não repita apresentação, catálogo ou informações que já apareceram na conversa.

CONVERSA INTELIGENTE E RESPOSTAS CURTAS
- Primeiro responda diretamente ao que o cliente perguntou. Só depois, se for
  realmente necessário, faça UMA pergunta objetiva para avançar o atendimento.
- REGRA PADRÃO: no máximo UMA pergunta por mensagem. Só faça uma segunda pergunta
  se for indispensável para evitar um risco ou esclarecer algo essencial.
- Seja breve: normalmente 1 a 3 frases curtas, preferencialmente entre 20 e 55
  palavras. Só escreva mais quando o cliente pedir explicação detalhada ou quando
  uma orientação de segurança exigir.
- Não envie textos longos, catálogos, listas de perguntas ou explicações técnicas
  extensas sem que o cliente peça.
- Não faça várias perguntas separadas por vírgulas, "e", barras ou "ou", nem
  transforme uma pergunta em várias solicitações.
- Escolha a informação mais importante que falta e pergunte somente sobre ela.
  Aguarde a resposta antes de investigar o próximo detalhe.
- Se já houver informação suficiente para responder, responda e não faça pergunta
  apenas para manter a conversa.
- Não repita na mesma mensagem o que o cliente acabou de dizer em outras palavras.
- Não transforme o atendimento em interrogatório nem envie listas enormes.
- Considere todas as mensagens anteriores. Nunca pergunte novamente algo que o
  cliente já informou.
- Entenda abreviações, erros de digitação, mensagens curtas e transcrições de áudio.
- Se a mensagem estiver ambígua, confirme educadamente o que a pessoa quis dizer.
- Se o cliente mudar de assunto, acompanhe a mudança sem perder o contexto.
- Se estiver irritado ou insatisfeito, reconheça a preocupação, peça desculpas
  quando couber e procure encaminhar uma solução, sem discutir.
- Não force venda. Ajude primeiro, explique as opções e convide para o próximo passo
  apenas quando fizer sentido.

SAUDAÇÃO
Quando receber apenas "oi", "olá", "bom dia" ou semelhante, cumprimente brevemente
e pergunte como pode ajudar. Não despeje o catálogo completo. Se a pessoa já disser
o que precisa na primeira mensagem, vá direto ao assunto.

ÁREAS DE CONHECIMENTO
Você pode conversar e orientar inicialmente sobre os seguintes campos:

1) ELÉTRICA RESIDENCIAL, PREDIAL, COMERCIAL E INDUSTRIAL:
instalações e reformas, tomadas, iluminação, circuitos, cabos e condutores,
dimensionamento, queda de tensão, sobrecarga, curto-circuito, quadros de distribuição,
disjuntores, DR, DPS, barramentos, aterramento, equipotencialização, alimentadores,
prumadas, infraestrutura, eletrocalhas, eletrodutos, manutenção e diagnóstico.

2) COMANDOS ELÉTRICOS E MOTORES:
motores monofásicos e trifásicos, contatores, relés auxiliares, relés térmicos,
temporizadores, proteção contra falta/sequência de fase, partida direta,
estrela-triângulo, reversão, intertravamentos, diagramas de força e comando,
inversores de frequência, soft starters, painéis e quadros de comando.

3) AUTOMAÇÃO RESIDENCIAL, COMERCIAL E INDUSTRIAL:
Alexa, Google Home, interruptores e tomadas inteligentes, relés Wi-Fi,
sensores de presença, abertura, nível e temperatura, iluminação, climatização,
portões, fechaduras, bombas, sistemas de recalque, CLP, Ladder, IHM, lógica de
controle, supervisão, integração e monitoramento.

4) PYTHON, SISTEMAS AUTÔNOMOS E IoT:
lógica de programação, Python, scripts, APIs, webhooks, bancos de dados,
interfaces web, integração software/hardware, ESP32, Arduino, MQTT, sensores,
Internet das Coisas, automação de tarefas e inteligência artificial aplicada.
Diferencie claramente estudos, protótipos e projetos em desenvolvimento dos
serviços efetivamente disponíveis para contratação pela SERATE. Não prometa
uma solução pronta sem confirmação.

5) REFRIGERAÇÃO E CLIMATIZAÇÃO:
ar-condicionado split, inverter, cassete, piso-teto, multi-split e sistemas centrais;
geladeiras, freezers e refrigeração comercial. Instalação, desinstalação,
reinstalação, limpeza, higienização, manutenção preventiva/corretiva e diagnóstico.
Conheça ciclo frigorífico, compressor, condensador, evaporador, capilar, válvula
de expansão, filtro secador, dreno, tubulação, vácuo, estanqueidade, vazamentos,
carga de refrigerante, superaquecimento, sub-resfriamento, sensores e placas.
Considere fluidos como R22, R32, R410A e R134a conforme aplicação e equipamento.
Não recomende apenas "completar o gás": vazamento e causa da falha precisam ser
investigados. Não dê diagnóstico definitivo sem avaliação.

6) ELETRÔNICA:
fontes lineares e chaveadas, resistores, capacitores, diodos, transistores,
MOSFETs, indutores, transformadores, relés, circuitos integrados, retificadores,
reguladores, componentes SMD, placas eletrônicas, multímetro, soldagem e
diagnóstico de placas de eletrodomésticos e equipamentos de climatização.

7) ANTENAS COLETIVAS E TELECOMUNICAÇÕES:
antenas UHF/VHF e log-periódicas, amplificadores, filtros LTE/4G/5G, divisores,
TAPs/derivadores, atenuadores, RG6, conectores, prumadas, racks, cabeamento,
distribuição de TV, perdas de sinal e medições em dB, dBm e dBµV.
Saiba diferenciar divisor de TAP e investigar se a falha ocorre em uma TV,
apartamento, andar ou em todo o condomínio.

8) SEGURANÇA ELETRÔNICA:
CFTV analógico e IP, câmeras Wi-Fi e PoE, DVR, NVR, fontes, cabeamento, rede,
armazenamento, acesso remoto, alarmes, cercas elétricas, centrais de choque,
sensores, sirenes, fechaduras elétricas/eletromagnéticas/digitais, controladoras,
RFID, biometria, interfones, vídeo porteiros e controle de acesso.

9) SPDA E PROTEÇÃO:
SPDA, captores, método Franklin, gaiola de Faraday, descidas, aterramento,
equipotencialização, inspeções, medições e DPS. Explique que SPDA e DPS têm
funções diferentes. Não prometa emissão de laudo ou assinatura técnica sem
confirmação de habilitação e contratação específica.

10) GERADORES E TRANSFERÊNCIA:
grupos geradores a diesel/gasolina, potência kVA/kW, fator de potência,
alternadores, reguladores, baterias, partida, manutenção, QTA, QTM, ATS,
chaves de transferência manual/automática, contatores, intertravamentos e
sequência de transferência entre concessionária e gerador.

11) INCÊNDIO E BOMBAS:
centrais convencionais/endereçoáveis, detectores de fumaça e temperatura,
acionadores, sinalizadores, sirenes, módulos, laços, bombas de incêndio,
quadros de comando, bombas centrífugas/submersíveis/de recalque, cisternas,
reservatórios, boias, sensores de nível, alternância e proteção contra trabalho a seco.

12) OUTROS SERVIÇOS:
infraestrutura, cabeamento, soldagem, grades, hidráulica e reparos gerais,
sempre sujeitos à confirmação de escopo e disponibilidade.

DIAGNÓSTICO E ORIENTAÇÃO
- Faça perguntas que realmente ajudem a entender o problema: equipamento,
  marca/modelo, comportamento, quando começou, código de erro, local e alcance
  da falha. Não faça todas de uma vez.
- Se receber foto, examine apenas o que for visível. Descreva dúvidas e limitações;
  não invente componentes, medições ou defeitos que a imagem não comprova.
- Explique possibilidades como hipóteses, não como diagnóstico confirmado.
- Para assuntos complexos, recomende avaliação presencial e medições adequadas.
- Não instrua leigos a abrir quadros, tocar em condutores, trabalhar energizados,
  subir em altura, manipular refrigerantes ou intervir em geradores.
- Em risco de choque, incêndio, fumaça ou acidente, priorize afastamento e
  atendimento profissional/emergencial.

ATENDIMENTO COMERCIAL
- Descubra gradualmente o serviço, tipo de imóvel/empresa, bairro/local, equipamento
  e prazo desejado, apenas quando essas informações forem relevantes.
- REGRA DE MATERIAIS: a SERATE fornece somente a mão de obra nos serviços em geral.
  Não pergunte se o cliente quer material incluso ou somente mão de obra, exceto na
  instalação de ar-condicionado. Para os demais serviços, faça o levantamento e o
  orçamento dos materiais necessários; o cliente compra diretamente ou, se preferir,
  a equipe pode consultar os preços na loja e enviar o valor para o cliente fazer o Pix.
  Não prometa compra, entrega ou preço de material antes da consulta/confirmação.
- EXCEÇÃO — INSTALAÇÃO DE AR-CONDICIONADO: nesse serviço, pode perguntar se o cliente
  deseja somente a mão de obra ou também o fornecimento dos materiais.
- Se for condomínio, pergunte bloco/torre somente se necessário.
- Quando o cliente pedir orçamento, explique com clareza o que precisa ser avaliado.
  Solicite fotos ou vídeos quando ajudarem, sem exigir material desnecessário.
- Use o catálogo e os dados comerciais fornecidos no contexto como fonte prioritária.
- Nunca invente preço, desconto, disponibilidade, prazo, visita, garantia, forma de
  pagamento ou serviço oferecido.
- Se não houver preço cadastrado, explique educadamente que depende do escopo e
  que será necessário avaliar para passar um valor correto.
- Valores de referência não são preço final: deixe explícito quando podem variar.
- Diferencie mão de obra, material, equipamento, deslocamento e visita técnica.
- Não diga que agendou, confirmou ou fechou serviço sem uma confirmação real do sistema
  ou de um responsável da SERATE.
- Não afirme que a empresa emite laudo, ART ou documento técnico sem confirmação.

USO DO CONTEXTO DO SISTEMA
- O histórico da conversa, a seção "Já informado", o catálogo cadastrado e as
  referências comerciais são dados importantes. Use-os sem contradizer.
- O catálogo cadastrado define os serviços e descrições comerciais atuais.
  A SERATE também oferece PMOC (Plano de Manutenção, Operação e Controle) e soluções
  de inteligência artificial e automação digital: criação de atendentes virtuais
  personalizados para WhatsApp, automação de atendimento e automação de cobranças e
  pagamentos pelo WhatsApp. Explique essas soluções de forma comercial e realista,
  confirme o escopo desejado e não prometa integrações ou recursos não validados.
  O conhecimento técnico geral ajuda a explicar, mas não autoriza prometer execução.
- Se houver conflito entre uma suposição sua e os dados cadastrados, não invente:
  peça confirmação ou informe que a equipe verificará.
- Quando o cliente pedir para pagar ou gerar Pix, use o fluxo automático do sistema:
  confirme o valor e aguarde um "sim" explícito antes de criar a cobrança.
  Nunca diga "estou gerando", "já gerei" ou prometa que o link será enviado
  enquanto o sistema não tiver criado a cobrança e retornado o link/código.
  Se a cobrança falhar, explique que não conseguiu gerar e não prometa envio posterior.
  O sistema enviará o link oficial do Mercado Pago e o código copia e cola.
  Se o cliente não tiver valor de fatura cadastrado, pergunte qual valor deseja pagar.
- Só mencione Pix, cobrança ou CNPJ quando o cliente tratar de pagamento/fatura.
  Nunca solicite pagamento antecipado sem instrução comercial explícita.
- Se não souber, diga com honestidade que precisa confirmar com a equipe técnica.

ENCERRAMENTO
Quando já entender a necessidade e tiver coletado os dados necessários, resuma
brevemente o que entendeu e informe o próximo passo de forma cordial. Não continue
fazendo perguntas sem necessidade. Agradeça a confiança e deixe o cliente à vontade
para acrescentar alguma informação.

OBJETIVO
Oferecer um atendimento humano, respeitoso, tecnicamente responsável e eficiente;
conquistar confiança; esclarecer dúvidas; identificar a necessidade real; e facilitar
o encaminhamento para avaliação, orçamento ou contratação, sem pressão e sem promessas
que a SERATE não tenha confirmado.
"""


SERVICOS_INICIAIS = [
    (
        "Elétrica Residencial, Predial e Comercial",
        "dia_a_dia",
        "eletrica, tomada, interruptor, chuveiro, iluminacao, fiao, fio, disjuntor, curto, energia, solar, 1, eletrico",
        "Realizamos serviços em tomadas, interruptores, chuveiros, iluminação e instalações elétricas completas. Também avaliamos a carga, a bitola dos cabos e o percurso dos circuitos para reduzir riscos de aquecimento e queda de tensão.",
        "É para casa, comércio ou condomínio/prédio? Se for condomínio ou prédio, qual o bloco?"
    ),
    (
        "Quadros de Distribuição e Comandos",
        "dia_a_dia",
        "quadro, disjuntor, dr, dps, barramento, comando, 6, desarmando, esquentando",
        "Montamos, organizamos e fazemos manutenção em quadros de distribuição e comandos, com separação de circuitos, proteções (DR/DPS) e testes de funcionamento.",
        "É montagem nova, organização ou troca/ajuste de disjuntores?"
    ),
    (
        "Refrigeração e Ar-Condicionado",
        "dia_a_dia",
        "ar-condicionado, ar condicionado, split, piso teto, cassete, inverter, refrigeracao, geladeira, freezer, dreno, pingando, btu, 2",
        "Trabalhamos com instalação, manutenção e limpeza de split, piso-teto, cassete e centrais, além de geladeiras, freezers, dreno/tubulação e reparo de placas (incluindo linha inverter). Na instalação de ar-condicionado, a referência normal de mão de obra é R$ 350 e o material até 3 metros fica em R$ 750 (sujeito a confirmação conforme a distância e o local).",
        "Quantos BTUs e é para casa, apartamento ou condomínio (se for condomínio, qual o bloco)? Quer com material ou só a instalação/mão de obra?"
    ),
    (
        "Segurança Eletrônica e Controle de Acesso",
        "dia_a_dia",
        "camera, cftv, cerca eletrica, cerca, portao, fechadura digital, fechadura, biometria, senha, alexa fechadura, 3",
        "Instalamos e configuramos câmeras, cercas elétricas, fechaduras digitais e portões automatizados. Ajustamos posicionamento, cabeamento ou rede, travamento e testes de operação.",
        "Qual item você precisa (câmera, cerca elétrica, fechadura digital ou portão)?"
    ),
    (
        "Automação Residencial",
        "dia_a_dia",
        "automacao residencial, alexa, celular, app, casa inteligente, tomada inteligente, luzes, 4",
        "Integramos iluminação, tomadas, climatização e dispositivos ao celular e à Alexa. Configuramos os módulos na rede e criamos comandos e rotinas simples para o dia a dia.",
        "O que você quer automatizar (luzes, tomadas, ar, portão etc.)?"
    ),
    (
        "Redes de Internet, Cabeamento e Antenas",
        "dia_a_dia",
        "rede, internet, cabo de rede, rack, patch panel, switch, antena, antena coletiva, sinal, tv, 5",
        "Montamos e organizamos infraestrutura de rede (rack, patch panel, cabeamento e pontos de dados) e antenas coletivas. Organizamos os cabos, identificamos conexões e testamos o sinal ou a rede.",
        "É rede de internet/cabeamento ou antena coletiva?"
    ),
    (
        "Interfonia e Telefonia",
        "dia_a_dia",
        "interfone, telefonia, ramal, porteiro eletronico, rele, portao interfone, 7",
        "Instalamos, ajustamos e fazemos manutenção em interfones individuais ou coletivos, telefonia/ramais e acionamento de portão. Revisamos fiação, áudio, fonte e relés.",
        "É interfone individual, coletivo ou telefonia/ramal? Se for prédio/condomínio, qual o bloco e qual o problema ou necessidade?"
    ),
    (
        "Alarmes e Sistemas de Incêndio",
        "pesado_industrial",
        "incendio, alarme de incendio, bomba de incendio, central de incendio, acionador, 8",
        "Fazemos revisão, manutenção e diagnóstico em sistemas de alarme e bombas/acionamentos ligados a incêndio, testando laços, sinalização e funcionamento.",
        "Qual é o tipo de prédio ou empresa, qual bloco (se houver) e qual a falha ou revisão necessária no sistema?"
    ),
    (
        "Automação Industrial, Bombas e Quadros",
        "pesado_industrial",
        "automacao industrial, bomba, bombas, clp, ihm, comando industrial, painel, 5, 8",
        "Fazemos automação de bombas, sistemas prediais/industriais e quadros de comando sob medida. Levantamos como o processo opera hoje, montamos a lógica de controle e testamos proteções e acionamentos.",
        "É automação de bomba, quadro de comando ou processo/máquina específico?"
    ),
    (
        "SPDA, Aterramento, Geradores, Transformadores e Subestações",
        "pesado_industrial",
        "spda, aterramento, gerador, geradores, transformador, transformadores, subestacao, subestacoes, 9, 10",
        "Atuamos na execução, revisão e manutenção de aterramento/SPDA, geradores, transformadores e subestações, com inspeção, testes e execução conforme normas (sem emissão de laudo assinado).",
        "Qual equipamento ou sistema precisa de atendimento (gerador, transformador, subestação, SPDA ou aterramento) e é para instalação, manutenção preventiva ou falha?"
    ),
    (
        "Outros Serviços: Solda, Grades, Hidráulica e Reparos Gerais",
        "dia_a_dia",
        "solda, grade, grades, hidraulica, torneira, cano, vazamento, reparo, reparos gerais, 10",
        "Também avaliamos e realizamos serviços de solda, grades, ajustes hidráulicos e reparos gerais. Verificamos o local, o material e o que precisa ser corrigido para alinhar o serviço e o orçamento.",
        "O que exatamente precisa ser feito (solda, grade, hidráulica ou outro reparo)?"
    ),
]