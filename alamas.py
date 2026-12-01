TT_NUMBERO = 'NUMBERO'
TT_MAIS = 'MAIS'
TT_MENOS = 'MENOS'
TT_MUL = 'MUL'
TT_DIV = 'DIV'
TT_ABPAREN = 'ABPAREN'
TT_FEPAREN = 'FEPAREN'
TT_FDA = 'FDA'
TT_PALAVRA = 'PALAVRA'

#TOKEN
class Erro:
    def __init__(self, pos, nome_erro, detalhes, nome_arquivo, texto):
        self.pos = pos
        self.nome_erro = nome_erro
        self.detalhes = detalhes
        self.nome_arquivo = nome_arquivo
        self.texto = texto

    def as_string(self):
        resultado = f'{self.detalhes} ({self.nome_erro}) \n'
        resultado += f'Posição do Erro: Coluna {self.pos.coluna}, Linha {self.pos.linha} \n'
        resultado += f'Nome do arquivo: {self.nome_arquivo}'
        resultado += f' \n'
        resultado += self.texto + '\n'
        resultado += self.pos.coluna * ' ' + '^'

        return resultado

class ErroCaracterIlegal(Erro):
    def __init__(self, pos, caracterErro, detalhes, nome_arquivo, texto):

        super().__init__(pos, caracterErro, detalhes, nome_arquivo, texto)


class ErroNumeroInvalido(Erro):
    def __init__(self, pos, detalhes, nome_arquivo, texto):
        super().__init__(pos, 'NÚMERO INVÁLIDO', detalhes, nome_arquivo, texto)

class ErroSintaxeInvalida(Erro):
    def __init__(self, pos, detalhes, nome_arquivo, texto):
        super().__init__(pos, 'SINTAXE INVÁLIDA', detalhes, nome_arquivo, texto)

class Token:
    def __init__(self, tipo, valor=None, pos_inicio=None, pos_fim=None):
        self.tipo = tipo
        self.valor = valor

        # Um token de um caractere termina logo depois de começar
        if pos_inicio is not None:
            self.pos_inicio = pos_inicio.copia_pos()
            self.pos_fim = pos_inicio.copia_pos()
            self.pos_fim.vorankommen()
        # Tokens mais longos (números, palavras) informam onde terminam
        if pos_fim is not None:
            self.pos_fim = pos_fim.copia_pos()

    def __repr__(self):
        if self.valor is not None:
            return f'{self.tipo}:{self.valor}'
        return f'{self.tipo}'
class Posicao:
    def __init__(self, indiceGeral, linha, coluna, fn, texto):
        self.indiceGeral = indiceGeral
        self.linha = linha
        self.coluna = coluna
        self.fn = fn
        self.texto = texto

    def vorankommen(self, caracterAtual=None):

        self.indiceGeral += 1
        self.coluna += 1

        if caracterAtual == '\n':
            self.linha += 1
            self.coluna = 0

        return self
    def copia_pos(self):
        return Posicao(self.indiceGeral, self.linha, self.coluna, self.fn, self.texto)

class Lexer:
    def __init__(self, fn, texto):
        self.fn = fn
        self.texto = texto
        self.pos = Posicao(-1, 0, -1, fn, texto)
        self.caracterAtual = None
        self.avancar()

    def avancar(self):
        self.pos = self.pos.vorankommen(self.caracterAtual)
        if self.pos.indiceGeral < len(self.texto):
            self.caracterAtual = self.texto[self.pos.indiceGeral]
        else:
            self.caracterAtual = None

    def gerarTokens(self):
        tokens = []

        while self.caracterAtual is not None:
            if self.caracterAtual.isspace():
                self.avancar()
            elif self.caracterAtual == '+':
                tokens.append(Token(TT_MAIS, pos_inicio=self.pos))
                self.avancar()
            elif self.caracterAtual == '-':
                tokens.append(Token(TT_MENOS, pos_inicio=self.pos))
                self.avancar()
            elif self.caracterAtual == '*':
                tokens.append(Token(TT_MUL, pos_inicio=self.pos))
                self.avancar()
            elif self.caracterAtual == '/':
                tokens.append(Token(TT_DIV, pos_inicio=self.pos))
                self.avancar()
            elif self.caracterAtual == '(':
                tokens.append(Token(TT_ABPAREN, pos_inicio=self.pos))
                self.avancar()
            elif self.caracterAtual == ')':
                tokens.append(Token(TT_FEPAREN, pos_inicio=self.pos))
                self.avancar()
            elif self.caracterAtual.isdigit():
                token, erro = self.criarNumero()
                if erro is not None:
                    return [], erro
                tokens.append(token)
            elif self.caracterAtual.isalpha():
                tokens.append(self.criarPalavra())
            else:
                pos_erro = self.pos.copia_pos()
                caracter_erro = self.caracterAtual
                self.avancar()
                nome_arquivo = self.fn
                texto = self.texto
                return [], ErroCaracterIlegal(pos_erro, caracter_erro, 'CARACTERE INVÁLIDO', nome_arquivo, texto)

        tokens.append(Token(TT_FDA, pos_inicio=self.pos))
        return tokens, None

    def criarNumero(self):
        num_str = ''
        contador_de_pontos = 0
        pos_inicio = self.pos.copia_pos()
        while self.caracterAtual is not None and (self.caracterAtual.isdigit() or self.caracterAtual == '.'):
            if self.caracterAtual == '.':
                if contador_de_pontos == 1:
                    pos_erro = self.pos.copia_pos()
                    return None, ErroNumeroInvalido(pos_erro, 'Número com mais de um ponto decimal', self.fn, self.texto)
                contador_de_pontos += 1
            num_str += self.caracterAtual
            self.avancar()

        if contador_de_pontos == 0:
            return Token(TT_NUMBERO, int(num_str), pos_inicio, self.pos), None
        else:
            return Token(TT_NUMBERO, float(num_str), pos_inicio, self.pos), None

    def criarPalavra(self):
        palavra = ''
        pos_inicio = self.pos.copia_pos()
        while self.caracterAtual is not None and (self.caracterAtual.isalpha()):
            palavra += self.caracterAtual
            self.avancar()
        return Token(TT_PALAVRA, palavra, pos_inicio, self.pos)

