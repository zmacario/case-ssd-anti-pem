# Perfis da Creality K1 para o case SSD anti-PEM

Presets de usuário para o **OrcaSlicer 2.3** (o mesmo formato dos presets da capa da antena T400), com uma cópia para o **Creality Print 6**. Bico de 0,4 mm. Cada preset herda do preset de sistema da K1 e só muda o que importa para estas peças.

## O que tem

| Tipo | Preset | Uso |
|---|---|---|
| Impressora | `Creality K1 (0.4 nozzle) - Case SSD` | Igual ao de sistema, só com notas. Os filamentos e processos também aparecem com a K1 de sistema. |
| Filamento | `PLA - Case SSD @K1` | Testes de medida. 215 °C, mesa 55 °C, tampa aberta. |
| Filamento | `PETG - Case SSD @K1` | Cascas definitivas. 240 °C, mesa 75 °C, ventoinha 30–50 % (100 % nas pontes dos sulcos), até 10 mm³/s. |
| Filamento | `ABS - Case SSD @K1` | Alternativa ao PETG. 255 °C, mesa 100 °C, ventoinha 0–20 %, tampa fechada. |
| Filamento | `TPU 95A - Case SSD @K1` | O mesmo TPU 95A e os mesmos valores do preset da capa T400: 225 °C, mesa 45 °C, PA 0,04, 3,5 mm³/s, retração 0,8 mm a 20 mm/s, com limpeza (wipe) e sem z-hop. |
| Processo | `0.20mm Case SSD Cascas @K1` | Cascas 01 e 02 em PLA, PETG ou ABS. 4 paredes, 30 % giroide, topo 5 / fundo 4, sem suporte, brim automático, costura atrás. |
| Processo | `0.20mm Case SSD Bumper TPU @K1` | Bumper com junta (03). Igual ao processo da capa T400 (4 paredes, 15 % giroide, 25–30 mm/s, aceleração 1000, brim externo de 4 mm, paredes finas ligadas, costura atrás), com uma única mudança: viagens sem cruzar o vão do anel. |
| Processo | `0.20mm Case SSD Pecas TPU @K1` | Tampão (04), almofadas (05), pés (06) e arruelas (07). Velocidades da T400, 2 paredes, 100 % sólido (almofadas), brim de 3 mm. |

Combinações: casca → `Cascas` + PLA/PETG/ABS; bumper → `Bumper TPU` + TPU; o resto do TPU → `Pecas TPU` + TPU. Todas as peças imprimem sem suporte de slicer, na orientação dos STLs.

## Bumper em TPU

Na impressão anterior, as camadas de cima do bumper saíram cabeludas e desfiando. Depois disso, a capa da antena T400 saiu bem com o mesmo TPU, então o filamento e o processo do bumper repetem os presets da T400.

A única diferença é `reduce_crossing_wall` ligado. O bumper é um anel aberto no meio, e sem essa opção o bico atravessa o vão a cada camada, deixando fios soltos por cima. Com ela, as viagens contornam pelas paredes.

O cordão de vedação de 0,6 mm sai com as paredes finas ligadas, que a T400 já usava. Confira na prévia, nas camadas 5 a 8, se ele aparece contínuo.

Se o topo ainda sair cabeludo, seque o TPU (50 °C por 6 h) antes de mexer no perfil. Se não resolver, baixe o bico para 220 °C.

## Como importar

**OrcaSlicer:** Arquivo > Importar > Importar configurações, e escolha os `.json` de `orcaslicer/` (dá para selecionar os 8 de uma vez). Importe primeiro o de `machine/`. Depois os presets aparecem nas listas de impressora, filamento e processo, no grupo de presets do usuário.

**Creality Print 6:** mesmo menu (Arquivo > Importar > Importar configurações) com os arquivos de `creality_print/`. Eles herdam dos nomes de sistema do Creality Print (`Creality K1 0.4 nozzle` etc.). Esses ainda não foram testados no Creality Print; se ele recusar algum, use o OrcaSlicer.

## Como alterar

Os JSON são gerados pelo `gerar_perfis.py`. Mude os valores lá e rode `python3 gerar_perfis.py` para regravar as duas pastas.
