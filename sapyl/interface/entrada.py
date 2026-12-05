"""Escolha do projeto (ou do arquivo) em cada opção do menu.

As perguntas passam por `Perguntas` (menus com as setas ou opções
numeradas, veja `perguntas.py`). Nada aqui cria pastas: o projeto novo só é
criado quando a pessoa confirma (veja `principal`).
"""

from collections.abc import Callable, Sequence
from datetime import datetime
from pathlib import Path

from sapyl import pasta as trabalho
from sapyl.interface.perguntas import TECLA_VOLTAR, Opcao, Perguntas, Voltar
from sapyl.padroes import EntradaInvalida
from sapyl.palavras import arquivo_de_palavras, descrever, ler_palavras, preparar_termos
from sapyl.projeto import Projeto, Situacao, nome_limpo, projetos_existentes, situacao

OUTRO_CSV = '__outro_csv__'

PERGUNTA_PRIMEIRO_USO = 'Onde o SAPyL deve guardar os seus arquivos?'
PERGUNTA_OUTRA_PASTA = 'Caminho da pasta (será criada, se não existir)'
TEXTO_PRIMEIRO_USO = (
    '\nO SAPyL guarda numa pasta de trabalho a planilha de palavras-chave e os\n'
    'projetos (os resultados). Sugestão: {padrao}\n'
    'Dá para trocar depois, no menu, em "Pasta de trabalho".'
)
# Por que a pasta não pode ser trocada pelo menu, conforme a origem dela
MOTIVO_SEM_TROCA = {
    trabalho.ARGUMENTO: 'Esta pasta foi dada ao abrir o programa.',
    trabalho.AMBIENTE: 'Esta pasta vem da variável SAPYL_PASTA; para trocar, mude-a.',
    trabalho.ATUAL: (
        'Esta pasta tem arquivos_csv/ (formato antigo) e por isso é usada quando o sapyl '
        'é aberto nela. Para usar a pasta de trabalho guardada, abra o sapyl em outra pasta.'
    ),
}

PERGUNTA_NOME = 'Nome do projeto (a pasta será <nome>_proj/)'
PERGUNTA_ENTRADA_AUTORIA = 'De onde vêm as matérias?'
PERGUNTA_CSV = 'Caminho da planilha, .csv ou .xlsx (com a coluna Link Materia)'


def validar_nome(nome: str) -> str | None:
    """Mensagem de erro do nome do projeto, ou None se está bom."""
    if not nome:
        return 'O nome não pode ficar vazio.'
    if '/' in nome or '\\' in nome:
        return 'Não use barras ( / ou \\ ) no nome.'
    return None


def _validar_pasta(resposta: str) -> str | None:
    if not resposta:
        return 'Digite o caminho de uma pasta.'
    caminho = Path(resposta).expanduser()
    if caminho.exists() and not caminho.is_dir():
        return f'"{resposta}" é um arquivo, não uma pasta.'
    return None


def perguntar_outra_pasta(perguntas: Perguntas, atual: Path) -> Path:
    """Um caminho de pasta digitado (`~` vale; relativo à pasta `atual`). Pode lançar Voltar."""
    resposta = perguntas.texto(PERGUNTA_OUTRA_PASTA, _validar_pasta, voltar=True)
    caminho = Path(resposta).expanduser()
    return (caminho if caminho.is_absolute() else atual / caminho).absolute()


def primeiro_uso(
    perguntas: Perguntas, atual: Path, padrao: Path | None = None
) -> trabalho.PastaDeTrabalho | None:
    """Tela do primeiro uso (FR-2): a pasta sugerida, outra, a atual (se tem projetos) ou sair.

    A escolha fica guardada nas configurações da pessoa. Devolve None para sair.
    """
    padrao = padrao or trabalho.pasta_padrao()
    perguntas.mostrar(TEXTO_PRIMEIRO_USO.format(padrao=padrao))
    while True:
        opcoes = [
            Opcao(f'Usar esta pasta ({padrao})', 'padrao'),
            Opcao('Escolher outra pasta', 'outra'),
        ]
        projetos = trabalho.projetos_em(atual)
        if projetos and atual != padrao:
            plural = 's' if projetos > 1 else ''
            opcoes.append(
                Opcao(f'Usar a pasta atual ({atual}, {projetos} projeto{plural})', 'atual')
            )
        opcoes.append(Opcao('Sair', 'sair'))
        escolha = perguntas.escolher(PERGUNTA_PRIMEIRO_USO, opcoes)
        if escolha == 'sair':
            return None
        if escolha == 'outra':
            try:
                raiz = perguntar_outra_pasta(perguntas, atual)
            except Voltar:
                continue
        else:
            raiz = padrao if escolha == 'padrao' else atual
        raiz.mkdir(parents=True, exist_ok=True)
        trabalho.salvar_preferencia(raiz)
        return trabalho.de(raiz, trabalho.ESCOLHIDA)


# --- Palavras-chave de um projeto novo (FR-11 a FR-13) -------------------------