#######################################
# NÓS DA ÁRVORE SINTÁTICA ABSTRATA (AST)
#######################################

class NoNumero:
    def __init__(self, tok):
        self.tok = tok
        self.pos_inicio = tok.pos_inicio
        self.pos_fim = tok.pos_fim

    def __repr__(self):
        return f'{self.tok}'


class NoOpBinaria:
    def __init__(self, no_esquerdo, tok_op, no_direito):
        self.no_esquerdo = no_esquerdo
        self.tok_op = tok_op
        self.no_direito = no_direito
        self.pos_inicio = no_esquerdo.pos_inicio
        self.pos_fim = no_direito.pos_fim

    def __repr__(self):
        return f'({self.no_esquerdo}, {self.tok_op}, {self.no_direito})'


class NoOpUnaria:
    def __init__(self, tok_op, no):
        self.tok_op = tok_op
        self.no = no
        self.pos_inicio = tok_op.pos_inicio
        self.pos_fim = no.pos_fim

    def __repr__(self):
        return f'({self.tok_op}, {self.no})'

#######################################
# RESULTADO DA ANÁLISE SINTÁTICA
#######################################

class ResultadoParser:
    def __init__(self):
        self.erro = None
        self.no = None

    def registrar(self, res):
        # Recebe o resultado de uma regra chamada e repassa o seu erro
        if res.erro is not None:
            self.erro = res.erro
        return res.no

    def sucesso(self, no):
        self.no = no
        return self

    def falha(self, erro):
        self.erro = erro
        return self

#######################################
# PARSER
#######################################

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.indice_tok = -1
        self.tokAtual = None
        self.avancar()

    def avancar(self):
        self.indice_tok += 1
        if self.indice_tok < len(self.tokens):
            self.tokAtual = self.tokens[self.indice_tok]
        return self.tokAtual

    def parse(self):
        res = self.expr()
        if res.erro is None and self.tokAtual.tipo != TT_FDA:
            return res.falha(self.erro_sintaxe(self.tokAtual, 'Esperado um operador'))
        return res

    def erro_sintaxe(self, tok, detalhes):
        pos = tok.pos_inicio
        return ErroSintaxeInvalida(pos, detalhes, pos.fn, pos.texto)

    # expr   : termo ((MAIS | MENOS) termo)*
    # termo  : fator ((MUL | DIV) fator)*
    # fator  : (MAIS | MENOS) fator
    #        | NUMBERO
    #        | ABPAREN expr FEPAREN

    def expr(self):
        return self.op_binaria(self.termo, (TT_MAIS, TT_MENOS))

    def termo(self):
        return self.op_binaria(self.fator, (TT_MUL, TT_DIV))

    def fator(self):
        res = ResultadoParser()
        tok = self.tokAtual

        if tok.tipo in (TT_MAIS, TT_MENOS):  # Sinal: -5, +(2*3)
            self.avancar()
            fator = res.registrar(self.fator())
            if res.erro is not None:
                return res
            return res.sucesso(NoOpUnaria(tok, fator))

        elif tok.tipo == TT_NUMBERO:
            self.avancar()
            return res.sucesso(NoNumero(tok))

        elif tok.tipo == TT_ABPAREN:
            self.avancar()
            expr = res.registrar(self.expr())
            if res.erro is not None:
                return res
            if self.tokAtual.tipo == TT_FEPAREN:
                self.avancar()
                return res.sucesso(expr)
            return res.falha(self.erro_sintaxe(self.tokAtual, "Esperado ')'"))

        return res.falha(self.erro_sintaxe(tok, "Esperado número, '+', '-' ou '('"))

    def op_binaria(self, func, ops):
        # Regra genérica: func ((op1 | op2 | ...) func)*
        res = ResultadoParser()
        esquerda = res.registrar(func())
        if res.erro is not None:
            return res

        while self.tokAtual.tipo in ops:
            tok_op = self.tokAtual
            self.avancar()
            direita = res.registrar(func())
            if res.erro is not None:
                return res
            esquerda = NoOpBinaria(esquerda, tok_op, direita)  # Agrupa à esquerda

        return res.sucesso(esquerda)

#######################################
# EXECUÇÃO
#######################################

def executar(fn, texto):
    #1 parte : texto -> tokens
    lexer = Lexer(fn, texto)
    tokens, erro = lexer.gerarTokens()
    if erro is not None:
        return None, erro

    #2 parte : tokens -> árvore sintática
    parser = Parser(tokens)
    ast = parser.parse()

    return ast.no, ast.erro

#def ErroCaracterInvalido(pos, caracter):
#    return f"Erro: Caracter inválido '{caracter}' na posição {pos}."
