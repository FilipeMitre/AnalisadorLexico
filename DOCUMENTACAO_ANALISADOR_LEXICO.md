## Documentação detalhada — analisador_lexico.py

Este documento explica detalhadamente o comportamento do arquivo `analisador_lexico.py` presente neste repositório. Descreve cada classe, método, padrões de tokenização, formatos de saída, exemplos de uso, limitações conhecidas e sugestões de melhoria.

---

## Objetivo do código

O script implementa um analisador léxico (lexer) simples para código Java escrito em Python. Ele realiza as seguintes tarefas principais:
- Remove comentários do código-fonte Java.
- Quebra o código em tokens (identificadores, palavras-chave, literais, operadores, delimitadores etc.).
- Mantém uma tabela de símbolos para identificadores (atribui números únicos a cada identificador encontrado).
- Fornece utilitários para imprimir tokens, salvar em arquivo e coletar estatísticas.

O output principal é uma lista de tokens no formato especificado pelo analisador (ex.: `id,1`, `number,42`, `string,hello`).

## Contrato (Inputs / Outputs / Erros)

- Input: string contendo código-fonte Java (ou um caminho para um arquivo `.txt` com código Java via `lex_file`).
- Output: lista de tokens (lista de strings). Além disso, métodos auxiliares imprimem a lista de tokens e a tabela de símbolos ou salvam em arquivo.
- Erros: `lex_file` captura `FileNotFoundError` e outros erros de leitura, imprimindo mensagens e retornando lista vazia em caso de falha.

Edge cases previstos explicitamente:
- Arquivo não encontrado: tratado e mensagem impressa.
- Comentários multilinha e de linha única são removidos antes da tokenização.

---

## Visão geral das entidades

O arquivo define duas classes principais:

1. `SymbolTable` — gerencia a tabela de símbolos (identificadores e números associados).
2. `JavaLexer` — contém a lógica do analisador léxico (padrões, remoção de comentários, tokenização, saída).

### 1) Classe SymbolTable

Propósito: manter um mapeamento entre identificadores encontrados no código e um número sequencial (1, 2, 3...).

API pública:

- `__init__(self)`
  - Inicializa `self.table` (dicionário identificador -> número) e `self.counter` (contador incremental).

- `add(self, identifier: str) -> int`
  - Se o identificador ainda não existe na tabela, incrementa o contador e insere o par (identifier -> novo número).
  - Retorna o número associado ao identificador.
  - Comportamento: idempotente — chamar `add` novamente para o mesmo identificador retorna sempre o mesmo número.

- `get(self, identifier: str) -> int`
  - Retorna o número associado ou `-1` se não existir.

- `print_table(self)`
  - Imprime a tabela de símbolos em formato amigável.
  - Ordena por número (ordem de inserção) e apresenta colunas `numero | identificador`.

Observações / limitações:
- Não há remoção de símbolos; tabela cresce conforme identificadores aparecem.
- A chave usada é a string do identificador sem normalização (case-sensitive, como em Java).

### 2) Classe JavaLexer

Propósito: executar a tokenização do código Java.

Componentes principais:

- `KEYWORDS` (conjunto): um set de todas as palavras-chave do Java usadas para distinguir identificadores de palavras-chave.

- `self.symbol_table` (instância de `SymbolTable`) e `self.output_tokens` (lista de strings) para armazenar os tokens resultantes.

Métodos públicos e comportamento detalhado:

- `remove_comments(self, source: str) -> str`
  - Recebe o texto-fonte inteiro como string.
  - Remove comentários de bloco (`/* ... */`) usando regex com flag DOTALL para permitir que `.` case quebras de linha.
  - Remove comentários de linha (`// ...`) usando regex com flag MULTILINE.
  - Retorna o texto sem comentários.

  Notas de implementação:
  - A expressão regular para comentários em bloco é `r'/\*.*?\*/'` com `re.DOTALL` e usa correspondência não gulosa (.*?) para parar no primeiro `*/`.
  - Comentários dentro de literais (strings/char) também serão removidos se estiverem no mesmo padrão — isto pode ser indesejável (veja limitações).

- `lex_file(self, filename: str) -> List[str]`
  - Abre o arquivo em UTF-8, lê todo o conteúdo e chama `self.lex(source)`.
  - Trata `FileNotFoundError` e exceções gerais, imprimindo mensagens de erro e retornando lista vazia.

