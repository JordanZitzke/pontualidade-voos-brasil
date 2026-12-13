# Plan — Pontualidade dos voos domésticos no Brasil

Primeira etapa do fluxo **PACE** (Plan, Analyze, Construct, Execute).
Aqui fica o que foi decidido **antes** de olhar os dados: o problema, quem decide, a métrica e as hipóteses.

## 1. Problema de negócio

| | |
|---|---|
| **Dor** | Os voos que a empresa compra hoje, nos horários de sempre, têm atrasado e feito funcionários perderem compromissos. |
| **Decisor** | Gestor de viagens corporativas. |
| **Ação** | Decidir qual **companhia**, **horário** e **aeroporto** comprar nas rotas principais. |
| **Hoje** | Decide pelo menor preço e pelo costume. |
| **Evidência** | Comparar a taxa de pontualidade e de cancelamento de cada combinação nas rotas principais, para escolher a opção mais confiável pelo preço que aceita pagar. |

## 2. Pergunta SMART

> Nas rotas domésticas de maior movimento, entre janeiro e outubro de 2026, quais combinações de **companhia × faixa de horário × aeroporto** têm a maior taxa de pontualidade na chegada, para orientar a política de compra de passagens corporativas?

| Letra | Onde está na pergunta |
|---|---|
| **S**pecific (específica) | Rotas domésticas de maior movimento; companhia, horário e aeroporto |
| **M**easurable (mensurável) | Taxa de pontualidade na chegada |
| **A**ction-oriented (orientada à ação) | Política de compra de passagens |
| **R**elevant (relevante) | Compromissos perdidos por atraso |
| **T**ime-bound (com prazo) | Janeiro a outubro de 2026 |

## 3. Métricas

**Métrica principal — taxa de pontualidade na chegada**

```
pontualidade = voos que chegaram com atraso ≤ 15 min ÷ voos programados
```

- **Chegada, não partida:** para quem viaja, o custo é chegar tarde ao compromisso; um voo pode sair atrasado e recuperar tempo no ar.
- **15 minutos:** padrão internacional de pontualidade (*on-time performance*), o que permite comparar com outros estudos. A classificação da ANAC na base usa 30 min; o limite de 30 min entra como **análise de sensibilidade** (decisão 16).
- **Cancelamentos:** decisão por **análise de sensibilidade**: calcular com e sem cancelamentos e verificar se o ranking muda (ver `decisoes.md`).

**Métricas de apoio**

- % de voos com atraso > 60 min (gravidade).
- Taxa de cancelamento.

**Baseline:** pontualidade média **da rota**. Cada opção é comparada com a média da própria rota.

## 4. Hipóteses

Afirmações testáveis. Podem ser confirmadas ou derrubadas pelos dados.

- **H1 — horário:** voos que partem cedo (antes das 9h) são mais pontuais que voos à tarde e à noite, porque o atraso se acumula ao longo do dia (efeito cascata).
- **H2 — companhia:** na mesma rota e faixa de horário, a diferença de pontualidade entre companhias é maior que a variação natural de um mês para outro.
- **H3 — aeroporto:** em cidades com dois aeroportos (São Paulo: Congonhas × Guarulhos; Rio: Santos Dumont × Galeão), a pontualidade muda conforme o aeroporto.

**Variável de controle:** mês e sazonalidade (férias e períodos de chuva podem afetar todas as companhias ao mesmo tempo).

## 5. Recorte

- **Entra:** voos regulares domésticos de passageiros nas 10 rotas entre capitais com mais voos (definidas na exploração dos dados).
- **Fica de fora:** voos internacionais, de carga e fretamentos.
- **Período:** janeiro a outubro de 2026 (último mês publicado pela ANAC na coleta). Dados de outros anos não entram na análise; só podem ser consultados para conferir correções em dados de 2026.

## 6. Dados

- **Fonte:** ANAC — base VRA (Voo Regular Ativo), um CSV por mês em `https://siros.anac.gov.br/siros/registros/diversos/vra/<ano>/VRA_<ano>_<mês>.csv` (UTF-8, separador `;`, ~25 MB/mês). Licença CC-BY. Download: `pipeline/download_vra.py`.

## 7. Limitações conhecidas

- A base não tem **preço da passagem**: a análise mostra confiabilidade; o gestor pesa contra o preço.
- O resultado descreve o passado; mudanças de malha das companhias podem alterar o cenário.
- **Um ano só, sem novembro e dezembro:** cada mês aparece uma vez, então não dá para separar o efeito da estação do efeito de 2026; a alta temporada de fim de ano fica de fora.

## 8. Critério de sucesso do projeto

O gestor escolhe uma rota no dashboard e, em menos de 30 segundos, vê as opções ordenadas da mais à menos confiável, com a recomendação escrita.
