# Analisador Léxico Java

Um analisador léxico (lexer) completo para código Java implementado em Python. Este projeto implementa um compilador front-end que realiza a análise léxica de código Java, identificando e categorizando tokens de acordo com a especificação da linguagem.

## 📋 Funcionalidades

- ✅ Análise léxica completa de código Java
- ✅ Reconhecimento de todos os tipos de tokens Java
- ✅ Tabela de símbolos para identificadores
- ✅ Tratamento de comentários (linha e bloco)
- ✅ Suporte a literais numéricos (decimal, hexadecimal, float)
- ✅ Processamento de strings e caracteres com escape
- ✅ Estatísticas detalhadas da análise
- ✅ Exportação de tokens para arquivo

## 🚀 Como usar

### Uso básico
```python
from analisador_lexico import JavaLexer

# Criar uma instância do lexer
lexer = JavaLexer()

# Analisar um arquivo
tokens = lexer.lex_file("codigo.txt")

# Exibir resultados
lexer.print_tokens()           # Lista de tokens
lexer.symbol_table.print_table()  # Tabela de símbolos

# Obter estatísticas
stats = lexer.get_statistics()
print(stats)

# Salvar tokens em arquivo
lexer.save_tokens_to_file("output.txt")
```

### Análise de string direta
```python
code = '''
public class Hello {
    public static void main(String[] args) {
        System.out.println("Hello World!");
    }
}
'''

lexer = JavaLexer()
tokens = lexer.lex(code)
lexer.print_tokens()
```

## 🏗️ Arquitetura do Código

### Classe `SymbolTable`

Gerencia a tabela de símbolos para identificadores únicos.

```python
class SymbolTable:
    def __init__(self):
        self.table: Dict[str, int] = {}  # Mapeia identificador -> número
        self.counter = 0                 # Contador sequencial
```

**Métodos principais:**
- `add(identifier)`: Adiciona identificador e retorna seu número único
- `get(identifier)`: Retorna o número do identificador (-1 se não existe)
- `print_table()`: Exibe tabela formatada

### Classe `JavaLexer`

Núcleo do analisador léxico com todas as funcionalidades de tokenização.

#### Palavras-chave Java
```python
KEYWORDS = {
    'abstract', 'assert', 'boolean', 'break', 'byte', 'case', 'catch',
    'char', 'class', 'const', 'continue', 'default', 'do', 'double',
    # ... todas as 50 palavras-chave Java
}
```

#### Padrões de Tokens (Regex)

O lexer usa expressões regulares para identificar diferentes tipos de tokens:

1. **Comentários** (ignorados na saída):
   - `//[^\n]*` - Comentários de linha
   - `/\*[\s\S]*?\*/` - Comentários de bloco

2. **Literais String**:
   - `"([^"\\]|\\.)*"` - Strings com suporte a escape

3. **Literais Char**:
   - `'([^'\\]|\\.)'` - Caracteres com suporte a escape

4. **Números**:
   - `\b\d+\.\d+[fFdD]?\b` - Números decimais (float/double)
   - `\b0[xX][0-9a-fA-F]+[lL]?\b` - Números hexadecimais
   - `\b\d+[lL]?\b` - Números inteiros

5. **Literais Booleanos**:
   - `\b(true|false|null)\b`

6. **Operadores**:
   - Compostos: `==`, `!=`, `<=`, `>=`, `&&`, `||`, `++`, `--`, etc.
   - Simples: `+`, `-`, `*`, `/`, `=`, `<`, `>`, etc.

7. **Delimitadores**:
   - `(){}[];,.` - Parênteses, chaves, colchetes, ponto-vírgula, etc.

8. **Identificadores**:
   - `\b[a-zA-Z_$][a-zA-Z0-9_$]*\b` - Nomes de variáveis, métodos, classes

#### Algoritmo de Análise

```python
def lex(self, source: str) -> List[str]:
    # 1. Divide o código em linhas
    lines = source.split('\n')
    
    # 2. Para cada linha, processa caractere por caractere
    for line in lines:
        column = 0
        while column < len(line):
            # 3. Tenta fazer match com cada padrão regex
            for pattern, token_type in self.TOKEN_PATTERNS:
                match = regex.match(line, column)
                if match:
                    # 4. Processa o token encontrado
                    self.process_token(match.group(0), token_type)
                    column = match.end()
                    break
```

#### Processamento de Tokens

Cada tipo de token é processado de forma específica:

- **IDENTIFIER**: Verifica se é palavra-chave ou adiciona à tabela de símbolos
- **STRING**: Remove aspas e formata como `string,conteudo`
- **NUMBER**: Remove sufixos (L, f, d) e formata como `number,valor`
- **CHAR**: Remove aspas simples e formata como `char,caractere`
- **LITERAL**: Mantém como está (true, false, null)
- **DELIMITER/OPERATOR**: Mantém símbolo original

## 📊 Saída do Programa

### Lista de Tokens
```
==================================================
LISTA DE TOKENS
==================================================
public
class
id,1
{
public
static
void
id,2
(
id,3
[
]
id,4
)
{
id,3
.
id,5
.
id,6
(
string,Hello World!
)
;
}
}
==================================================
```

### Tabela de Símbolos
```
==================================================
TABELA DE SÍMBOLOS
==================================================
numero     | identificador
--------------------------------------------------
1          | Hello
2          | main
3          | String
4          | args
5          | System
6          | out
7          | println
==================================================
```

### Estatísticas
```
==================================================
ESTATÍSTICAS
==================================================
total_tokens: 25
total_identificadores: 7
keywords: 4
numeros: 0
strings: 1
operadores: 1
==================================================
```

## 📁 Estrutura do Projeto

```
python1/
├── analisador_lexico.py    # Código principal do lexer
├── codigo.txt              # Arquivo de exemplo 1
├── codigo2.txt             # Arquivo de exemplo 2
├── README.md               # Este arquivo
└── .gitignore             # Arquivos ignorados pelo Git
```

## 🔧 Requisitos

- Python 3.6+
- Módulos padrão:
  - `re` (expressões regulares)
  - `typing` (type hints)

## 🎯 Casos de Uso

- **Educacional**: Aprender sobre compiladores e análise léxica
- **Desenvolvimento**: Preprocessamento de código Java
- **Análise**: Estatísticas sobre código Java
- **Ferramentas**: Base para IDEs ou editores

## 🐛 Limitações Conhecidas

- Não processa caracteres Unicode em identificadores
- Comentários aninhados `/* /* */ */` podem causar problemas
- Strings multi-linha não são suportadas

## 🤝 Contribuindo

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo LICENSE para detalhes.