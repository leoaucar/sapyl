"""Projetos: criar, retomar, nunca sobrescrever, configuração salva, situação."""

import os
from datetime import datetime

from sapyl import projeto as gp


def test_config_ida_e_volta(tmp_path):
    projeto = gp.Projeto(tmp_path, 'p')
    projeto.pasta.mkdir()
    assert gp.carregar_config(projeto) is None
    config = {
        'palavras': ['"plano+diretor"', '"orçamento"+"emenda+impositiva"'],
        'sul_sudeste': False,
        'limite': '4',
        'downloads': True,
        'reusar_tabela': True,
    }
    gp.salvar_config(projeto, config)
    assert gp.carregar_config(projeto) == config


def test_caminhos_do_modo_atualizacao(tmp_path):
    projeto = gp.Projeto(tmp_path, 'p', data='24_10_2026')
    assert projeto.final.name == 'p_resultado_final_ATUALIZADO_24_10_2026.csv'
    assert projeto.estado.name == 'p_estado_ATUALIZADO_24_10_2026.csv'
    assert projeto.materias.name == 'p_materias_legislativas_ATUALIZADO_24_10_2026.csv'
    assert projeto.downloads.name == 'downloads24_10_2026'
    assert projeto.links.name == 'p_links_totais.csv'


# ---- situação do projeto (FR-4a) ----

CABECALHO = 'etapa,chave,status,erro,quando\n'


def _projeto(tmp_path, nome='p'):
    projeto = gp.Projeto(tmp_path, nome)
    projeto.criar()
    return projeto


def _log(projeto, quando, modo='novo'):
    pasta = projeto.logs
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / f'{projeto.nome}_{quando}_{modo}.log'
    caminho.write_text('x')
    return caminho


def _datar(caminho, quando):
    t = datetime.strptime(quando, '%Y-%m-%d_%H%M%S').timestamp()
    os.utime(caminho, (t, t))


def _final(projeto, linhas, quando):
    projeto.final.write_text('Link Materia,Ementa\n' + ''.join(linhas), encoding='utf-8')
    _datar(projeto.final, quando)


def test_criar_so_quando_pedido(tmp_path):
    projeto = gp.Projeto(tmp_path, 'novo')
    assert not projeto.pasta.exists()
    projeto.criar()
    projeto.criar()  # de novo não dá erro
    assert projeto.pasta.is_dir()


def test_nao_iniciado(tmp_path):
    s = gp.situacao(_projeto(tmp_path))
    assert (s.rotulo, s.materias) == (gp.NAO_INICIADO, None)
    assert s.texto() == 'não iniciado · criado em ? · atualizado em ? · ? matérias'


def test_concluido_conta_as_materias_mesmo_com_quebra_de_linha(tmp_path):
    projeto = _projeto(tmp_path)
    projeto.estado.write_text(
        CABECALHO + 'materia,h/1,ok,,x\nmateria,h/2,erro,,x\nmateria,h/2,ok,,x\n', encoding='utf-8'
    )
    _log(projeto, '2026-10-28_100000')
    _log(projeto, '2026-10-29_100000', 'autoria')  # autoria não conta como execução
    _final(projeto, ['a,"uma\nementa"\n', 'b,c\n'], '2026-10-28_120000')
    s = gp.situacao(projeto)
    assert (s.rotulo, s.materias) == (gp.CONCLUIDO, 2)
    assert s.criado == datetime(2026, 10, 28, 10, 0)  # o log mais antigo, de qualquer modo
    assert s.atualizado > s.criado  # os logs foram escritos agora
    assert s.texto().startswith('concluído · criado em 28/10/2026 · atualizado em ')
    assert s.texto().endswith(' · 2 matérias')


def test_concluido_com_falhas(tmp_path):
    for linha in (
        'materia,h/1,erro,timeout,x\n',
        'busca,h|"a",incompleta,,x\n',
        'pdf,h/1,erro,HTTP 500,x\n',
    ):
        projeto = _projeto(tmp_path, nome=str(abs(hash(linha))))
        projeto.estado.write_text(CABECALHO + linha, encoding='utf-8')
        _log(projeto, '2026-10-28_100000')
        _final(projeto, ['a,b\n'], '2026-10-28_120000')
        assert gp.situacao(projeto).rotulo == gp.CONCLUIDO_COM_FALHAS


def test_interrompido_sem_final_ou_com_final_de_antes(tmp_path):
    projeto = _projeto(tmp_path)
    projeto.estado.write_text(CABECALHO + 'materia,h/1,ok,,x\n', encoding='utf-8')
    _log(projeto, '2026-10-28_100000')
    assert gp.situacao(projeto).rotulo == gp.INTERROMPIDO
    _final(projeto, ['a,b\n'], '2026-10-28_120000')
    _log(projeto, '2026-10-29_090000', 'retomada')  # retomada que parou no meio
    s = gp.situacao(projeto)
    assert (s.rotulo, s.materias) == (gp.INTERROMPIDO, 1)
    assert s.ultima_execucao == datetime(2026, 10, 29, 9, 0)


def test_projeto_antigo_sem_logs_usa_a_data_do_estado(tmp_path):
    projeto = _projeto(tmp_path)
    projeto.estado.write_text(CABECALHO + 'materia,h/1,ok,,x\n', encoding='utf-8')
    _datar(projeto.estado, '2026-10-20_100000')
    _final(projeto, ['a,b\n'], '2026-10-20_100500')
    s = gp.situacao(projeto)
    assert (s.rotulo, s.ultima_execucao.date().isoformat()) == (gp.CONCLUIDO, '2026-10-20')