PLANILHA, DIGITADAS = 'planilha', 'digitadas'
PERGUNTA_PALAVRAS = 'De onde vêm as palavras-chave?'
PERGUNTA_BUSCA = 'Busca {n} (Enter vazio para terminar; {voltar} volta)'
PERGUNTA_PLANILHA_ABERTA = (
    'Preencha a coluna Palavras, salve e feche a planilha; depois aperte Enter'
)
DICA_DIGITAR = (
    '\nUma busca por linha. Termos separados por vírgula são buscados juntos:\n'
    '  plano diretor                   a expressão exata\n'
    '  orçamento, emenda impositiva    os dois termos juntos na mesma matéria'
)


def texto_das_palavras(palavras: Sequence[str]) -> str:
    """Lista numerada das buscas em palavras (nunca na sintaxe do SAPL)."""
    linhas = [f'Palavras-chave ({len(palavras)} busca{"s" if len(palavras) != 1 else ""}):']
    linhas += [f'  {i}. {descrever(p)}' for i, p in enumerate(palavras, start=1)]
    return '\n'.join(linhas)


def digitar_palavras(perguntas: Perguntas) -> list[str]:
    """Buscas digitadas, uma por pergunta, até uma linha vazia. `<` lança Voltar."""
    linhas: list[str] = []
    perguntas.mostrar(DICA_DIGITAR)

    def validar(resposta: str) -> str | None:
        if not resposta and not linhas:
            return 'Digite pelo menos uma busca.'
        return None

    while True:
        texto = PERGUNTA_BUSCA.format(n=len(linhas) + 1, voltar=TECLA_VOLTAR)
        resposta = perguntas.texto(texto, validar)
        if resposta == TECLA_VOLTAR:
            raise Voltar
        if not resposta:
            return linhas
        linhas.append(resposta)


def escolher_palavras(
    pasta: trabalho.PastaDeTrabalho,
    perguntas: Perguntas,
    abrir: Callable[[Path], bool] = trabalho.abrir,
) -> tuple[list[str], str]:
    """As buscas de um projeto novo e de onde vieram (`planilha` ou `digitadas`).

    Mostra as palavras da planilha (ou por que ela não serve) e oferece: usar a
    planilha (só se ela serve), digitar as palavras, ou abrir a planilha para
    editar e ler de novo. `← Voltar` lança `Voltar` (de volta ao menu).
    """
    while True:
        try:
            linhas = ler_palavras(pasta.entradas)
            perguntas.mostrar('\n' + texto_das_palavras(preparar_termos(linhas)))
        except EntradaInvalida as erro:
            linhas = []
            perguntas.mostrar(f'\n{erro}')
        opcoes = []
        if linhas:
            n = len(linhas)
            opcoes.append(Opcao(f'Usar a planilha ({n} busca{"s" if n != 1 else ""})', PLANILHA))
        opcoes += [
            Opcao('Digitar as palavras agora', DIGITADAS),
            Opcao('Abrir a planilha de palavras-chave', 'abrir'),
        ]
        escolha = perguntas.escolher(PERGUNTA_PALAVRAS, opcoes, voltar=True)
        if escolha == PLANILHA:
            return linhas, PLANILHA
        if escolha == DIGITADAS:
            try:
                digitadas = digitar_palavras(perguntas)
            except Voltar:
                continue
            perguntas.mostrar('\n' + texto_das_palavras(preparar_termos(digitadas)))
            return digitadas, DIGITADAS
        caminho = arquivo_de_palavras(pasta.entradas) or pasta.palavras_xlsx
        if not caminho.exists():
            trabalho.criar_modelo_palavras(caminho)
        if not abrir(caminho):
            perguntas.mostrar(f'Não consegui abrir a planilha. Abra-a por fora: {caminho}')
        perguntas.texto(PERGUNTA_PLANILHA_ABERTA, lambda resposta: None)


def em_passos(passos: Sequence[Callable[[], object]]) -> None:
    """Roda as perguntas em ordem; `Voltar` numa delas repete a anterior.

    Cada passo guarda a resposta onde quiser (as anteriores ficam). `Voltar`
    no primeiro passo é repassado a quem chamou.
    """
    i = 0
    while i < len(passos):
        try:
            passos[i]()
            i += 1
        except Voltar:
            if i == 0:
                raise
            i -= 1


def abrir_ou_criar(
    raiz: str | Path, perguntas: Perguntas, voltar: bool = False
) -> tuple[Projeto, bool]:
    """Pergunta o nome. Devolve (Projeto, novo); a pasta de um projeto novo não é criada.

    Se o nome já existe, oferece retomar esse projeto ou escolher outro nome
    (`← Voltar` ali também pergunta o nome de novo). Um projeto existente
    nunca é sobrescrito. Com `voltar`, `Voltar` no nome é repassado.
    """
    while True:
        nome = nome_limpo(perguntas.texto(PERGUNTA_NOME, validar_nome, voltar=voltar))
        projeto = Projeto(raiz, nome)
        if not projeto.pasta.exists():
            return projeto, True
        try:
            escolha = perguntas.escolher(
                f'O projeto "{nome}" já existe.',
                [Opcao('Retomar este projeto', 'retomar'), Opcao('Escolher outro nome', 'outro')],
                voltar=True,
            )
        except Voltar:
            continue
        if escolha == 'retomar':
            return projeto, False


