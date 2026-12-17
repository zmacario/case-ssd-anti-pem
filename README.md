# Case SSD anti-PEM

Case robusto para SSD/HDD de 2,5" com blindagem contra pulsos eletromagnéticos (PEM), feito para uso no dia a dia (conectado com frequência, transportado na mochila). Estrutura em PETG, amortecimento e vedação em TPU, blindagem com fita de cobre. Modelado de forma paramétrica no Autodesk Fusion.

![Vista isométrica](imagens/case_v9_junta.png)

## Hardware

| Item | Especificação |
|---|---|
| SSD | Kingston A400 240 GB (SA400S37/240G), 2,5" SATA, 100,0 x 69,9 x 7,0 mm, 41 g |
| Placa USB | TM310-9201R (Realtek 9201), USB-C 10 Gbps, reaproveitada de um case comercial |
| PCB | 71,3 x 14,6 x 0,9 mm; componentes até 6,7 mm (incl. PCB); sem componentes no verso |
| Conector USB-C | 8,9 mm de largura, topo a 4,3 mm (incl. PCB), 9,1 mm de comprimento, 2,0 mm para fora da PCB, centrado |
| Parafusos do case | 4x M3x12 DIN 912 (cabeça cilíndrica 5,5 x 3, embutida em rebaixo 5,8 x 3) + 4 insertos M3 de 5,7 mm (furo 4,0 x 6,5) |
| Parafusos da placa | 2x autoatarraxante para plástico 2,9 x 6,5 (ou M3x6), cabeça panela |
| Blindagem | Fita de cobre 50 mm com adesivo condutivo + Kapton |
| Impressora | Creality K1 (fechada, 220 x 220 x 250 mm) |

## Materiais

- **PETG**: cascas inferior e superior (estrutura).
- **TPU 95A**: bumper com junta de vedação integrada, tampão do USB-C, almofadas do SSD, pés.
- **PLA**: só para protótipos e testes de medida.
- **Cobre + Kapton**: blindagem interna.

## Decisões de projeto

- **Blindagem**: 2 camadas de fita de cobre de 0,06 mm com emendas desencontradas, Kapton por dentro para isolar (`blind_e` = 0,35 mm). As abas de cobre passam por um rebaixo de 0,2 mm por metade na junta, garantindo continuidade elétrica entre as duas cascas. O tampão do USB-C tem fita de cobre na face interna, que encosta na carcaça do conector.
- **SSD sem parafusos**: preso por 7 almofadas de TPU (base x2, topo x2, laterais x2, fundo), com placa de 0,8 mm + nervuras de 0,8 mm a cada 3 mm e interferência de 0,5 mm. Parafusar furaria a blindagem e anularia o amortecimento. A PCB vai presa por 2 parafusos nos postes, que são ligados às paredes laterais da casca inferior por nervuras de 6 mm de largura, igual ao diâmetro dos postes.
- **Bumper contínuo**: anel de TPU num rebaixo de 1,5 mm, preso entre abas de 3 mm das duas metades; só sai abrindo o case. Cantoneiras de encaixe foram descartadas porque soltam na mochila.
- **Vedação integrada (v2)**: bumper e junta são uma peça única de TPU. Aba plana de 0,8 mm + cordão de 0,6 x 0,9 mm na base do bumper (imprime deitado, sem suporte), com compressão de 0,2 mm. Junta em degrau, contínua inclusive sob o bolso do USB; por dentro, batente PETG contra PETG.
- **Tampão do USB-C**: peça separada de TPU, ligada ao bumper por uma cordinha de 25 mm. A cordinha termina numa cabeça em T presa num bolso na face interna do bumper, travada pela aba da metade inferior; só sai abrindo o case. Bolso do plug de 16 x 9 mm, para capas de cabo grossas.
- **Parafusos invertidos**: cabeças e rebaixos na face de baixo (metade inferior), insertos na metade superior. Pés de TPU encaixam nos rebaixos, cobrindo as cabeças.
- **Grip**: gomos verticais no bumper (laterais e fundo) e nervuras transversais de 1 mm nas faces de PETG.
- **Etiqueta QR**: rebaixo liso de 31 x 31 x 0,4 mm no fundo, centrado.
- **Dimensões (v2 reduzida)**: montado com bumper e pés, 103,8 x 17,7 x 139,6 mm (largura x altura x comprimento). Paredes de no mínimo 1,2 mm em volta dos parafusos (paredes laterais de 11,9 mm).

