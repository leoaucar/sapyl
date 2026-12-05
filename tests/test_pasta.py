"""Pasta de trabalho, configurações da pessoa e abrir arquivos (FR-1 a FR-6, FR-23)."""

import json
from pathlib import Path

import pandas as pd
import pytest

from sapyl import dados
from sapyl import pasta as pt
from sapyl.palavras import ler_palavras


def _ambiente(tmp_path, **extra):
    return {'SAPYL_CONFIG': str(tmp_path / 'config'), **extra}


def test_de_detecta_o_formato(tmp_path):
    nova = pt.de(tmp_path / 'nova')
    assert not nova.antiga and nova.entradas == tmp_path / 'nova'
    assert nova.internos == tmp_path / 'nova' / 'dados_internos'
    assert nova.tabela_casas == nova.internos / 'casas_resultado.csv'
    assert nova.historico == nova.internos / '.sapl_historico.json'
    assert nova.planilha_casas == dados.planilha_casas()
    (tmp_path / 'velha' / 'arquivos_csv').mkdir(parents=True)
    velha = pt.de(tmp_path / 'velha')
    assert velha.antiga and velha.entradas == tmp_path / 'velha' / 'arquivos_csv'
    assert velha.internos == tmp_path / 'velha'
    assert velha.tabela_casas == tmp_path / 'velha' / 'arquivos_csv' / 'casas_resultado.csv'
    assert velha.historico == tmp_path / 'velha' / '.sapl_historico.json'
    assert 'formato antigo' in velha.descricao() and 'formato antigo' not in nova.descricao()
    assert pt.de(velha) is velha


def test_planilha_de_casas_da_pasta_tem_prioridade(tmp_path):
    (tmp_path / 'casas_legislativas.xlsx').write_bytes(b'x')
    assert pt.de(tmp_path).planilha_casas == tmp_path / 'casas_legislativas.xlsx'


def test_ordem_de_resolucao(tmp_path):
    amb = _ambiente(tmp_path)
    atual = tmp_path / 'atual'
    atual.mkdir()
    assert pt.resolver(None, amb, atual) is None  # primeiro uso
    salva = tmp_path / 'salva'
    salva.mkdir()
    pt.salvar_preferencia(salva, amb)
    assert pt.resolver(None, amb, atual).raiz == salva
    assert pt.resolver(None, amb, atual).origem == pt.SALVA
    assert pt.resolver(None, amb, atual).pode_trocar
    (atual / 'arquivos_csv').mkdir()
    r = pt.resolver(None, amb, atual)
    assert (r.raiz, r.origem, r.antiga) == (atual, pt.ATUAL, True)
    assert not r.pode_trocar
    env = _ambiente(tmp_path, SAPYL_PASTA=str(tmp_path / 'env'))
    assert pt.resolver(None, env, atual).origem == pt.AMBIENTE
    assert pt.resolver(tmp_path / 'arg', env, atual).origem == pt.ARGUMENTO


def test_pasta_guardada_que_sumiu_e_arquivo_estragado(tmp_path):
    amb = _ambiente(tmp_path)
    pt.salvar_preferencia(tmp_path / 'sumiu', amb)
    assert pt.resolver(None, amb, tmp_path) is None
    arquivo = Path(amb['SAPYL_CONFIG']) / 'config.json'
    arquivo.write_text('{', encoding='utf-8')
    assert pt.ler_preferencia(amb) is None
    arquivo.write_text('[1]', encoding='utf-8')
    assert pt.ler_preferencia(amb) is None
    pt.salvar_preferencia(tmp_path, amb)  # substitui o arquivo estragado
    assert json.loads(arquivo.read_text())['pasta_de_trabalho'] == str(tmp_path)


def test_configuracoes_gravar_uma_chave_mantem_as_outras(tmp_path):
    amb = _ambiente(tmp_path)
    assert pt.ler_configuracoes(amb) == {}
    pt.salvar_preferencia(tmp_path, amb)
    pt.gravar_configuracao('avisar_versao_nova', False, amb)
    assert pt.ler_configuracoes(amb) == {
        'pasta_de_trabalho': str(tmp_path),
        'avisar_versao_nova': False,
    }
    pt.salvar_preferencia(tmp_path / 'outra', amb)
    assert pt.ler_configuracoes(amb)['avisar_versao_nova'] is False
    arquivo = Path(amb['SAPYL_CONFIG']) / 'config.json'
    assert not arquivo.with_name('config.json.tmp').exists()


def test_gravar_json_cria_a_pasta_e_troca_o_arquivo_de_uma_vez(tmp_path):
    arquivo = tmp_path / 'nova' / 'x.json'
    pt.gravar_json(arquivo, {'a': 'ç'})
    pt.gravar_json(arquivo, {'b': 1})
    assert json.loads(arquivo.read_text(encoding='utf-8')) == {'b': 1}
    assert [p.name for p in arquivo.parent.iterdir()] == ['x.json']


