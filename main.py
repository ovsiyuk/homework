
import argparse
import json
import re
import sys

class ParseError(Exception):
    pass

class ConfigParser:
    def __init__(self, text):
        # Убираем комментарии
        self.text = re.sub(r'\*>.*', '', text)
        self.pos = 0
        self.constants = {}

    def parse(self):
        results = []
        while self.pos < len(self.text):
            self.skip_whitespace()
            if self.pos >= len(self.text):
                break
            results.append(self.parse_expr())
        return results

    def skip_whitespace(self):
        while self.pos < len(self.text) and self.text[self.pos].isspace():
            self.pos += 1

    def parse_expr(self):
        self.skip_whitespace()
        if self.pos >= len(self.text):
            raise ParseError("Неожиданный конец ввода")
        char = self.text[self.pos]

        if self.text.startswith("(define", self.pos):
            return self.parse_define()
        elif char == '(':
            return self.parse_array()
        elif char == '?':
            return self.parse_eval()
        else:
            return self.parse_value()

    def parse_define(self):
        match = re.match(r'\(define\s+([a-zA-Z][_a-zA-Z0-9]*)\s+', self.text[self.pos:])
        if not match:
            raise ParseError(f"Ошибка синтаксиса define в позиции {self.pos}")
        name = match.group(1)
        self.pos += match.end()
        value = self.parse_expr()
        self.skip_whitespace()
        if self.pos >= len(self.text) or self.text[self.pos] != ')':
            raise ParseError(f"Ожидался ')' после define {name}")
        self.pos += 1
        self.constants[name] = value
        return {"define": {name: value}}

    def parse_array(self):
        if self.text[self.pos] != '(':
            raise ParseError(f"Ожидался '(' в позиции {self.pos}")
        self.pos += 1
        arr = []
        while True:
            self.skip_whitespace()
            if self.pos >= len(self.text):
                raise ParseError("Неожиданный конец массива")
            if self.text[self.pos] == ')':
                self.pos += 1
                break
            arr.append(self.parse_expr())
            self.skip_whitespace()
            if self.pos < len(self.text) and self.text[self.pos] == ',':
                self.pos += 1
        return arr

    def parse_eval(self):
        if self.text[self.pos] != '?':
            raise ParseError(f"Ожидался '?' в позиции {self.pos}")
        self.pos += 1
        self.skip_whitespace()
        if self.pos >= len(self.text) or self.text[self.pos] != '(':
            raise ParseError(f"Ожидался '(' после '?' в позиции {self.pos}")
        self.pos += 1
        name_match = re.match(r'\s*([a-zA-Z][_a-zA-Z0-9]*)\s*\)', self.text[self.pos:])
        if not name_match:
            raise ParseError(f"Неверный синтаксис ?() в позиции {self.pos}")
        name = name_match.group(1)
        self.pos += name_match.end()
        if name not in self.constants:
            raise ParseError(f"Константа '{name}' не определена")
        return self.constants[name]

    def parse_value(self):
        # Попытка распознать число
        number_match = re.match(r'-?(\d+(\.\d*)?|\.\d+)([eE][-+]?\d+)?', self.text[self.pos:])
        if number_match:
            value = float(number_match.group(0))
            self.pos += number_match.end()
            return value
        # Попытка распознать имя
        name_match = re.match(r'[a-zA-Z][_a-zA-Z0-9]*', self.text[self.pos:])
        if name_match:
            name = name_match.group(0)
            self.pos += name_match.end()
            return name
        raise ParseError(f"Неизвестное значение в позиции {self.pos}")

def main():
    parser = argparse.ArgumentParser(description="Парсер учебного конфигурационного языка")
    parser.add_argument('--input', required=True, help='Путь к файлу конфигурации')
    args = parser.parse_args()

    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            text = f.read()
    except FileNotFoundError:
        print(f"Файл {args.input} не найден", file=sys.stderr)
        sys.exit(1)

    parser_obj = ConfigParser(text)
    try:
        result = parser_obj.parse()
        print(json.dumps(result, indent=4))
    except ParseError as e:
        print(f"Синтаксическая ошибка: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
#python main.py --input network
#python main.py --input physics
