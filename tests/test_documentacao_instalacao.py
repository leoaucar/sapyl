"""Os comandos de instalação documentados são os mesmos que o CI roda (FR-7, FR-8).

Os comandos ficam só aqui: mudar um deles exige mudar o CI (e a documentação)
junto, ou este teste falha.
"""

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

INSTALAR_UV_WINDOWS = (
    'powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"'
)
INSTALAR_UV_UNIX = 'curl -LsSf https://astral.sh/uv/install.sh | sh'
INSTALAR_SAPYL = 'uv tool install --python 3.12 sapyl'
ATUALIZAR_SAPYL = 'uv tool upgrade sapyl'
DESINSTALAR_SAPYL = 'uv tool uninstall sapyl'


def _ler(*partes):
    return RAIZ.joinpath(*partes).read_text(encoding='utf-8')


def test_ci_roda_os_comandos_documentados():
    ci = _ler('.github', 'workflows', 'tests.yml')
    job = ci.split('\n  instalacao-uv:\n', 1)[1]
    assert f'run: {INSTALAR_UV_WINDOWS}\n' in job
    assert f'run: {INSTALAR_UV_UNIX}\n' in job
    # no CI, a wheel desta versão do código no lugar do nome do pacote
    assert f'run: {INSTALAR_SAPYL.removesuffix("sapyl")}dist/*.whl\n' in job
    for sistema in ('ubuntu-latest', 'windows-latest', 'macos-latest'):
        assert sistema in job


def _secao_do_readme(titulo):
    readme = _ler('README.md')
    inicio = readme.index(f'\n{titulo}\n')
    proxima = readme.find('\n## ', inicio + 1)
    return readme[inicio : proxima if proxima != -1 else None]


def test_readme_tem_os_comandos_na_instalacao():
    instalacao = _secao_do_readme('## Instalação (uma vez só)')
    for comando in (INSTALAR_UV_WINDOWS, INSTALAR_UV_UNIX, INSTALAR_SAPYL):
        assert f'\n{comando}\n' in instalacao, comando  # sozinho na linha, para copiar
    assert f'\n{ATUALIZAR_SAPYL}\n' in instalacao
    assert f'\n{DESINSTALAR_SAPYL}\n' in instalacao
    assert 'uv tool update-shell' in instalacao
    # o uv vem primeiro; o caminho pelo código fica numa seção para quem desenvolve
    assert instalacao.index(INSTALAR_UV_UNIX) < instalacao.index('git clone')
    assert '### Instalar pelo código (para quem desenvolve)' in instalacao
    assert '### Atualizar o SAPyL' in instalacao  # âncora do aviso de versão nova


def test_como_usar_nao_pede_para_ativar_ambiente():
    como_usar = _secao_do_readme('## Como usar').split('\n1. **O que você quer fazer?**')[0]
    assert 'activate' not in como_usar.lower() and 'Activate.ps1' not in como_usar


def test_pagina_tem_os_comandos():
    pagina = _ler('docs', 'index.html')
    for comando in (INSTALAR_UV_WINDOWS, INSTALAR_UV_UNIX, INSTALAR_SAPYL):
        assert f'<code>{comando}</code>' in pagina, comando
    for comando in (ATUALIZAR_SAPYL, DESINSTALAR_SAPYL, 'uv tool update-shell'):
        assert f'<code>{comando}</code>' in pagina, comando


def test_ajuda_do_programa_tem_o_comando_de_atualizar():
    from sapyl import versao_nova
    from sapyl.interface import ajuda

    assert f'    {ATUALIZAR_SAPYL}\n' in ajuda.TEXTO
    assert versao_nova.COMANDO_UV == ATUALIZAR_SAPYL
