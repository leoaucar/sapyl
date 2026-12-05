# Mudanças no SAPyL

O que muda em cada versão, da mais nova para a mais antiga. Cada versão
também tem uma página em <https://github.com/leoaucar/sapyl/releases>.
Os números seguem o [Versionamento Semântico](https://semver.org/lang/pt-BR/);
enquanto começam com `0.`, uma versão nova pode mudar o jeito de usar, e
isso fica escrito aqui. O processo está em
[`specs/release-process.md`](https://github.com/leoaucar/sapyl/blob/main/specs/release-process.md).

## [Não lançado]

## [0.5.0] - 2026-12-05

Pasta de trabalho, planilha do Excel e pasta do projeto mais limpa
([spec](https://github.com/leoaucar/sapyl/blob/main/specs/2026-12-05-pasta-de-trabalho/spec.md)).

### Novidades
- O `sapyl` funciona de qualquer pasta. No primeiro uso ele sugere uma
  **pasta de trabalho** (`Documentos/SAPyL`), onde ficam a planilha de
  palavras-chave, os projetos e um `LEIA-ME.txt`. Dá para trocar de pasta
  pela nova opção **Pasta de trabalho** do menu, que também abre a pasta.
- **Palavras-chave digitadas no programa**, além da planilha. O programa
  também abre a planilha para preencher e lê de novo depois.
- **Planilha `.xlsx`** ao lado de cada resultado (`.csv`), que abre direito
  no Excel (acentos, colunas, números longos como texto).
- Depois de cada execução, **"E agora?"**: abrir a planilha do resultado,
  abrir a pasta, voltar ao menu ou sair.
- A **lista de casas legislativas** vem dentro do programa: 1.714 casas, a
  lista de 2023 junto com a exportação do Interlegis de novembro de 2026
  (coluna `Fonte`).

### Mudanças
- Na pasta do projeto ficam só o resultado (`.csv` e `.xlsx`) e os PDFs; o
  resto foi para `dados_internos/`.
- A atualização e a autoria e tramitação leem a planilha editada mais
  recente, `.csv` ou `.xlsx` (por exemplo, com a coluna `Relevante`
  marcada no Excel).
- Pastas antigas, com `arquivos_csv/`, continuam funcionando como antes.

## [0.4.0] - 2026-10-30

Interface no terminal revista ([spec](https://github.com/leoaucar/sapyl/blob/main/specs/2026-10-30-interface-terminal/spec.md)).

### Novidades
- **Menus com as setas do teclado**: novo projeto, retomar, atualizar,
  autoria e tramitação, ajuda, sair; *← Voltar* em cada pergunta.
- Listas de projetos do mais recente para o mais antigo, com a situação de
  cada um (concluído, com falhas, interrompido, não iniciado) e as datas.
- Estados escolhidos numa lista (com o atalho Sul e Sudeste) e a opção
  "teste com 10 casas"; aviso do tamanho dos PDFs.
- Tela de confirmação antes de começar, painel ao vivo com o progresso e o
  tempo restante, resumo com os próximos passos e a oferta de buscar a
  autoria e tramitação do resultado.

### Mudanças
- Limite por servidor de 150 requisições por minuto (era 120), validado
  nos sites reais.

### Correções
- Travamento do painel ao vivo depois da oferta da autoria.
- Na lista de estados, Enter sem nada marcado não vira mais "todos".
- Estimativa do tempo restante lenta demais no começo.

## [0.3.0] - 2026-10-30

Várias casas ao mesmo tempo ([spec](https://github.com/leoaucar/sapyl/blob/main/specs/2026-10-27-paralelismo/spec.md)).

### Novidades
- **Busca e raspagem em paralelo**: até 8 casas ao mesmo tempo, cada uma
  com busca, matérias e PDFs em sequência. O resultado é igual ao de uma
  casa por vez.
- Limite também por servidor (muitas casas estão no mesmo servidor do
  Interlegis), que cai pela metade se casas diferentes forem recusadas.
- Teste dos sites e downloads em paralelo; PDFs gravados direto no
  arquivo.

## [0.2.0] - 2026-10-27

Organização do código, nome SAPyL e pendências
([spec](https://github.com/leoaucar/sapyl/blob/main/specs/2026-10-24-organizacao-e-pendencias/spec.md)).

### Novidades
- Nome **SAPyL** e página do projeto em <https://leoaucar.github.io/sapyl/>.
- O programa vira um pacote instalável, com o comando `sapyl`
  (`python programa.py` continua funcionando).
- **Autoria e tramitação** viram uma opção do programa, pela API do SAPL,
  e retomam de onde pararam.
- O modo atualização mantém as colunas acrescentadas à mão (como
  `Relevante`) e pode atualizar só as relevantes.
- Aviso quando as palavras-chave de um projeto retomado mudaram.

### Mudanças
- Muito menos espaço em disco: a busca guarda só os links de cada página.
- Um arquivo de log por execução.
- Erros de certificado ou de endereço (DNS) não são mais tentados de novo.

## Antes da 0.2.0

- **2023:** primeira versão (`sapl_scrap`), um script que busca as
  palavras-chave em cada casa, raspa as matérias e baixa os PDFs.
- **2026-10-25:** melhorias de execução
  ([spec](https://github.com/leoaucar/sapyl/blob/main/specs/2026-10-24-runtime-improvements/spec.md)). Antes delas,
  uma execução completa perdia a maior parte das matérias sem avisar
  (respostas `429` gravadas como matérias vazias). Agora: limite de 35
  requisições por minuto por site, espera e nova tentativa, falhas
  registradas e listadas no fim, dados pela API do SAPL, execuções que
  retomam de onde pararam e um log por projeto.
