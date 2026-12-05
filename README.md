# SAPyL

**Raspador do Sistema de Apoio Legislativo**

Acompanhe, num só lugar, o que está tramitando nas centenas de câmaras e
assembleias brasileiras que usam o SAPL. Software livre (AGPL-3.0).

[![testes](https://github.com/leoaucar/sapyl/actions/workflows/tests.yml/badge.svg)](https://github.com/leoaucar/sapyl/actions/workflows/tests.yml)

Página do projeto, com instalação e uso passo a passo:
<https://leoaucar.github.io/sapyl/>

## Como citar

Se você usar o SAPyL, ou dados produzidos com ele, em trabalhos ou
publicações, cite assim:

> AUCAR, Leonardo Nogueira; AQUINO, Renata; MOURA, Fernanda. *SAPyL: Raspador do
> Sistema de Apoio Legislativo*. 2023–2026. Software livre (AGPL-3.0).

Versões anteriores a 0.2 se chamavam *sapl_scrap*. Veja também
[AUTHORS.md](https://github.com/leoaucar/sapyl/blob/main/AUTHORS.md).

## Para que serve

Mais de mil casas legislativas (câmaras municipais e algumas assembleias
estaduais) estão na lista das que publicam seus projetos de lei,
requerimentos e outras matérias no **SAPL** (Sistema de Apoio ao Processo
Legislativo), desenvolvido pelo programa Interlegis do Senado Federal. Cada
casa tem o seu site, e não há uma busca que junte todas.

O SAPyL faz essa busca unificada e entrega o resultado numa planilha. Serve
para pesquisar a produção legislativa sobre qualquer assunto (educação, saúde,
segurança pública, assistência social…) e para dar base a pesquisas
acadêmicas, ao trabalho de movimentos sociais, de organizações da sociedade
civil e de jornalistas, e a quem queira saber o que está sendo proposto sobre
um tema em muitas casas ao mesmo tempo. É software livre e de código aberto:
use e ajude a melhorar.

O programa pesquisa uma lista de palavras-chave na busca de cada casa legislativa,
coleta os links das matérias encontradas, obtém os dados de cada matéria (título,
ementa, data, tipo, situação, link do texto original…) e gera uma planilha final
em CSV. Opcionalmente, baixa os textos originais (PDFs).

O que ele garante:

- **Nenhuma matéria vazia em silêncio.** Toda linha tem `status` (`ok` ou
  `erro`) e, quando falha, o motivo na coluna `erro`.
- **Respeito aos servidores.** No máximo 35 requisições por minuto em cada
  site (o limite do SAPL), e no máximo 150 por minuto somando todas as casas
  que ficam no mesmo servidor; quando o site pede para esperar (`HTTP 429`), o
  programa espera e tenta de novo.
- **Várias casas ao mesmo tempo.** Até 8 casas são processadas em paralelo,
  com o mesmo resultado de uma casa por vez.
- **Retomada.** Se a execução parar no meio (Ctrl+C, queda de energia ou de
  internet), basta rodar de novo e escolher **Retomar um projeto**: o que já
  foi feito não é refeito, e o que falhou é tentado outra vez.
- **Sem duplicatas.** Uma matéria encontrada por várias palavras aparece uma
  vez só, com todas as palavras na coluna `Palavras`.

Uma execução completa é demorada justamente por respeitar os limites: uma
casa com 1 000 matérias leva cerca de 30 minutos, e as casas que ficam no
mesmo servidor dividem o limite dele (veja
[Várias casas ao mesmo tempo](#várias-casas-ao-mesmo-tempo)). Veja
estimativas e próximos passos no [ROADMAP](https://github.com/leoaucar/sapyl/blob/main/ROADMAP.md).

## Origem e créditos

O SAPyL foi criado para apoiar o mapeamento da atuação do ultraconservadorismo
e da extrema direita nos legislativos em pautas educacionais. Essa pesquisa
foi uma das frentes do projeto **Gênero e Políticas Educacionais**, realizado
entre 2023 e 2025 numa parceria entre Ação Educativa, Faculdade de Educação da
Universidade de São Paulo (FE-USP), Fundação Carlos Chagas (FCC), Geledés –
Instituto da Mulher Negra e Coletivo Professor@s contra o Escola sem Partido,
com apoio do Fundo Malala.

- **Realização:** Ação Educativa
- **Apoio:** Fundo Malala
- **Desenvolvimento:** Leonardo Aucar, Renata Aquino e Fernanda Moura (veja
  [AUTHORS.md](https://github.com/leoaucar/sapyl/blob/main/AUTHORS.md))

## Instalação (uma vez só)

Hoje o SAPyL roda pelo **terminal** (a tela de comandos do computador). Não é
preciso saber programar: basta copiar os comandos abaixo, um de cada vez, e
apertar `Enter`. Uma versão para baixar e abrir com dois cliques está no
[ROADMAP](https://github.com/leoaucar/sapyl/blob/main/ROADMAP.md).

A instalação usa o **uv**, um instalador de programas em Python: ele baixa
sozinho o Python e o SAPyL. Não é preciso instalar o Python nem o git, nem
criar ou ativar um ambiente.

**1. Abra o terminal**

- **Windows:** abra o menu Iniciar e procure **PowerShell**.
- **macOS:** abra o aplicativo **Terminal** (em Aplicativos → Utilitários).
- **Linux:** abra o **Terminal** (no Ubuntu, `Ctrl+Alt+T`).

**2. Instale o uv** (uma vez só no computador)

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

macOS e Linux (Terminal):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**3. Feche o terminal e abra de novo**, para ele encontrar o uv.

**4. Instale o SAPyL** (o mesmo comando em todos os sistemas):

```bash
uv tool install --python 3.12 sapyl
```

O uv baixa o Python 3.12 se o computador não tiver e instala o SAPyL num
lugar só dele. Pronto: em qualquer terminal novo, digite `sapyl` e aperte
`Enter` (veja [Como usar](#como-usar)). Para conferir a instalação:
`sapyl --version`.

Se aparecer **`sapyl: command not found`** (Windows: *"O termo 'sapyl' não é
reconhecido"*), feche o terminal e abra de novo. Se continuar, rode
`uv tool update-shell`, feche e abra o terminal outra vez.

### Atualizar o SAPyL

Seus projetos e as suas palavras-chave ficam na [pasta de
trabalho](#pasta-de-trabalho), fora do programa, e não se perdem numa
atualização.

Quando sai uma versão nova, o SAPyL avisa no menu, embaixo da linha da pasta
de trabalho. Para atualizar, saia do programa e rode:

```bash
uv tool upgrade sapyl
```

Para saber a versão instalada: `sapyl --version`.

O aviso consulta o PyPI (o site onde o SAPyL é publicado) no máximo uma vez
por dia, em segundo plano, e não envia nada sobre você nem sobre os seus
projetos; sem internet, não aparece nada. Para desligar: no menu, **Ajuda** →
**Desligar o aviso de versão nova** (ou defina a variável de ambiente
`SAPYL_SEM_AVISO=1`).

Quem instalou com o `pip` (`pip install sapyl`, num ambiente virtual): com
o ambiente ativado, rode `pip install -U sapyl`.

Quem instalou pelo código (com `git clone`): na pasta do código, com o
ambiente ativado, rode `git pull` e depois `pip install .`; ou passe para a
instalação com o uv (veja abaixo).

### Desinstalar

```bash
uv tool uninstall sapyl
```

A pasta de trabalho, com os seus projetos, não é apagada.

### Instalar pelo código (para quem desenvolve)

Este é o caminho para quem quer o código-fonte ou vai mexer nele (e era o
único até a versão 0.5.0).

**1. Instale o Python e o git**

- **Python 3.10 ou mais novo:** <https://www.python.org/downloads/>. No
  Windows, na primeira tela do instalador, marque **"Add python.exe to
  PATH"**. No Linux, o Python já vem instalado; no Ubuntu e no Debian,
  instale também o pacote do ambiente virtual: `sudo apt install python3-venv`.
  Se você rodou o `python3 -m venv .venv` antes de instalar esse pacote, ele
  deixou uma pasta `.venv` pela metade: apague-a (`rm -rf .venv`) e rode o
  comando de novo.
- **git:** <https://git-scm.com/downloads>.

**2. Baixe e instale o SAPyL**

O `git clone` baixa o código do [GitHub](https://github.com/leoaucar/sapyl)
para a pasta **`sapyl`**, dentro da pasta em que o terminal está (ao abrir,
é a sua pasta pessoal).

Linux e macOS:

```bash
git clone https://github.com/leoaucar/sapyl.git   # baixa o código para a pasta sapyl
cd sapyl                                          # entra na pasta
python3 -m venv .venv                             # cria o ambiente do programa (.venv)
source .venv/bin/activate                         # ativa o ambiente
pip install .                                     # instala o SAPyL dentro dele
```

Windows (PowerShell):

```powershell
git clone https://github.com/leoaucar/sapyl.git
cd sapyl
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install .
```

Se o PowerShell disser que **"a execução de scripts foi desabilitada neste
sistema"**, rode uma vez o comando abaixo, responda `S` e ative de novo:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

O **ambiente virtual** (`.venv`) é uma pasta dentro de `sapyl/` onde ficam o
programa e as bibliotecas que ele usa, sem misturar com o resto do
computador. Ele foi criado uma vez só, mas precisa ser **ativado toda vez que
você abrir um terminal novo**:

- Linux e macOS: `source ~/sapyl/.venv/bin/activate`
- Windows (PowerShell): `& $HOME\sapyl\.venv\Scripts\Activate.ps1`

Com o ambiente ativado, a linha do terminal começa com **`(.venv)`**; aí
`sapyl` funciona em qualquer pasta (para sair do ambiente: `deactivate`).
Também dá para rodar sem ativar, pelo caminho completo:
`~/sapyl/.venv/bin/sapyl` (Windows: `$HOME\sapyl\.venv\Scripts\sapyl.exe`).
Para atualizar: na pasta do código, com o ambiente ativado, `git pull` e
depois `pip install .`.

> O repositório se chamava `sapl_scrap`; os endereços antigos redirecionam
> para o novo. Quem já tem uma cópia pode atualizar o endereço com
> `git remote set-url origin https://github.com/leoaucar/sapyl.git`. Quem já
> usava `pip install -r requirements.txt` pode continuar: o arquivo agora só
> instala o programa.

**Passar para a instalação com o uv.** Instale o uv e o SAPyL como no começo
desta seção. O `sapyl` novo usa a mesma pasta de trabalho (ela fica guardada
nas configurações do SAPyL, não na pasta do código). Depois disso, não ative
mais o ambiente antigo: com ele ativado, o `sapyl` que roda é o antigo. A
pasta do código pode ficar ou ser apagada (`pip uninstall sapyl`, com o
ambiente ativado, é opcional). Uma pasta antiga com `arquivos_csv/` continua
funcionando quando o `sapyl` é aberto dentro dela.

## Pasta de trabalho

O SAPyL guarda tudo o que usa e produz numa **pasta de trabalho**. No
primeiro uso, ele sugere **`Documentos/SAPyL`** (a pasta Documentos do seu
computador) e pergunta se pode usá-la; dá para escolher outra. A escolha
fica guardada, e o `sapyl` funciona igual em qualquer pasta em que for
aberto. Para ver, abrir ou trocar a pasta depois, use a opção **Pasta de
trabalho** do menu.

```
Documentos/SAPyL/
  palavras_chave.xlsx   ← as suas buscas (preencha esta planilha)
  LEIA-ME.txt           ← um resumo do que é cada coisa
  exemplos/             ← listas de palavras-chave de exemplo
  <nome>_proj/          ← um projeto (abra <nome>_resultado_final.xlsx)
  dados_internos/       ← arquivos do programa (não precisa mexer)
```

### Palavras-chave

Em **Novo projeto**, o programa mostra as palavras da planilha e oferece:
**usar a planilha**, **digitar as palavras agora** (uma busca por linha;
linha vazia termina) ou **abrir a planilha** para preencher (ela abre no
Excel ou no LibreOffice; salve, feche e aperte `Enter`).

A planilha `palavras_chave.xlsx` tem uma coluna chamada **`Palavras`**. Cada
linha é uma busca. A folha *Exemplos* mostra os formatos. Se existir um
`palavras_chave.csv` com a mesma coluna, ele tem prioridade sobre o `.xlsx`.

| Linha                            | Busca no SAPL                       | Significa                              |
|----------------------------------|-------------------------------------|----------------------------------------|
| `orçamento`                      | `"orçamento"`                       | uma palavra                            |
| `plano diretor`                  | `"plano+diretor"`                   | a expressão exata                      |
| `lei orgânica`                   | `"lei+orgânica"`                    | a expressão exata                      |
| `orçamento, emenda impositiva`   | `"orçamento"+"emenda+impositiva"`   | os dois termos juntos na mesma matéria |
| `saneamento básico`              | `"saneamento+básico"`               | com acento                             |
| `saneamento basico`              | `"saneamento+basico"`               | a mesma ideia sem acento               |

Variantes de grafia (com e sem acento, com hífen ou espaço) vão em linhas
separadas. Cada linha é mais uma busca em cada casa, e todas contam no limite
de 35 requisições por minuto de cada site.

Na pasta `exemplos/`, `exemplo_palavras_chave_educacao.csv` é uma lista real
de pesquisa (educação, gênero e ideologia), com 23 buscas por casa: um teste
maior, de cerca de uma hora para 10 casas por causa do limite.

### Casas legislativas

A lista das casas que usam o SAPL vem com o programa: 1.714 casas, juntando a
lista de 2023 e a do Interlegis de novembro de 2026 (coluna `Fonte`). Antes de
buscar, o programa testa quais sites estão no ar. Para usar uma lista sua,
ponha um `casas_legislativas.xlsx` com as colunas **`UF`** e
**`URL do serviço`** (ex.: `https://sapl.cascavel.pr.leg.br/`) na pasta de
trabalho.

### Pastas de versões anteriores (até a 0.4.0)

Uma pasta com `arquivos_csv/` (o formato antigo) continua funcionando: rode o
`sapyl` dentro dela e ele usa essa pasta como antes. Para passar para a pasta
de trabalho nova, copie as pastas `<nome>_proj/` para ela e as suas
palavras-chave para `palavras_chave.xlsx` (ou `palavras_chave.csv`); os
projetos antigos funcionam como estão.

## Como usar

**Toda vez que for usar**, abra o terminal, digite o comando abaixo e aperte
`Enter` (em qualquer pasta):

```bash
sapyl
```

Quando terminar, escolha **Sair** e feche o terminal. Se aparecer
**`sapyl: command not found`**, veja o fim da
[Instalação](#instalação-uma-vez-só). Quem instalou pelo código ativa o
ambiente antes (veja [Instalar pelo código](#instalar-pelo-código-para-quem-desenvolve)).

Os projetos e as palavras-chave ficam na [pasta de
trabalho](#pasta-de-trabalho), não na pasta em que o terminal está.

O programa mostra um menu no terminal. Escolha com as setas e `Enter`; nas
listas de marcar (os estados), a barra de espaço marca e `Enter` confirma.

1. **O que você quer fazer?** Novo projeto, Retomar um projeto, Atualizar um
   projeto (veja [Atualizar um projeto](#atualizar-um-projeto)), Autoria e
   tramitação (veja [Autoria e tramitação](#autoria-e-tramitação)), Pasta de
   trabalho, Ajuda (resumo de tudo isto) ou Sair.
2. **Palavras-chave:** num projeto novo, o programa mostra as buscas da
   planilha em texto simples (ou diz por que a planilha não serve) e oferece
   usar a planilha, digitar as palavras ou abrir a planilha (veja
   [Palavras-chave](#palavras-chave)).
3. **Nome do projeto:** a pasta será `<nome>_proj/`. Se o nome já existe, o
   programa oferece **retomar** esse projeto ou escolher outro nome; um
   projeto existente nunca é sobrescrito.
4. **Lista de casas** (só aparece depois do primeiro teste completo dos
   sites): usar a lista já testada (com a data
   do teste e quantas casas estavam no ar) ou testar os sites de novo (até
   ~15 min).
5. **Estados:** marque os estados numa lista. Os atalhos *Todos os estados* e
   *Sul e Sudeste* (RJ, SP, RS, SC, MG, ES e PR) ficam no topo. Marque cada
   estado com a **barra de espaço** (só levar o cursor até ele não marca) e
   aperte `Enter`; sem nada marcado, o programa pede para marcar. Antes de
   começar, confira os estados na tela de confirmação.
6. **Quantas casas:** todas as dos estados escolhidos ou um **teste com 10
   casas** (bom para conferir as palavras-chave antes de uma busca completa).
7. **Baixar os textos originais (PDFs)?** Cerca de 10 MB por matéria; uma
   execução completa pode passar de 100 GB.
8. **Confirmação:** um resumo do projeto (estados, casas, palavras, número de
   buscas, PDFs). *Começar*, *Cancelar* (nada é criado) ou *← Voltar*.

Toda pergunta tem **← Voltar**: ele volta uma pergunta, mantendo as respostas
já dadas (no nome do projeto, volta às palavras-chave; nas palavras, ao menu). Na lista de estados, ele é o
primeiro item; no nome, basta deixar vazio e apertar `Enter`. Nas listas de
projetos, *← Voltar* volta ao menu.

As respostas ficam salvas no projeto (`config.json`); ao retomar, nada é
perguntado de novo.

> Comece com o teste de 10 casas para conferir se as palavras-chave estão boas
> antes de uma busca completa.

**Sem as setas.** Quando a entrada não vem de um terminal (por exemplo, as
respostas num arquivo: `sapyl < respostas.txt`), as mesmas perguntas aparecem
numeradas: digite o número da opção, `s` ou `n` nas perguntas de sim ou não, e
as siglas dos estados separadas por vírgula ou espaço (`SP, RJ`, ou
`sul-sudeste`; Enter para todos). *← Voltar* é a última opção numerada; nas
outras perguntas, digite `<` para voltar. O menu principal fica `1` Novo projeto,
`2` Retomar, `3` Atualizar, `4` Autoria e tramitação, `5` Pasta de trabalho,
`6` Ajuda, `7` Sair. Se
os menus com as setas não funcionarem no seu terminal, rode
`SAPYL_MENUS=0 sapyl` (no PowerShell: `$env:SAPYL_MENUS=0; sapyl`) para usar
as perguntas numeradas.

### Retomar um projeto

Rode `sapyl`, escolha **Retomar um projeto** e o projeto na lista. A lista
mostra os projetos do atualizado mais recentemente para o mais antigo, com a
situação de cada um (*concluído*, *concluído com falhas*, *interrompido* ou
*não iniciado*), a data de criação, a da última atualização e o número de
matérias no resultado. Depois de um resumo, escolha *Continuar*. O programa:

- não refaz as buscas que terminaram (e refaz as que ficaram incompletas);
- não raspa de novo as matérias com `status = ok`;
- tenta de novo as matérias com `status = erro`;
- não baixa de novo os PDFs que já estão na pasta.

A retomada usa as palavras-chave salvas no projeto (`config.json`). Se o
arquivo de palavras mudou desde então, o programa avisa quais palavras são
novas e quais saíram, e continua com as salvas. Para buscar palavras novas,
crie um projeto novo.

### Várias casas ao mesmo tempo

O limite de 35 requisições por minuto é **por site**, então o programa ganha
tempo processando várias casas em paralelo, nunca acelerando uma casa. Cada
casa faz, em sequência, as suas buscas, os links, as matérias e (se pedido)
os PDFs; as casas pequenas terminam cedo e não esperam as grandes. O teste
dos sites, o modo atualização e a autoria e tramitação também rodam assim.
A planilha final sai igual à de uma casa por vez (na ordem da tabela de
casas).

Quase todas as casas ficam no **mesmo servidor** do Interlegis (o mesmo
endereço IP). Por isso, além do limite de cada site, há um limite por
servidor: no máximo 150 requisições por minuto, somando todas as casas dele.
Se casas diferentes do mesmo servidor começam a receber `HTTP 429`, o
programa avisa no log e reduz esse limite pela metade até o fim da execução
(nunca abaixo de 35). Nada se perde: as requisições esperam e são feitas de
novo.

Esses valores foram medidos nos sites reais (outubro de 2026), com 50 casas
e 23 palavras. Com 150 por minuto (o padrão desde a versão 0.4.0), o limite
foi mantido por 14 minutos sem nenhum `HTTP 429`, as respostas não ficaram
mais lentas que com 120 e a execução foi 11 % mais rápida. Com 175, as
respostas mais lentas do servidor demoraram 1,5 vez mais, um sinal de
sobrecarga: por isso o padrão não passou de 150. O ganho do paralelismo aparece quando muitas casas têm
trabalho ao mesmo tempo. Se quase todas as matérias são de uma casa só (por
exemplo, uma capital grande), a execução leva o tempo dessa casa, como numa
casa por vez.

Os valores ficam no `config.json` do projeto, na chave `paralelo`:

```json
"paralelo": {"casas_ao_mesmo_tempo": 8, "limite_por_servidor": 150}
```

Só mude se tiver um motivo (por exemplo, um aviso do Interlegis). Para mudar,
edite o arquivo antes de retomar o projeto. `casas_ao_mesmo_tempo` tem de ser
um número inteiro de pelo menos 1 (com 1, uma casa por vez), e
`limite_por_servidor` de pelo menos 35. Um valor inválido para o programa
antes de qualquer requisição, com uma mensagem dizendo o que corrigir.
Projetos criados por versões anteriores não têm essa chave e usam os valores
padrão.

Com Ctrl+C, todas as casas param em poucos segundos (no máximo o tempo de uma
requisição em andamento), e a retomada continua de onde parou.

### Resumo e log

Depois de *Começar*, o terminal mostra as etapas, separadas por linhas em
branco:

```
Projeto val_tui · AC · 23 palavras
Etapa 1 de 2: testando os sites (22 casas)
  20 de 22 casas no ar (fora: 2 dns)

Etapa 2 de 2: busca e raspagem (20 casas, até 8 ao mesmo tempo)

✓ sapl.feijo.ac.leg.br: 23 buscas, 12 matérias
✓ sapl.xapuri.ac.leg.br: 23 buscas, 40 matérias (1 com erro)
```

Embaixo, um painel que se atualiza sozinho:

```
Projeto val_tui · AC · 20 casas no ar · 23 palavras
──────────────────────────────────────────────────
Casas      ━━━━━━━━━━━━╺━━━━━━━━━━━━━━━━━  8 de 20 concluídas (40%)
Tempo      12 min 30 s · faltam ~25 min (estimativa)

Buscas     380 de 460 completas
Matérias   612 raspadas · 3 com erro
PDFs       não pedidos

Em andamento (3)
  sapl.riobranco.ac.leg.br  matérias  45/1126  ╺━━━━━━━━━━━
  sapl.cruzeirodosul.ac.leg.br  buscando  12/23  ━━━━━━╺━━━━━
```

A **estimativa do tempo restante** aparece depois do primeiro minuto,
calculada pelas matérias raspadas por minuto. Acima do painel ficam só as casas
concluídas (`✓`), os avisos e os erros; a linha de cada matéria, página de
busca e PDF, e as falhas esperadas do teste dos sites, vão só para o log. Com
as perguntas numeradas, no lugar do painel aparece a cada minuto um bloco de
duas linhas: casas concluídas, em andamento e na fila; depois buscas,
matérias, PDFs, tempo e tempo restante.

No fim de cada execução aparece um resumo: casas pesquisadas, buscas
incompletas, matérias encontradas, únicas, raspadas e com erro, downloads, o
tempo da execução, o limite usado em cada servidor (e se foi reduzido) e o
caminho do resultado. Depois vêm os **próximos passos**: abrir o resultado
numa planilha, como tentar de novo o que falhou (se houve falhas) e o log
desta execução. Se o resultado tem matérias, o programa oferece buscar logo a
**autoria e a tramitação** delas (veja [Autoria e
tramitação](#autoria-e-tramitação)).

Se algo der errado, a mensagem diz o que fazer, sem o "traceback" do Python:
arquivo de entrada faltando, `config.json` estragado, pasta sem permissão ou
disco cheio. Num erro inesperado, os detalhes vão para o log da execução (ou
para um `sapyl_erro_<data_hora>.log` em `dados_internos/` da pasta de
trabalho, se o erro vier antes de existir um projeto).

Cada execução (novo projeto, retomada, atualização) tem o seu próprio log em
`<nome>_proj/dados_internos/logs/<nome>_<aaaa-mm-dd_hhmmss>_<modo>.log`, com tudo o que
aparece no terminal e mais uma linha para cada requisição feita aos sites.
Projetos criados antes da versão 0.2 também têm um `<nome>.log`, que fica
como estava.

Se o site de uma casa redireciona para outro domínio, o teste das casas grava
o endereço novo em `url_final` (na tabela de casas) e todas as requisições
vão direto para ele. A casa continua identificada pelo endereço original:
`Link Casa`, `Link Materia` e as chaves não mudam.

## Resultados

Tudo fica dentro da pasta `<nome>_proj/`, na pasta de trabalho:

| Arquivo                               | Conteúdo                                              |
|---------------------------------------|-------------------------------------------------------|
| **`<nome>_resultado_final.xlsx`**     | **Planilha final, uma linha por matéria — abra esta** |
| `<nome>_resultado_final.csv`          | O mesmo conteúdo em CSV (UTF-8, separado por vírgula) |
| `downloads/`                          | Textos originais, como `<site>_<id>.pdf`              |
| `dados_internos/`                     | Arquivos do programa (veja abaixo)                    |

No fim de cada execução, o programa pergunta **E agora?**: abrir a planilha
do resultado, abrir a pasta, voltar ao menu ou sair.

O `.xlsx` abre direito no Excel e no LibreOffice (acentos e colunas), com o
cabeçalho fixo. Você pode editá-lo (acrescentar colunas, marcar
`Relevante`): a atualização e a autoria usam o mais recente entre o `.xlsx` e
o `.csv`. Uma célula com mais de 32.767 caracteres (o limite do Excel) é
cortada no `.xlsx`, com `[…]` no fim; o `.csv` tem o texto inteiro.

Em `dados_internos/`:

| Arquivo                               | Conteúdo                                              |
|---------------------------------------|-------------------------------------------------------|
| `casas_resultado.csv`                 | Casas: `url, ativa, motivo, uf, url_final`            |
| `<nome>_paginas_busca.csv`            | Links de matérias de cada página de busca             |
| `<nome>_links_totais.csv`             | Links únicos de matérias encontrados                  |
| `<nome>_materias_legislativas.csv`    | Cada tentativa de raspagem (a mais recente vale)      |
| `<nome>_estado.csv`                   | Progresso, usado para retomar                         |
| `logs/`                               | Um log por execução (`<nome>_<data_hora>_<modo>.log`) |
| `config.json`                         | Respostas dadas ao criar o projeto                    |
| `cache.json`                          | Fonte de cada casa (API/HTML) e nomes já consultados  |

Projetos criados até a versão 0.4.0 têm esses arquivos direto em
`<nome>_proj/` e continuam assim.

### Colunas da planilha final

| Coluna | Conteúdo |
|---|---|
| `Link Materia`, `Link Casa` | Página da matéria e site da casa |
| `Palavras` | Todas as buscas que encontraram a matéria, separadas por `; ` |
| `Titulo`, `Ementa`, `Ano`, `Numero` | Identificação da matéria |
| `Data` | Data de apresentação (`dd/mm/aaaa`) |
| `Observacao`, `Tipo de Materia Legislativa` | Como no SAPL |
| `texto_original` | Link do texto original (PDF) |
| `Indexacao` | Palavras-chave cadastradas pela casa |
| `Em Tramitacao`, `Regime Tramitacao` | `Sim`/`Não`; Ordinária, Urgência… |
| `Materia Anexada` | Matérias às quais esta está anexada |
| `Resultado` | Resultado (aprovada, rejeitada…), quando a casa preenche |
| `Data Publicacao`, `Numero Protocolo` | Quando a casa preenche |
| `Ultima Atualizacao` | Última edição do registro no SAPL (só pela API) |
| `sapl_id` | Número da matéria no SAPL da casa |
| `fonte` | `api` (API do SAPL) ou `html` (página, em versões antigas do SAPL) |
| `status`, `erro` | `ok`, ou `erro` com o motivo (`HTTP 429`, `timeout`…) |
| `raspada_em` | Data e hora da raspagem |
| `arquivo_pdf`, `download_status` | Nome do arquivo baixado; `ok`, `erro` ou `sem_pdf` |

As colunas `Assuntos` e `texto_integral` das versões anteriores saíram: elas
não existem mais nas páginas do SAPL e vinham sempre vazias.

## Atualizar um projeto

Para atualizar os dados de matérias já encontradas (por exemplo, depois de
marcar as relevantes no `_resultado_final.xlsx`):

1. Rode `sapyl`.
2. Escolha **Atualizar um projeto**.
3. Escolha o projeto na lista (só aparecem os que têm resultado final),
   responda às perguntas e confirme.

O resultado é salvo como `<nome>_resultado_final_ATUALIZADO_<dd_mm_aaaa>.xlsx`
(e `.csv`) e os downloads, se pedidos, em `downloads<dd_mm_aaaa>/`. A atualização também
pode ser retomada no mesmo dia.

Colunas que você acrescentou à planilha (anotações, classificações…) passam
para o arquivo atualizado, depois das colunas do programa, na linha da mesma
matéria.

Se a planilha tiver uma coluna **`Relevante`**, o programa pergunta se é para
atualizar só as matérias marcadas. Contam como marcadas: `sim`, `s`, `x`, `1`
ou `true` (maiúsculas e espaços não importam). As demais ficam de fora do
arquivo atualizado e dos downloads.

## Autoria e tramitação

A opção **Autoria e tramitação** do menu acrescenta a uma planilha as colunas `Autoria` (os autores
da matéria) e `Tramite` (a tramitação mais recente: data, unidade local,
unidade de destino e status).

1. Rode `sapyl` e escolha **Autoria e tramitação** (ou aceite a oferta do fim
   de um projeto novo, retomado ou atualizado).
2. Escolha um **projeto** na lista (usa o resultado final mais recente dele,
   inclusive um `_ATUALIZADO_`, `.xlsx` ou `.csv`, o editado por último) ou
   *Outra planilha…* e digite o **caminho de uma planilha** `.csv` ou `.xlsx`
   qualquer com a coluna `Link Materia`.

A planilha de entrada não é alterada. O resultado vai para
`<entrada>_autoria_tramitacao.xlsx` (e `.csv`), ao lado dela, com as colunas
`status_autoria`, `status_tramitacao`, `erro_autoria_tramitacao` e
`fonte_autoria` (`api` ou `html`). Os dados vêm da API do SAPL, ou das páginas
da matéria nas casas sem API; as duas fontes dão o mesmo texto.

Se a execução parar no meio, rode de novo, escolha **Autoria e tramitação** e
a mesma entrada: só o que falta (ou falhou) é buscado de novo.

## Testes

Os testes rodam sem internet, com páginas reais do SAPL salvas em
`tests/fixtures/` (veja o [README das fixtures](https://github.com/leoaucar/sapyl/blob/main/tests/fixtures/README.md)).

```bash
pip install -e ".[dev]"                  # o programa em modo editável, mais pytest e ruff
pytest                                   # todos os testes, com cobertura
pytest tests/test_cliente_http.py -k 429 # só alguns
ruff check . && ruff format --check .    # estilo e formatação
```

Eles também rodam no GitHub Actions a cada push, em Python 3.10 e 3.12, junto
com uma instalação limpa pelo `pip` e com a instalação do README pelo uv no
Windows, no macOS e no Linux (`sapyl --version`). As versões publicadas vão
para o [PyPI](https://pypi.org/project/sapyl/) pelo workflow `publicar.yml`.

## Estrutura do código

O código fica no pacote `sapyl/`. `programa.py`, na raiz, é só um atalho.

| Arquivo                 | Função                                                        |
|-------------------------|---------------------------------------------------------------|
| `sapyl/interface/principal.py` | Comando `sapyl`; menu e fluxos: novo/retomar/atualizar/autoria |
| `sapyl/interface/perguntas.py` | Perguntas: menus com as setas ou opções numeradas      |
| `sapyl/interface/entrada.py`   | Escolha do projeto ou do arquivo, com a situação       |
| `sapyl/interface/status.py`    | Andamento, painel ao vivo e tempo restante             |
| `sapyl/interface/ajuda.py`     | Texto da opção Ajuda                                   |
| `sapyl/colunas.py`      | Nomes das colunas e das etapas (lista única)                  |
| `sapyl/padroes.py`      | Limites e valores padrão; confere o `paralelo` do config.json |
| `sapyl/cliente_http.py` | Cliente HTTP único: limite por site e por servidor, 429, retentativas, log |
| `sapyl/execucao.py`     | Várias casas ao mesmo tempo (threads), Ctrl+C e progresso     |
| `sapyl/casas.py`        | Lista de casas, teste dos sites, UF, filtros                  |
| `sapyl/palavras.py`     | Lê e formata as palavras-chave para a busca                   |
| `sapyl/busca.py`        | Busca página a página em cada casa                            |
| `sapyl/links.py`        | Links de matérias: chave, duplicatas, páginas de busca        |
| `sapyl/materias/`       | Dados de cada matéria: API (`api.py`) ou HTML (`html.py`)     |
| `sapyl/tabela.py`       | Monta a planilha final                                        |
| `sapyl/downloads.py`    | Baixa os textos originais                                     |
| `sapyl/estado.py`       | Progresso em disco, para retomar                              |
| `sapyl/projeto.py`      | Pasta e arquivos do projeto; situação de cada projeto         |
| `sapyl/pasta.py`        | Pasta de trabalho, configurações da pessoa, abrir arquivos    |
| `sapyl/excel.py`        | Planilhas `.xlsx` ao lado dos CSVs; leitura de `.csv` e `.xlsx` |
| `sapyl/dados/`          | Planilha de casas e exemplos de palavras-chave (vêm no pacote) |
| `sapyl/registro.py`     | Log e resumo final                                            |
| `sapyl/autoria.py`      | Autoria e tramitação                                          |

O desenvolvimento segue specs em [`specs/`](https://github.com/leoaucar/sapyl/tree/main/specs) (constituição, stack e uma
pasta por mudança). [`AGENTS.md`](https://github.com/leoaucar/sapyl/blob/main/AGENTS.md) resume as regras para quem (ou
qual agente de IA) for mexer no código.

## Versões

O que mudou em cada versão está em [`CHANGELOG.md`](https://github.com/leoaucar/sapyl/blob/main/CHANGELOG.md) e nas
páginas de cada versão em <https://github.com/leoaucar/sapyl/releases>.
Para ver a versão instalada: `sapyl --version`. O programa avisa quando há
uma versão nova (veja [Atualizar o SAPyL](#atualizar-o-sapyl)).

## Licença

Copyright (C) 2023–2026 Leonardo Nogueira Aucar. Concepção e revisão: Renata
Aquino e Fernanda Moura. Veja [AUTHORS.md](https://github.com/leoaucar/sapyl/blob/main/AUTHORS.md).

Este programa é software livre: você pode usá-lo, estudá-lo, modificá-lo e
redistribuí-lo nos termos da **GNU Affero General Public License, versão 3**
(veja [LICENSE](https://github.com/leoaucar/sapyl/blob/main/LICENSE)). Versões modificadas, inclusive as oferecidas como
serviço pela rede, devem continuar livres sob a mesma licença.

Termo adicional (seção 7, alínea b, da AGPL-3.0): cópias e versões modificadas
devem preservar o aviso de copyright e os créditos de autoria de
[AUTHORS.md](https://github.com/leoaucar/sapyl/blob/main/AUTHORS.md).

Se você usar o programa ou os dados produzidos com ele em pesquisas ou
publicações, pedimos que o cite como indicado em [AUTHORS.md](https://github.com/leoaucar/sapyl/blob/main/AUTHORS.md).