## Ordem de impressão

1. **Teste**: metade inferior em PLA (`01_Casca_Inferior.stl`) para conferir medidas, e amostras de TPU para testar as almofadas.
2. **Estrutura em PETG**: casca inferior (o mesmo arquivo `01`, agora em PETG) e casca superior (`02_Casca_Superior_PETG.stl`).
3. **TPU**: bumper com junta (`03`), tampão (`04`), 7 almofadas (`05_*`), 4 pés (`06_*`) e 4 arruelas (`07_*`). Almofadas 100% sólidas com 2 perímetros.

Todos os STLs estão em `stl/`, em milímetros.

## Perfis de impressão

Presets da Creality K1 (impressora, PLA, PETG, ABS, TPU 95A e processos para cascas, bumper e peças pequenas) para o OrcaSlicer e o Creality Print em [`perfis/`](perfis/LEIAME.md).

## Estrutura do repositório

```
fusion/Case_SSD_A400_anti-PEM_v2_reduzido.f3d   documento do Fusion (abrir com Arquivo > Abrir)
fusion/gerar_case.py   script da API do Fusion que gera o case
fusion/backups/        versões anteriores do script (v8 a v12 e v1 completo)
imagens/               renders da evolução do projeto
stl/                   peças exportadas para impressão
perfis/                presets da K1 para OrcaSlicer e Creality Print
```

## Como gerar o modelo

O script `fusion/gerar_case.py` roda no Fusion (Utilitários > Scripts e suplementos) em um design que já tenha os parâmetros de usuário (`ssd_*`, `pcb_*`, `usbc_*`, `parede`, `parede_lat`, `blind_e`, `tpu_e`, `folga`, etc.). Ele apaga e recria os componentes `Placa_TM310` e `Case`. Para mudar medidas, altere os parâmetros em Modificar > Alterar parâmetros e rode o script de novo.

O documento atual no Fusion é "Case SSD A400 anti-PEM v2 reduzido", no projeto "Case SSD anti-PEM".

## Versões

- **v2 reduzida (branch `main`)**: mesma arquitetura, com paredes, folgas e TPU mais enxutos. Parâmetros alterados: `grip_h` 0,8, `bumper_e` 2,0, `tpu_e` 1,0, `folga` 0,2, `relevo_h` 0,5, `parede` 2,2, `pe_h` 1,0, `cabeca_p` 4,4, `junta_int` 3,4, `aba_cobre_l` 2,0, `parede_lat` 11,9, `paraf_borda` 7,7, `parede_fundo` 5,0, `parede_usb_extra` 3,25, `tampa_folga` 0,3, `tampa_flange` 1,2 (mm).
- **v1 completa (branch [`v1-completo`](../../tree/v1-completo))**: versão anterior, guardada para rollback, com o .f3d "Case SSD A400 anti-PEM v1" e os STLs dela. Casca de 136,2 x 99,4 mm (104,4 mm com bumper).

## Pendências

- O conjunto SSD + placa foi medido com 119 mm, mas o conector SATA calculado dá 120,2 mm; conferir com o paquímetro.

## Licença

Domínio público, pela [CC0 1.0 Universal](LICENSE): pode imprimir, modificar, vender e redistribuir à vontade, sem precisar pedir nem dar crédito. Vale para todos os arquivos do repositório.
