## Plan · Problema e pergunta de negócio

Uma empresa compra passagens pelo menor preço e pelo costume, e os atrasos têm feito funcionários perderem compromissos. Quem decide é o **gestor de viagens corporativas**. A ação dele é escolher **companhia, horário e aeroporto** na hora da compra.

A pergunta: **nas rotas domésticas de maior movimento, entre janeiro e outubro de 2026, quais combinações de companhia × horário × aeroporto chegam no horário com mais frequência?**

- **Métrica:** pontualidade na chegada, ou seja, a fração dos voos programados que chegaram até **15 min** depois do previsto. É o padrão internacional. Medir a chegada importa porque o custo para o viajante é chegar tarde, e um voo pode sair atrasado e recuperar tempo no ar.
- **Cancelado conta como não pontual.** Excluir os cancelamentos faria uma companhia que cancela muito parecer pontual.
- **Hipóteses definidas antes de olhar os dados.** H1: voos cedo são mais pontuais (efeito cascata ao longo do dia). H2: a diferença entre companhias é real, e não variação de um mês para outro. H3: em São Paulo e no Rio, o aeroporto muda a pontualidade.

## Analyze · Dados e limpeza

- **Fonte:** ANAC, base Voo Regular Ativo (VRA), com 10 arquivos mensais (jan a out/2026) e **852.373 linhas**. Um script baixa os arquivos e guarda o tamanho e o hash SHA-256 de cada um, porque a ANAC republica meses antigos com correções.
- **Pipeline em PostgreSQL (Docker)**, em três camadas: `raw` (carga com `COPY`), `staging` (tipos, nomes e limpeza) e `marts` (tabela agregada para a análise).
- **Funil de limpeza:** ficaram **657.919 voos** (77,2%). Quase tudo o que saiu é corte de **escopo** (internacionais, cargueiros e voos não regulares). Só **7 linhas** saíram por problema de qualidade (duplicatas).
- **Atrasos extremos** (104 voos) foram **mantidos e marcados**: como a métrica é binária, um atraso de 20 h conta como um voo atrasado e não distorce a taxa.
- **Rota = par de capitais com sentido.** Uma tabela de-para liga cada aeroporto à capital que ele atende (Guarulhos e Congonhas → São Paulo). As **10 rotas com mais voos** somam **193.618 voos**, 44,1% dos voos entre capitais.
- **O mart guarda contagens, não percentuais.** Qualquer agrupamento vira soma ÷ soma: tirar a média de percentuais dá resultado errado quando os grupos têm tamanhos diferentes.

## Construct · Método

- **H1 (horário):** pontualidade por faixa de partida com IC 95%, e a verificação de que o padrão se repete em cada sentido de rota.
- **H2 (companhia) — comparação pareada.** Comparar a taxa geral de cada companhia mistura tudo: uma companhia que voa mais à noite "leva a culpa" do horário. Por isso comparei companhias só no **mesmo mês, rota e faixa de horário**, com pelo menos 20 voos de cada uma. Se fossem iguais, cada uma venceria ~50% dessas comparações.
- **H3 (aeroporto):** a mesma comparação pareada, mas **dentro da mesma companhia**, para isolar o efeito do aeroporto do efeito da companhia.
- **Sensibilidade, decidida antes de ver o ranking:** refiz tudo com 30 min (o limite da ANAC) e sem os cancelamentos.
- **Recomendação por rota:** a melhor combinação companhia × horário × aeroportos, com **pelo menos 100 voos** e escolhida pelo **limite inferior do IC 95%**, e não pela maior taxa, para não premiar a sorte de uma amostra pequena.

<!-- chart:horario -->

## Execute · Achados, recomendação e próximos passos

**H1 — o horário é o fator mais forte.** Manhã cedo (6h–9h): **87,7%** de pontualidade (IC 87,4–88,0%). Tarde: **77,5%**. Noite: **74,1%**. Os intervalos não se sobrepõem, e a manhã cedo vence a tarde e a noite em **20 de 20** sentidos de rota.

**H3 — o aeroporto importa, mas depende da companhia.** Para a LATAM, Congonhas vence Guarulhos em 76% das comparações (+9,8 p.p.). Para a Gol, em 66% (+5,1 p.p.). Para a Azul, é empate (48%). A pior combinação do recorte é **LATAM em Guarulhos: 70,8%**. No Rio, o Santos Dumont vence o Galeão para LATAM (70%) e Gol (61%).

<!-- chart:aeroporto -->

**H2 — Gol e Azul são mais pontuais que a LATAM; entre Gol e Azul, empate.** Na mesma rota, mês e horário, a Gol vence a LATAM em **70%** das 803 comparações e a Azul vence em **65%** das 488, com cerca de 5 p.p. de vantagem. Gol × Azul: 53%, um empate. A comparação ingênua mês a mês não mostrava isso, porque as três companhias sobem e descem juntas (chuva, férias, aeroporto).

<!-- chart:companhia -->

**Robustez.** O ranking Gol > Azul > LATAM e a queda da pontualidade à tarde e à noite se mantêm nas três definições (15 min, 15 min sem cancelados, 30 min). A correlação de Spearman entre os rankings de rota × companhia fica entre 0,82 e 0,98.

**Recomendação.** Comprar voos da **manhã cedo**, saindo de ou chegando a **Congonhas ou Santos Dumont**, e **evitar LATAM em Guarulhos**. A melhor combinação de cada rota supera a média da rota em **15 p.p.** no caso típico (mediana; de +4 a +19 p.p.). Das 20 recomendações, **17 saem entre 0h e 9h** e **19 passam por Congonhas ou Santos Dumont**. A LATAM aparece em 7 delas, todas via Congonhas: o problema está na combinação com Guarulhos, não na companhia. Na rota São Paulo → Rio, a Azul de manhã cedo, de Congonhas para o Santos Dumont, chega no horário em **93,9%** dos voos, e a LATAM à noite, de Guarulhos para o Galeão, em **60,0%**.

<!-- chart:ganho -->

O [dashboard](https://pontualidade-voos-brasil.streamlit.app) mostra a recomendação de cada rota, com filtros de companhia, período e limite de 15 ou 30 min.

**Limitações.**

- **Os dados mostram o padrão, não a causa.** O efeito cascata é a explicação mais provável para a H1, mas não foi testado aqui.
- **Folga no horário previsto.** A mediana do atraso é −3 min, e 55,5% dos voos chegam antes do previsto. Uma companhia com mais folga na grade parece mais pontual sem operar melhor. Para o viajante isso não importa, porque ele quer chegar no horário prometido, mas a comparação operacional fica limitada.
- **O ganho de 15 p.p. tende a estar um pouco inflado,** porque escolhe o máximo entre muitas combinações. O limite inferior do IC reduz esse efeito, mas não o elimina.
- **10 meses de 2026:** cada mês aparece uma vez, então não dá para separar sazonalidade de efeito do ano. A conclusão vale para as 10 rotas principais, não automaticamente para rotas menores.

**Próximos passos.** Validar a recomendação fora da amostra (escolher a combinação com jan–ago e medir em set–out), atualizar com novembro e dezembro quando a ANAC publicar e criar uma versão em Power BI.