- `lex(self, source: str) -> List[str]`
  - Ponto central do lexer.
  - Recria `self.output_tokens` e `self.symbol_table` para começar limpo.
  - Remove comentários chamando `remove_comments`.
  - Define `TOKEN_PATTERNS`: uma lista ordenada de pares (regex, tipo). A ordem é importante — padrões mais específicos vêm antes dos mais gerais.

  Padrões usados (resumido e por prioridade):
  1. Strings: `"([^"\\]|\\.)*"` — pega strings em aspas duplas, permitindo seq. de escape.
  2. Chars: `'([^'\\]|\\.)'` — caractere entre aspas simples, incluindo escapes.
  3. Números ponto-flutuante: `\b\d+\.\d+[fFdD]?\b`.
  4. Hexadecimais: `\b0[xX][0-9a-fA-F]+[lL]?\b`.
  5. Inteiros: `\b\d+[lL]?\b`.
  6. Literais booleanos/null: `\b(true|false|null)\b`.
  7. Identificadores: `\b[a-zA-Z_$][a-zA-Z0-9_$]*\b`.
  8. Operadores compostos: `(==|!=|<=|>=|&&|\|\||<<|>>|>>>|\+\+|--|->|\+=|-=|\*=|/=|%=|&=|\|=|\^=|<<=|>>=|>>>=)`.
  9. Operadores simples: `[+\-*/%=<>!&|^~?:]`.
 10. Delimitadores: `[(){}\[\];,.]`.
 11. Whitespace: `\s+` (ignorado).

  Tokenização por linha:
  - O código é dividido em linhas (`lines = source.split('\n')`) e cada linha é processada com um ponteiro `column` que avança conforme os matches.
  - Para cada posição de `column`, tenta-se casar cada padrão na ordem; ao encontrar um `match`, processa o token conforme o tipo.

  Como os tokens são processados:
  - IDENTIFIER
    - Se o valor está em `KEYWORDS`, o próprio valor (palavra-chave) é adicionado a `output_tokens` (por ex. `if`, `for`).
    - Senão, chama `self.symbol_table.add(value)` e acrescenta `id,<numero>` a `output_tokens`.

  - STRING: remove as aspas (slice `value[1:-1]`) e adiciona `string,<conteudo>`.
  - CHAR: remove aspas simples e adiciona `char,<conteudo>`.
  - NUMBER: remove sufixos de tipo (`lLfFdD`) com `rstrip` e adiciona `number,<valor_limpo>`.
  - LITERAL: adiciona `true`, `false` ou `null` diretamente.
  - DELIMITER e OPERATOR: adiciona o símbolo literal (`;`, `{`, `+`, `==`, etc.).
  - WHITESPACE: ignorado.

  Observações importantes sobre a implementação:
  - A tokenização é feita por linha. Tokens que atravessam linhas (ex.: strings multilinha com concatenação implícita) não são tratados como especiais além do padrão de string (o padrão de string usa `.` sem DOTALL, então não casa com quebras de linha). Portanto, strings multilinha não são suportadas.
  - Comentários são removidos antes da tokenização; se houver `//` ou `/* ... */` dentro de uma string, a remoção pode erroneamente excluir conteúdo válido (limitação).
  - A implementação usa `re.compile(pattern)` dentro do loop para cada tentativa de match. Isso recompila o regex repetidamente — uma pequena otimização seria compilar todos os padrões uma vez e reutilizá-los.

- `print_tokens(self)`
  - Imprime a lista `self.output_tokens` em formato legível com cabeçalho e rodapé.

- `save_tokens_to_file(self, filename: str)`
  - Salva cada token em nova linha no arquivo informado (UTF-8).

- `get_statistics(self)`
  - Retorna um dicionário com estatísticas simples:
    - `total_tokens`: tamanho de `self.output_tokens`.
    - `total_identificadores`: número de entradas na tabela de símbolos.
    - `keywords`: contagem de tokens que são palavras-chave (compara token exato com `KEYWORDS`).
    - `numeros`: tokens que começam com `number,`.
    - `strings`: tokens que começam com `string,`.

---

## Formato de saída (tokens)

Os tokens são strings com os seguintes formatos principais:

- Palavras-chave Java: o próprio texto, por ex. `if`, `for`, `class`.
- Identificadores: `id,<numero>` onde `<numero>` é um inteiro gerado pela `SymbolTable` começando em 1.
- Números: `number,<valor_limpo>` (sufixos `lLfFdD` removidos).
- Strings: `string,<conteudo_sem_aspas>`.
- Chars: `char,<conteudo_sem_aspas>`.
- Literais true/false/null: `true`, `false`, `null` (sem prefixo).
- Operadores e delimitadores: o próprio símbolo, ex.: `+`, `==`, `;`, `{`.