def test_ler_a_situacao_nao_muda_o_estado(tmp_path):
    projeto = _projeto(tmp_path)
    conteudo = CABECALHO + 'materia,h/1,erro,x,y\nmateria,h/2,ok,,y\nlinha cortada'
    projeto.estado.write_text(conteudo, encoding='utf-8')
    antes = projeto.estado.stat().st_mtime_ns
    gp.situacao(projeto)
    assert projeto.estado.read_text(encoding='utf-8') == conteudo
    assert projeto.estado.stat().st_mtime_ns == antes


def test_milhar_com_ponto():
    s = gp.Situacao(gp.CONCLUIDO, datetime(2026, 10, 28), datetime(2026, 10, 30, 14, 5), 1189)
    assert s.texto() == (
        'concluído · criado em 28/10/2026 · atualizado em 30/10/2026 14:05 · 1.189 matérias'
    )
    assert gp.Situacao(gp.CONCLUIDO, None, None, 1).texto().endswith('1 matéria')


def test_criado_pela_primeira_linha_do_estado_ou_pelo_config(tmp_path):
    projeto = _projeto(tmp_path)
    projeto.config.write_text('{}', encoding='utf-8')
    _datar(projeto.config, '2026-10-01_080000')
    assert gp.criado_em(projeto) == datetime(2026, 10, 1, 8, 0)  # só o config.json
    projeto.estado.write_text(CABECALHO + 'materia,h/1,ok,,05/10/2026 09:30:00\n', encoding='utf-8')
    assert gp.criado_em(projeto) == datetime(2026, 10, 5, 9, 30)  # a 1ª linha do estado
    _log(projeto, '2026-10-04_070000', 'novo')
    assert gp.criado_em(projeto) == datetime(2026, 10, 4, 7, 0)  # o log mais antigo


def test_atualizado_conta_qualquer_arquivo_e_os_logs(tmp_path):
    projeto = _projeto(tmp_path)
    assert gp.atualizado_em(projeto) is None
    projeto.estado.write_text(CABECALHO, encoding='utf-8')
    _datar(projeto.estado, '2026-10-20_100000')
    log = _log(projeto, '2026-10-21_100000', 'autoria')
    _datar(log, '2026-10-22_110000')
    assert gp.atualizado_em(projeto) == datetime(2026, 10, 22, 11, 0)


# ---- pasta do projeto: dados_internos/ e formato antigo (FR-19, FR-20) ----


def test_projeto_novo_guarda_os_internos_em_dados_internos(tmp_path):
    projeto = gp.Projeto(tmp_path, 'p')
    projeto.criar()
    internos = tmp_path / 'p_proj' / 'dados_internos'
    assert projeto.internos == internos and internos.is_dir()
    for caminho in (
        projeto.estado,
        projeto.materias,
        projeto.links,
        projeto.paginas,
        projeto.casas,
        projeto.cache,
        projeto.config,
        projeto.logs,
    ):
        assert caminho.parent == internos
    assert projeto.final == tmp_path / 'p_proj' / 'p_resultado_final.csv'
    assert projeto.final_xlsx == tmp_path / 'p_proj' / 'p_resultado_final.xlsx'
    assert projeto.downloads == tmp_path / 'p_proj' / 'downloads'
    atualizacao = gp.Projeto(tmp_path, 'p', data='05_12_2026')
    assert atualizacao.final.parent == projeto.pasta
    assert atualizacao.estado.parent == internos


def test_projeto_antigo_fica_como_esta(tmp_path):
    pasta = tmp_path / 'v_proj'
    pasta.mkdir()
    (pasta / 'v_estado.csv').write_text(CABECALHO, encoding='utf-8')
    projeto = gp.Projeto(tmp_path, 'v')
    assert projeto.internos == pasta
    assert projeto.estado == pasta / 'v_estado.csv'
    assert projeto.logs == pasta / 'logs'
    projeto.criar()
    assert not (pasta / 'dados_internos').exists()
    for marca in ('config.json', 'logs'):
        outra = tmp_path / f'{marca[:3]}_proj'
        outra.mkdir()
        (outra / marca).mkdir() if marca == 'logs' else (outra / marca).write_text('{}')
        assert gp.Projeto(tmp_path, marca[:3]).internos == outra


def test_pasta_vazia_ou_com_dados_internos_e_formato_novo(tmp_path):
    (tmp_path / 'a_proj').mkdir()
    assert gp.Projeto(tmp_path, 'a').internos.name == 'dados_internos'
    (tmp_path / 'b_proj' / 'dados_internos').mkdir(parents=True)
    (tmp_path / 'b_proj' / 'b_resultado_final.csv').write_text('x')
    assert gp.Projeto(tmp_path, 'b').internos.name == 'dados_internos'


def test_resultado_e_o_mais_recente_entre_csv_e_xlsx(tmp_path):
    projeto = _projeto(tmp_path)
    assert projeto.resultado is None
    projeto.final.write_text('a\n1\n', encoding='utf-8')
    projeto.final_xlsx.write_bytes(b'x')
    _datar(projeto.final, '2026-10-20_100000')
    _datar(projeto.final_xlsx, '2026-10-21_100000')
    assert projeto.resultado == projeto.final_xlsx
