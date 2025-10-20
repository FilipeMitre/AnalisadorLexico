# Analisador Léxico Java

Um analisador léxico (lexer) para código Java implementado em Python.

## Funcionalidades

- Análise léxica de código Java
- Reconhecimento de tokens: palavras-chave, identificadores, números, strings, operadores e delimitadores
- Tabela de símbolos para identificadores
- Estatísticas de análise
- Exportação de tokens para arquivo

## Como usar

```python
from analisador_lexico import JavaLexer

lexer = JavaLexer()
tokens = lexer.lex_file("seu_codigo.txt")
lexer.print_tokens()
lexer.symbol_table.print_table()
```

## Requisitos

- Python 3.6+
- Módulo `re` (incluído no Python)
- Módulo `typing` (incluído no Python 3.5+)

## Estrutura do projeto

- `analisador_lexico.py` - Código principal do analisador léxico
- `codigo2.txt` - Arquivo de exemplo com código Java para análise