def test_pasta_de_configuracao_por_sistema(tmp_path):
    casa = tmp_path
    assert pt.pasta_de_configuracao({}, 'linux', casa) == casa / '.config' / 'sapyl'
    assert pt.pasta_de_configuracao({'XDG_CONFIG_HOME': '/x'}, 'linux', casa) == Path('/x/sapyl')
    assert pt.pasta_de_configuracao({}, 'darwin', casa) == (
        casa / 'Library' / 'Application Support' / 'sapyl'
    )
    assert pt.pasta_de_configuracao({'APPDATA': '/ad'}, 'win32', casa) == Path('/ad/sapyl')
    assert pt.pasta_de_configuracao({'SAPYL_CONFIG': '/c'}, 'win32', casa) == Path('/c')


def test_pasta_documentos_por_sistema(tmp_path):
    casa = tmp_path
    assert pt.pasta_documentos('linux', casa) == casa  # sem Documentos nem XDG
    (casa / 'Documents').mkdir()
    assert pt.pasta_documentos('linux', casa) == casa / 'Documents'
    (casa / '.config').mkdir()
    (casa / '.config' / 'user-dirs.dirs').write_text(
        '# comentário\nXDG_DOCUMENTS_DIR="$HOME/Documentos"\n', encoding='utf-8'
    )
    assert pt.pasta_documentos('linux', casa) == casa / 'Documentos'
    assert pt.pasta_padrao(sistema='linux', casa=casa) == casa / 'Documentos' / 'SAPyL'
    assert pt.pasta_documentos('darwin', casa) == casa / 'Documents'
    assert pt.pasta_documentos('win32', casa, windows=lambda: Path('/od/Docs')) == Path('/od/Docs')
    assert pt.pasta_documentos('win32', casa, windows=lambda: None) == casa / 'Documents'


def test_xdg_apontando_para_a_casa_e_ignorado(tmp_path):
    (tmp_path / '.config').mkdir()
    (tmp_path / '.config' / 'user-dirs.dirs').write_text(
        'XDG_DOCUMENTS_DIR="$HOME/"\n', encoding='utf-8'
    )
    assert pt.pasta_documentos('linux', tmp_path) == tmp_path


def test_preparar_cria_o_que_falta_sem_trocar_nada(tmp_path):
    pasta = pt.de(tmp_path / 'SAPyL')
    pt.preparar(pasta)
    raiz = tmp_path / 'SAPyL'
    assert {p.name for p in raiz.iterdir()} == {'palavras_chave.xlsx', 'LEIA-ME.txt', 'exemplos'}
    assert sorted(p.name for p in (raiz / 'exemplos').iterdir()) == [
        p.name for p in dados.exemplos()
    ]
    folhas = pd.read_excel(raiz / 'palavras_chave.xlsx', sheet_name=None)
    assert list(folhas) == ['Palavras', 'Exemplos']
    assert list(folhas['Palavras'].columns) == ['Palavras'] and folhas['Palavras'].empty
    assert 'plano diretor' in folhas['Exemplos']['Palavras'].tolist()
    # a planilha vazia é lida como "sem palavras" (o programa explica)
    with pytest.raises(Exception, match='nenhuma palavra-chave'):
        ler_palavras(raiz)
    (raiz / 'LEIA-ME.txt').write_text('meu', encoding='utf-8')
    pd.DataFrame({'Palavras': ['x']}).to_excel(raiz / 'palavras_chave.xlsx', index=False)
    pt.preparar(pasta)
    assert (raiz / 'LEIA-ME.txt').read_text(encoding='utf-8') == 'meu'
    assert ler_palavras(raiz) == ['x']


def test_preparar_nao_cria_planilha_se_ha_csv_e_nao_mexe_na_antiga(tmp_path):
    tmp_path.joinpath('palavras_chave.csv').write_text('Palavras\nx\n', encoding='utf-8')
    pt.preparar(pt.de(tmp_path))
    assert not (tmp_path / 'palavras_chave.xlsx').exists()
    velha = tmp_path / 'velha'
    (velha / 'arquivos_csv').mkdir(parents=True)
    pt.preparar(pt.de(velha))
    assert [p.name for p in velha.iterdir()] == ['arquivos_csv']


def test_projetos_em(tmp_path):
    (tmp_path / 'a_proj').mkdir()
    (tmp_path / 'b_proj').mkdir()
    (tmp_path / 'c_proj.txt').write_text('')
    assert pt.projetos_em(tmp_path) == 2


def test_abrir_por_sistema(tmp_path):
    chamadas = []

    def executar(comando, **kwargs):
        chamadas.append(comando)

    assert pt.abrir(tmp_path, 'linux', executar, lambda c: '/usr/bin/' + c)
    assert pt.abrir(tmp_path, 'darwin', executar, lambda c: '/usr/bin/' + c)
    assert chamadas == [['xdg-open', str(tmp_path)], ['open', str(tmp_path)]]
    assert not pt.abrir(tmp_path, 'linux', executar, lambda c: None)

    def falhar(comando, **kwargs):
        raise OSError('sem tela')

    assert not pt.abrir(tmp_path, 'linux', falhar, lambda c: '/x')
