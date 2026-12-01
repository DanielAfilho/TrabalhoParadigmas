import alamas

nome_arquivo = 'programa.txt'

with open(nome_arquivo, 'r', encoding='utf-8') as arquivo:
    texto = arquivo.read()

if texto.strip() != '':
    arvore, erro = alamas.executar(nome_arquivo, texto)

    if erro is not None:
        print(erro.as_string())
    else:
        print(arvore)