Exemplo simples de tokens para `int a = 5;`:

- `int` (palavra-chave)
- `id,1` (identificador `a` adicionado à tabela como número 1)
- `=` (operador)
- `number,5` (literal numérico)
- `;` (delimitador)

---

## Exemplos de uso

Executando o arquivo diretamente (bloco `if __name__ == "__main__"` presente):

- O script cria uma instância `JavaLexer()` e chama `lex_file("exemplo_completo.txt")`.
- Em seguida, imprime tokens, imprime tabela de símbolos e mostra estatísticas.

Para usar em código Python:

```python
from analisador_lexico import JavaLexer

lexer = JavaLexer()
tokens = lexer.lex("int x = 10; // exemplo")
print(tokens)
lexer.symbol_table.print_table()
```

---

## Limitações e casos que exigem atenção

1. Comentários dentro de literais: a remoção de comentários é feita antes da tokenização com regex simples, e pode apagar conteúdo que está dentro de strings/char se o regex casar nesse contexto. Isso pode causar perda de dados.
2. Strings multilinha: o padrão atual para strings não aceita quebras de linha; strings que se estendem por múltiplas linhas não serão reconhecidas corretamente.
3. Performance: os regex são compilados a cada iteração (dentro do loop `for pattern, token_type in TOKEN_PATTERNS`), o que é menos eficiente. Recomenda-se compilar todos os padrões uma vez antes do loop.
4. Números complexos: formatos numéricos mais avançados (por ex. números com expoente, floats sem parte inteira `.5`, etc.) podem não ser totalmente contemplados.
5. Lógica por linha: alguns tokens ou construções que dependem de contexto entre linhas (ex.: concatenação de strings por `+`, anotações que dependem de múltiplas linhas) não são analisados de forma contextual.

---

## Sugestões de melhorias (próximos passos)

1. Proteger a remoção de comentários para não remover conteúdo dentro de strings — usar um analisador baseado em estados ou um regex mais robusto que respeite literais.
2. Compilar os padrões de token uma vez (ex.: lista de tuplas (compiled_regex, token_type)).
3. Suportar strings multilinha (ou emitir erro/aviso quando encontrar uma string não terminada).
4. Adicionar testes automatizados (pytest) cobrindo casos: literais com escapes, comentários dentro de strings, números com expoente, operadores compostos, unicode em identificadores, etc.
5. Normalizar saída para formatos mais estruturados (ex.: JSON com campos {type, value, line, column}) para facilitar análises posteriores.

---

## Casos de teste sugeridos (mínimos)

1. Arquivo com comentários de bloco e de linha e literais contendo `//` ou `/* ... */`.
2. Strings com escapes (ex.: `"hello \"world\""`).
3. Char com escape (`'\n'`).
4. Vários operadores compostos encadeados (`a <<= 1; b = c >>> 2;`).
5. Identificadores repetidos para validar números da tabela de símbolos.

---

## Mapeamento rápido linha -> responsabilidade (orientativo)

- `SymbolTable` — gerencia tabela de símbolos (início do arquivo até aproximadamente a definição da classe `JavaLexer`).
- `JavaLexer.remove_comments` — regex para remover comentários multilinha e de linha única.
- `JavaLexer.lex_file` — leitura de arquivo e delegação a `lex`.
- `JavaLexer.lex` — definição de padrões `TOKEN_PATTERNS`, iteração por linhas e lógica de correspondência dos tokens.
- Métodos auxiliares: `print_tokens`, `save_tokens_to_file`, `get_statistics`.

---

## Como executar (Windows / PowerShell)

1. Abra PowerShell na pasta `c:\Filipe\python1`.
2. Execute o script principal:

```powershell
python .\analisador_lexico.py
```

Isto tentará ler `exemplo_completo.txt` (o arquivo de exemplo incluído no repositório), imprimirá tokens, a tabela de símbolos e estatísticas.

---

## Sumário final

O `analisador_lexico.py` é um lexer pedagógico bem organizado e legível que cobre tokens básicos de Java, mantém uma tabela de símbolos e fornece saídas úteis. Há limitações naturais do uso de regex simples para remoção de comentários e tokenização sem estados, mas o código é uma boa base para evoluções (compilar regexs, parser por estados, JSON output, testes automatizados).

Se desejar, posso:

- Gerar uma suíte de testes `pytest` cobrindo os casos sugeridos.
- Implementar as otimizações (compilar regexs, proteger remoção de comentários em literais).
- Converter a saída para JSON com posição (linha/coluna) dos tokens.

Informe qual desses próximos passos prefere e eu implemento.
