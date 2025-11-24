import re
from typing import List, Dict

class SymbolTable:
    def __init__(self):
        self.table: Dict[str, int] = {}
        self.counter = 0
    
    def add(self, identifier: str) -> int:
        """Adiciona um identificador à tabela e retorna seu número."""
        if identifier not in self.table:
            self.counter += 1
            self.table[identifier] = self.counter
        return self.table[identifier]
    
    def get(self, identifier: str) -> int:
        """Retorna o número do identificador."""
        return self.table.get(identifier, -1)
    
    def print_table(self):
        """Imprime a tabela de símbolos no formato solicitado."""
        print("\n" + "="*50)
        print("TABELA DE SÍMBOLOS")
        print("="*50)
        print(f"{'numero':<10} | {'identificador'}")
        print("-"*50)
        
        # Ordena pela ordem de inserção (pelo número)
        sorted_items = sorted(self.table.items(), key=lambda x: x[1])
        for identifier, number in sorted_items:
            print(f"{number:<10} | {identifier}")
        print("="*50 + "\n")

class JavaLexer:
    KEYWORDS = {
        'abstract', 'assert', 'boolean', 'break', 'byte', 'case', 'catch',
        'char', 'class', 'const', 'continue', 'default', 'do', 'double',
        'else', 'enum', 'extends', 'final', 'finally', 'float', 'for',
        'goto', 'if', 'implements', 'import', 'instanceof', 'int',
        'interface', 'long', 'native', 'new', 'package', 'private',
        'protected', 'public', 'return', 'short', 'static', 'strictfp',
        'super', 'switch', 'synchronized', 'this', 'throw', 'throws',
        'transient', 'try', 'void', 'volatile', 'while'
    }
    
    def __init__(self):
        self.symbol_table = SymbolTable()
        self.output_tokens: List[str] = []
    
    def remove_comments(self, source: str) -> str:
        """Remove todos os comentários do código fonte."""
        # Remove comentários de múltiplas linhas /* ... */
        source = re.sub(r'/\*.*?\*/', '', source, flags=re.DOTALL)
        
        # Remove comentários de linha única // ...
        source = re.sub(r'//.*?$', '', source, flags=re.MULTILINE)
        
        return source
    
    def lex_file(self, filename: str) -> List[str]:
        """Lê um arquivo .txt com código Java e retorna lista de tokens."""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                source = f.read()
            return self.lex(source)
        except FileNotFoundError:
            print(f"Erro: Arquivo '{filename}' não encontrado.")
            return []
        except Exception as e:
            print(f"Erro ao ler arquivo: {e}")
            return []
    
    def lex(self, source: str) -> List[str]:
        """Analisa o código fonte e retorna lista de tokens formatados."""
        self.output_tokens = []
        self.symbol_table = SymbolTable()
        
        # Remove comentários antes de processar
        source = self.remove_comments(source)
        
        # Padrões de tokens (ordem importa!)
        TOKEN_PATTERNS = [
            # Literais String
            (r'"([^"\\]|\\.)*"', 'STRING'),
            
            # Literais Char
            (r"'([^'\\]|\\.)'", 'CHAR'),
            
            # Literais numéricos (mais específicos primeiro)
            (r'\b\d+\.\d+[fFdD]?\b', 'NUMBER'),
            (r'\b0[xX][0-9a-fA-F]+[lL]?\b', 'NUMBER'),
            (r'\b\d+[lL]?\b', 'NUMBER'),
            
            # Literais booleanos e null
            (r'\b(true|false|null)\b', 'LITERAL'),
            
            # Identificadores (DEVE vir ANTES dos operadores)
            (r'\b[a-zA-Z_$][a-zA-Z0-9_$]*\b', 'IDENTIFIER'),
            
            # Operadores compostos (devem vir antes dos simples)
            (r'(==|!=|<=|>=|&&|\|\||<<|>>|>>>|\+\+|--|->|\+=|-=|\*=|/=|%=|&=|\|=|\^=|<<=|>>=|>>>=)', 'OPERATOR'),
            
            # Operadores simples
            (r'[+\-*/%=<>!&|^~?:]', 'OPERATOR'),
            
            # Delimitadores
            (r'[(){}\[\];,.]', 'DELIMITER'),
            
            # Whitespace
            (r'\s+', 'WHITESPACE'),
        ]
        
        lines = source.split('\n')
        
        for line in lines:
            column = 0
            
            while column < len(line):
                matched = False
                
                for pattern, token_type in TOKEN_PATTERNS:
                    regex = re.compile(pattern)
                    match = regex.match(line, column)
                    
                    if match:
                        value = match.group(0)
                        
                        # Processar tokens relevantes
                        if token_type == 'IDENTIFIER':
                            # Verificar se é keyword
                            if value in self.KEYWORDS:
                                self.output_tokens.append(value)
                            else:
                                # É um identificador - adiciona à tabela de símbolos
                                symbol_num = self.symbol_table.add(value)
                                self.output_tokens.append(f"id,{symbol_num}")
                        
                        elif token_type == 'STRING':
                            # Remove as aspas da string
                            string_content = value[1:-1]
                            self.output_tokens.append(f"string,{string_content}")
                        
                        elif token_type == 'NUMBER':
                            # Remove sufixos como L, f, d
                            clean_number = value.rstrip('lLfFdD')
                            self.output_tokens.append(f"number,{clean_number}")
                        
                        elif token_type == 'CHAR':
                            # Remove as aspas simples
                            char_content = value[1:-1]
                            self.output_tokens.append(f"char,{char_content}")
                        
                        elif token_type == 'LITERAL':
                            # true, false, null
                            self.output_tokens.append(value)
                        
                        elif token_type == 'DELIMITER':
                            # Delimitadores: ( ) { } [ ] ; , .
                            self.output_tokens.append(value)
                        
                        elif token_type == 'OPERATOR':
                            # Operadores: = + - * / == != etc.
                            self.output_tokens.append(value)
                        
                        # WHITESPACE é ignorado
                        
                        column = match.end()
                        matched = True
                        break
                
                if not matched:
                    column += 1
        
        return self.output_tokens
    
    def print_tokens(self):
        """Imprime os tokens no formato solicitado."""
        print("\n" + "="*50)
        print("LISTA DE TOKENS")
        print("="*50)
        for token in self.output_tokens:
            print(token)
        print("="*50)
    
    def save_tokens_to_file(self, filename: str):
        """Salva os tokens em um arquivo."""
        with open(filename, 'w', encoding='utf-8') as f:
            for token in self.output_tokens:
                f.write(token + '\n')
        print(f"\nTokens salvos em '{filename}'")
    
    def get_statistics(self):
        """Retorna estatísticas sobre os tokens."""
        stats = {
            'total_tokens': len(self.output_tokens),
            'total_identificadores': len(self.symbol_table.table),
            'keywords': sum(1 for t in self.output_tokens if t in self.KEYWORDS),
            'numeros': sum(1 for t in self.output_tokens if t.startswith('number,')),
            'strings': sum(1 for t in self.output_tokens if t.startswith('string,')),
        }
        return stats

# Exemplo de uso
if __name__ == "__main__":
    lexer = JavaLexer()
    
    # Lê o arquivo .txt com código Java
    tokens = lexer.lex_file("exemplo_completo.txt")
    
    # Imprime a lista de tokens
    lexer.print_tokens()
    
    # Imprime a tabela de símbolos
    lexer.symbol_table.print_table()
    
    # Estatísticas
    print("\n" + "="*50)
    print("ESTATÍSTICAS")
    print("="*50)
    stats = lexer.get_statistics()
    for key, value in stats.items():
        print(f"{key}: {value}")
    print("="*50)
