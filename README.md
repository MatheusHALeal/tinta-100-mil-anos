# A tinta de 100 mil anos: dados e contas

Em 2008, na caverna Blombos, no sul da África, apareceram duas conchas com restos de uma tinta vermelha feita há uns 100 mil anos. A história ilustrada "A tinta de 100 mil anos" pergunta por que alguém teria esse trabalho. Aqui estão os dados que ela usa e os scripts que fazem cada conta e cada pintura.

## Refazer tudo

```bash
pip install -r requirements.txt
bash refaz.sh
```

Leva menos de um minuto e não baixa nada: os dados originais já estão em `dados/`. As pinturas precisam também do Google Chrome instalado. Sem ele, os três primeiros passos funcionam do mesmo jeito.

| Passo | O que responde | Resultado |
|---|---|---|
| `scripts/1_achados.py` | Que lugares têm sinal de gente entre 115 e 85 mil anos atrás | `achados.csv` (um lugar por linha), `registros.csv` (cada linha usada, com a referência) |
| `scripts/2_mar.py` | Onde estava o mar | `nivel_do_mar.csv`, `distancia_do_mar.csv` e os contornos do litoral |
| `scripts/3_continentes.py` | O contorno do mapa, sem fronteiras | `terra.path` |
| `desenho/pinta.py` | As pinturas da página | `desenho/pinturas/` |

## O que sai

- **125 lugares** com sinal de gente no período: 33 atribuídos à nossa espécie (26 deles na África), 75 a neandertais e 17 a outros humanos ou em dúvida.
- **O mar 18 metros abaixo de hoje** há 101 mil anos, com faixa de 9 a 38. A data da tinta tem folga de 4 mil anos para cada lado. Contando essa folga, a faixa vai de 9 a 52 metros.
- **A água perto da caverna** quando a tinta foi feita: a uns 600 metros na estimativa central e a uns 3 quilômetros na mais baixa. O relevo tem células de quase 500 metros, então a distância curta é aproximada.
- **A praia a cerca de 80 quilômetros** há 20 mil anos, com o mar 118 metros abaixo de hoje. São 82 km medidos célula a célula e 81 pelo contorno.

## Onde desconfiar

- **A espécie é a parte mais frágil.** Na África e na Arábia, quase tudo o que sobrou é ferramenta, sem osso que diga quem a fez. Contamos esses lugares como da nossa espécie, que é a leitura mais comum. Em 15 dos 33, a fonte não diz a espécie. A coluna `por_que` de `achados.csv` diz a regra usada em cada um.
- **Dez lugares da Índia e da China ficaram em dúvida.** A base os dá como *Homo sapiens*, mas uma presença tão antiga da nossa espécie ali ainda é discutida. É uma escolha nossa, e dá para mudar em `quem()`, no `1_achados.py`.
- **O mar de hoje sai 8 metros acima do real** na série que usamos, dentro da margem dela. Diferenças de poucos metros não dizem muito.
- **Vazio no mapa não é ausência de gente.** A Europa tem mais marcas também porque foi muito mais escavada.
- **Idades vagas ficaram de fora.** Um registro com faixa de mais de 60 mil anos não diz se o lugar é do período. Por isso a base do sul da África (SASSI), que dá uma faixa para o sítio inteiro, não entrou.
- **Lugares próximos foram juntados.** Registros a menos de uns 33 km contam como um só. Outro corte daria outro número.
- **As três idades do Sudão** foram lidas à mão, porque a fonte as traz em texto. Estão escritas em `1_achados.py`.
- **Três posições** da base de Timmermann tinham erro de digitação e foram corrigidas. Também estão no script.

Os outros números da história, como o tamanho dos grupos e a idade das pessoas, vêm direto dos artigos citados na página. A única conta nossa entre eles é a dos "uns 8 em 13" que passariam dos 40 anos: 65% de 13, com a média de povos recentes que está em Trinkaus (2011).

## De onde vêm os dados

| Pasta | Fonte | Licença |
|---|---|---|
| `sitios-hominineos` | Timmermann e outros, 2022, suplemento. [10.1038/s41586-022-04600-9](https://doi.org/10.1038/s41586-022-04600-9) | CC BY 4.0 |
| `africa-noroeste` | Solène Boisard e Eslem Ben Arous, sítios e datas da Idade da Pedra no noroeste da África. [10.5683/SP3/G8PNWR](https://doi.org/10.5683/SP3/G8PNWR) | CC BY 4.0 |
| `arabia` | Ian G. Smith, 2026, Stone Age Locations in Arabia and the Red Sea Region. [10.5281/zenodo.22258799](https://doi.org/10.5281/zenodo.22258799) | CC BY 4.0 |
| `sudao-sum` | Khaleel, Sánchez-Dehesa Galán, Bicho e outros, SUM, Idade da Pedra Média no Sudão, outubro de 2026. [osf.io/z3t62](https://osf.io/z3t62/) | CC BY 4.0 |
| `nivel-do-mar` | Spratt e Lisiecki, 2016, NOAA. [10.25921/rd66-5820](https://doi.org/10.25921/rd66-5820) | Uso livre, com citação |
| `relevo-etopo2022` | ETOPO 2022, NOAA, recorte do sul da África. [10.25921/fd45-gt74](https://doi.org/10.25921/fd45-gt74) | Uso livre, com citação |
| `continentes` | Contornos de 2024 da base [Cliopatria](https://github.com/Seshat-Global-History-Databank/cliopatria), simplificados | CC BY 4.0 |

Os arquivos estão como foram baixados em 29 e 30 de dezembro de 2026, menos o dos continentes. Quem usar os dados deve citar os autores de cada base.

O código é livre pela licença MIT. As tabelas de `resultados/` e as pinturas podem ser usadas com crédito, pela licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.pt-br).
