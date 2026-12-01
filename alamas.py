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
        
class Token:
    def __init__(self, tipo, valor=None):
        self.tipo = tipo
        self.valor = valor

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
                tokens.append(Token(TT_MAIS))
                self.avancar()
            elif self.caracterAtual == '-':
                tokens.append(Token(TT_MENOS))
                self.avancar()
            elif self.caracterAtual == '*':
                tokens.append(Token(TT_MUL))
                self.avancar()
            elif self.caracterAtual == '/':
                tokens.append(Token(TT_DIV))
                self.avancar()
            elif self.caracterAtual == '(':
                tokens.append(Token(TT_ABPAREN))
                self.avancar()
            elif self.caracterAtual == ')':
                tokens.append(Token(TT_FEPAREN))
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

        tokens.append(Token(TT_FDA))
        return tokens, None

    def criarNumero(self):
        num_str = ''
        contador_de_pontos = 0
        while self.caracterAtual is not None and (self.caracterAtual.isdigit() or self.caracterAtual == '.'):
            if self.caracterAtual == '.':
                if contador_de_pontos == 1:
                    pos_erro = self.pos.copia_pos()
                    return None, ErroNumeroInvalido(pos_erro, 'Número com mais de um ponto decimal', self.fn, self.texto)
                contador_de_pontos += 1
            num_str += self.caracterAtual
            self.avancar()

        if contador_de_pontos == 0:
            return Token(TT_NUMBERO, int(num_str)), None
        else:
            return Token(TT_NUMBERO, float(num_str)), None

    def criarPalavra(self):
        palavra = ''
        while self.caracterAtual is not None and (self.caracterAtual.isalpha()):
            palavra += self.caracterAtual
            self.avancar()
        return Token(TT_PALAVRA, palavra)
    
def executar(fn, texto):
    #1 parte : texto -> tokens
    lexer = Lexer(fn, texto)
    tokens, erro = lexer.gerarTokens()

    return tokens, erro

#def ErroCaracterInvalido(pos, caracter):
#    return f"Erro: Caracter inválido '{caracter}' na posição {pos}."