def resultado_mais_recente(projeto: Projeto) -> Path | None:
    """O resultado final do projeto, ou o `_ATUALIZADO_` mais novo, se houver um.

    Conta o `.csv` e o `.xlsx` de cada um: o editado por último vale.
    """
    candidatos = [
        projeto.final,
        projeto.final_xlsx,
        *projeto.pasta.glob(f'{projeto.nome}_resultado_final_ATUALIZADO_*.csv'),
        *projeto.pasta.glob(f'{projeto.nome}_resultado_final_ATUALIZADO_*.xlsx'),
    ]
    existentes = [c for c in candidatos if c.is_file()]
    return max(existentes, key=lambda c: c.stat().st_mtime) if existentes else None


def rotulo_do_projeto(projeto: Projeto, sit: Situacao | None = None) -> str:
    """`nome — concluído · criado em 28/10/2026 · atualizado em 30/10/2026 14:05 · …`."""
    return f'{projeto.nome} — {(sit or situacao(projeto)).texto()}'


def mais_recentes_primeiro(projetos: Sequence[Projeto]) -> list[tuple[Projeto, Situacao]]:
    """(projeto, situação), do atualizado mais recentemente para o mais antigo (FR-25).

    Projetos sem data vão para o fim; empates, em ordem alfabética.
    """
    pares = [(p, situacao(p)) for p in projetos]
    pares.sort(key=lambda par: par[0].nome)
    pares.sort(key=lambda par: par[1].atualizado or datetime.min, reverse=True)
    return pares


def escolher_projeto(
    raiz: str | Path, perguntas: Perguntas, texto: str, so_com_resultado: bool = False
) -> Projeto | None:
    """Um projeto da lista (`<nome>_proj/` na pasta), com a situação de cada um.

    Devolve None se não há projetos (avisa) ou se a pessoa escolhe `← Voltar`.
    """
    projetos = [Projeto(raiz, nome) for nome in projetos_existentes(raiz)]
    if so_com_resultado:
        projetos = [p for p in projetos if p.resultado is not None]
    if not projetos:
        tipo = 'com resultado final ' if so_com_resultado else ''
        perguntas.mostrar(f'Nenhum projeto {tipo}nesta pasta ({Path(raiz).resolve()}).')
        return None
    opcoes = [
        Opcao(rotulo_do_projeto(p, sit), p.nome) for p, sit in mais_recentes_primeiro(projetos)
    ]
    try:
        return Projeto(raiz, perguntas.escolher(texto, opcoes, voltar=True))
    except Voltar:
        return None


def _csv_em(raiz: str | Path, resposta: str) -> Path:
    caminho = Path(resposta).expanduser()
    return caminho if caminho.is_absolute() else Path(raiz) / caminho


def perguntar_csv(raiz: str | Path, perguntas: Perguntas, voltar: bool = False) -> Path:
    """Caminho de uma planilha `.csv` ou `.xlsx` que existe (relativo à pasta de trabalho)."""

    def validar(resposta: str) -> str | None:
        if not resposta:
            return 'Digite o caminho do arquivo.'
        caminho = _csv_em(raiz, resposta)
        if not caminho.is_file() or caminho.suffix.lower() not in ('.csv', '.xlsx'):
            return f'Não encontrei a planilha "{resposta}" (.csv ou .xlsx). Confira o caminho.'
        return None

    return _csv_em(raiz, perguntas.texto(PERGUNTA_CSV, validar, voltar=voltar))


def escolher_entrada_autoria(
    raiz: str | Path, perguntas: Perguntas
) -> tuple[Path, Projeto | None] | None:
    """Um projeto com resultado (usa o mais recente) ou um CSV avulso.

    Devolve (planilha de entrada, projeto ou None para um CSV avulso), ou None
    se a pessoa volta ao menu (`← Voltar` na lista, ou no caminho quando não há
    projetos; no caminho escolhido pela lista, `← Voltar` volta à lista).
    """
    projetos = [Projeto(raiz, nome) for nome in projetos_existentes(raiz)]
    projetos = [p for p in projetos if resultado_mais_recente(p) is not None]
    if not projetos:
        try:
            return perguntar_csv(raiz, perguntas, voltar=True), None
        except Voltar:
            return None
    opcoes = [
        Opcao(rotulo_do_projeto(p, sit), p.nome) for p, sit in mais_recentes_primeiro(projetos)
    ]
    opcoes.append(Opcao('Outra planilha (.csv ou .xlsx)…', OUTRO_CSV))
    while True:
        try:
            escolha = perguntas.escolher(PERGUNTA_ENTRADA_AUTORIA, opcoes, voltar=True)
        except Voltar:
            return None
        if escolha != OUTRO_CSV:
            break
        try:
            return perguntar_csv(raiz, perguntas, voltar=True), None
        except Voltar:
            continue
    projeto = Projeto(raiz, escolha)
    return resultado_mais_recente(projeto) or projeto.final, projeto
