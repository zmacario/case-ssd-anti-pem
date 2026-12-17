# Perfis da Creality K1 para o case SSD anti-PEM

Presets de usuário para o **OrcaSlicer 2.3** (o mesmo formato dos presets da capa da antena T400), com uma cópia para o **Creality Print 6**. Bico de 0,4 mm. Cada preset herda do preset de sistema da K1 e só muda o que importa para estas peças.

## O que tem

| Tipo | Preset | Uso |
|---|---|---|
| Impressora | `Creality K1 (0.4 nozzle) - Case SSD` | Igual ao de sistema, só com notas. Os filamentos e processos também aparecem com a K1 de sistema. |
| Filamento | `PLA - Case SSD @K1` | Testes de medida. 215 °C, mesa 55 °C, tampa aberta. |
| Filamento | `PETG - Case SSD @K1` | Cascas definitivas. 240 °C, mesa 75 °C, ventoinha 30–50 % (100 % nas pontes dos sulcos), até 10 mm³/s. |
| Filamento | `ABS - Case SSD @K1` | Alternativa ao PETG. 255 °C, mesa 100 °C, ventoinha 0–20 %, tampa fechada. |
| Filamento | `TPU 95A - Case SSD @K1` | O mesmo TPU 95A da capa T400. 225 °C, mesa 45 °C, PA 0,04, **2,5 mm³/s**, retração 0,5 mm a 20 mm/s. |
| Processo | `0.20mm Case SSD Cascas @K1` | Cascas 01 e 02 em PLA, PETG ou ABS. 4 paredes, 30 % giroide, topo 5 / fundo 4, sem suporte, brim automático, costura atrás. |
| Processo | `0.20mm Case SSD Bumper TPU @K1` | Bumper com junta (03). 20–25 mm/s, aceleração 1000, maciço, Arachne com paredes finas ligadas (cordão de 0,6 mm), brim de 4 mm por dentro e por fora, viagens sem cruzar o vão do anel. |
| Processo | `0.20mm Case SSD Pecas TPU @K1` | Tampão (04), almofadas (05), pés (06) e arruelas (07). 2 paredes, 100 % sólido, brim de 3 mm. |

Combinações: casca → `Cascas` + PLA/PETG/ABS; bumper → `Bumper TPU` + TPU; o resto do TPU → `Pecas TPU` + TPU. Todas as peças imprimem sem suporte de slicer, na orientação dos STLs.

## Bumper em TPU: o que mudou em relação ao preset da T400

O preset da T400 funcionou numa peça pequena. O bumper é um anel de 140 x 106 mm que leva pelo menos 2 h e meia extrudando sem parar, e a última tentativa falhou. Ajustes:

- **Vazão máxima de 3,5 para 2,5 mm³/s.** Acima disso o 95A tende a escorregar ou dobrar na extrusora da K1, e a peça sai com falhas ou para de extrudar no meio.
- **Aceleração 1000 e paredes a 20 mm/s**, com a primeira camada a 12 mm/s.
- **Retração de 0,8 para 0,5 mm**, sem retração na troca de camada e só em viagens acima de 3 mm. Cada retração aperta o TPU entre as engrenagens.
- **Brim por dentro e por fora** do anel (4 mm), para a aba fina de 0,8 mm da base não descolar nos cantos.
- **Ventoinha 50–60 %, 100 % nas pontes** acima e abaixo da porta USB.
- **Paredes finas ligadas** (Arachne), para o cordão de vedação de 0,6 mm não sumir no fatiamento. Confira na prévia, camadas 5 a 8, se o cordão aparece contínuo.

Antes de imprimir: seque o TPU (50 °C por 6 h), deixe o carretel girar solto e com o mínimo de atrito até a extrusora e limpe a mesa com álcool isopropílico. Se descolar mesmo assim, suba a mesa para 50 °C. Se escorrer fio entre os gomos, baixe o bico para 220 °C.

## Como importar

**OrcaSlicer:** Arquivo > Importar > Importar configurações, e escolha os `.json` de `orcaslicer/` (dá para selecionar os 8 de uma vez). Importe primeiro o de `machine/`. Depois os presets aparecem nas listas de impressora, filamento e processo, no grupo de presets do usuário.

**Creality Print 6:** mesmo menu (Arquivo > Importar > Importar configurações) com os arquivos de `creality_print/`. Eles herdam dos nomes de sistema do Creality Print (`Creality K1 0.4 nozzle` etc.). Esses ainda não foram testados no Creality Print; se ele recusar algum, use o OrcaSlicer.

## Como alterar

Os JSON são gerados pelo `gerar_perfis.py`. Mude os valores lá e rode `python3 gerar_perfis.py` para regravar as duas pastas.
