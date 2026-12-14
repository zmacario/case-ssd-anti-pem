# v3: PETG com sulcos

Igual à v2b (com as nervuras dos postes), exceto pelas faces externas de PETG (topo e fundo):
a face sobe `relevo_h` (0,5 mm) até o topo das antigas nervuras, e os sulcos ficam nos espaços
**entre** as antigas nervuras (5 mm de largura, 0,5 mm de profundidade, fechados nas pontas e terminando 2 mm antes dos rebaixos dos parafusos, parâmetro `sulco_margem`).
A altura total não muda. A face fica plana na mesa e a peça imprime sem suporte, só com pontes de 5 mm.
O rebaixo da etiqueta QR continua com 0,4 mm medidos da nova face. Parafusos, pés e peças de TPU são iguais aos da v2.

- `gerar_case_v3.py`: gerador paramétrico (rodar num documento com os userParameters da v2).
- `stl/`: cascas v3 em PETG; as peças de TPU são cópias das da v2 (geometria inalterada).
- `imagens/`: comparação entre a v2, a prévia 1 e a v3 (prévia 2).

A v2 (nervuras salientes) continua sendo a versão para os testes em PLA.
