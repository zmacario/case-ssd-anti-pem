# v3: PETG com sulcos

Igual à v2b (com as nervuras dos postes), exceto pelas faces externas de PETG (topo e fundo):
a face sobe `relevo_h` (0,5 mm) até o topo das antigas nervuras, e os sulcos ficam nos espaços
**entre** as antigas nervuras (5 mm de largura, 0,5 mm de profundidade, fechados nas pontas e terminando 2 mm antes dos rebaixos dos parafusos, parâmetro `sulco_margem`).
Pontes do bumper acima e abaixo da porta USB (`ponte_h` 1,5 mm, faixa de 24,8 mm): o bumper ocupa ali parte das abas de PETG, deixando 1,45 mm de TPU em cima e 1,95 mm embaixo.
A altura total não muda. A face fica plana na mesa e a peça imprime sem suporte, só com pontes de 5 mm.
O rebaixo da etiqueta QR continua com 0,4 mm medidos da nova face. Bumper com parede de 3 mm (`bumper_e`, 2026-12-15; tampão acompanha, cascas inalteradas). Porta USB (v3e): base do bumper plana (imprime sem suporte), abertura 12,8 x 7,8 mm para cabos de capa 12 x 7, tampão 12,4 x 7,4 e calço de TPU `08_Calco_ponte_TPU.stl` no rebaixo da casca inferior. Parafusos, pés, almofadas e arruelas iguais aos da v2.

- `gerar_case_v3.py`: gerador paramétrico (rodar num documento com os userParameters da v2).
- `stl/`: cascas v3 em PETG; as peças de TPU são cópias das da v2 (geometria inalterada).
- `imagens/`: comparação entre a v2, a prévia 1 e a v3 (prévia 2).

A v2 (nervuras salientes) continua sendo a versão para os testes em PLA.
