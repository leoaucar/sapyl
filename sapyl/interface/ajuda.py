"""Texto da opção "Ajuda" do menu principal."""

from sapyl import pasta as trabalho

TEXTO = """\
Ajuda do SAPyL

O que cada opção faz
  Novo projeto           busca as palavras-chave nas casas escolhidas, raspa cada
                         matéria encontrada e monta a planilha final
  Retomar um projeto     continua um projeto de onde parou e tenta de novo o que
                         falhou (nada é feito duas vezes)
  Atualizar um projeto   raspa de novo as matérias de um resultado final (todas ou
                         só as marcadas na coluna Relevante)
  Autoria e tramitação   acrescenta os autores e a última tramitação a um resultado
                         (de um projeto ou de qualquer planilha com a coluna Link Materia)
  Pasta de trabalho      mostra, abre ou troca a pasta onde ficam os seus arquivos

Pasta de trabalho
  {pasta}

Palavras-chave
  Em "Novo projeto", digite as palavras no programa ou use a planilha
  {palavras}
  (coluna Palavras, uma busca por linha):
    plano diretor                   a expressão exata
    orçamento, emenda impositiva    os dois termos juntos na mesma matéria

Resultados
  Cada projeto fica na pasta <nome>_proj/, dentro da pasta de trabalho. Abra
  <nome>_resultado_final.xlsx (uma linha por matéria); o .csv ao lado tem o
  mesmo conteúdo. Os arquivos do programa e os logs ficam em dados_internos/.

Interromper e retomar
  Ctrl+C para tudo em poucos segundos. Para continuar, rode o sapyl de novo e
  escolha "Retomar um projeto".

Atualizar o SAPyL
  Quando sai uma versão nova, o programa avisa embaixo da pasta de trabalho
  (no máximo uma consulta por dia ao PyPI). Para atualizar, saia do programa e
  rode no terminal:
    uv tool upgrade sapyl
  Quem instalou pelo código: veja "Atualizar o SAPyL" no README. Para não
  receber o aviso, escolha "Desligar o aviso de versão nova" logo abaixo desta
  ajuda (nos menus com as setas) ou defina a variável SAPYL_SEM_AVISO=1.

Mais informações
  README:  https://github.com/leoaucar/sapyl#readme
  Página:  https://leoaucar.github.io/sapyl/
"""


def texto(pasta: trabalho.PastaDeTrabalho) -> str:
    """A ajuda, com os caminhos desta pasta de trabalho."""
    return TEXTO.format(pasta=pasta.descricao(), palavras=pasta.palavras_xlsx)
