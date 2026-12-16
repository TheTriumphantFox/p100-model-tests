class SgfTree:
    def __init__(self, properties=None, children=None):
        self.properties = properties or {}
        self.children = children or []

    def __eq__(self, other):
        if not isinstance(other, SgfTree):
            return False
        for key, value in self.properties.items():
            if key not in other.properties:
                return False
            if other.properties[key] != value:
                return False
        for key in other.properties.keys():
            if key not in self.properties:
                return False
        if len(self.children) != len(other.children):
            return False
        for child, other_child in zip(self.children, other.children):
            if child != other_child:
                return False
        return True

    def __ne__(self, other):
        return not self == other


def parse(input_string):
    if not input_string or not input_string.startswith('(') or not input_string.endswith(')'):
        raise ValueError("tree missing")

    content = input_string[1:-1]

    if not content:
        raise ValueError("tree with no nodes")

    if content[0] != ';':
        raise ValueError("tree missing")

    parser = _SgfParser(content)
    return parser.parse()


class _SgfParser:
    def __init__(self, text):
        self.text = text
        self.pos = 0

    def parse(self):
        return self._parse_node()

    def _parse_node(self):
        if self.pos >= len(self.text) or self.text[self.pos] != ';':
            raise ValueError("tree missing")
        self.pos += 1

        properties = {}
        children = []

        while self.pos < len(self.text):
            if self.text[self.pos] == ';':
                children.append(self._parse_node())
            elif self.text[self.pos] == '(':
                children.append(self._parse_tree())
            elif self.text[self.pos] == ')':
                self.pos += 1
                break
            elif self.text[self.pos].isalpha():
                key = self._parse_key()
                if self.pos >= len(self.text) or self.text[self.pos] != '[':
                    raise ValueError("properties without delimiter")
                self.pos += 1
                values = []
                while self.pos < len(self.text) and self.text[self.pos] == '[':
                    self.pos += 1
                    value = self._parse_value()
                    values.append(value)
                properties[key] = values
            else:
                self.pos += 1

        return SgfTree(properties, children)

    def _parse_key(self):
        start = self.pos
        while self.pos < len(self.text) and self.text[self.pos].isalpha():
            if self.text[self.pos].islower():
                raise ValueError("property must be in uppercase")
            self.pos += 1
        return self.text[start:self.pos]

    def _parse_tree(self):
        self.pos += 1  # skip '('
        node = self._parse_node()
        if self.pos < len(self.text) and self.text[self.pos] == ')':
            self.pos += 1
        return node

    def _parse_value(self):
        result = []
        while self.pos < len(self.text):
            if self.text[self.pos] == ']':
                self.pos += 1
                break
            elif self.text[self.pos] == '\\':
                self.pos += 1
                if self.pos < len(self.text):
                    if self.text[self.pos] == '\n':
                        # line continuation: skip the newline
                        self.pos += 1
                    elif self.text[self.pos] == '\\':
                        result.append('\\')
                        self.pos += 1
                    elif self.text[self.pos].isspace():
                        # whitespace after escape: convert to space (unless newline, handled above)
                        result.append(' ')
                        self.pos += 1
                    else:
                        # non-whitespace after escape: insert as-is
                        result.append(self.text[self.pos])
                        self.pos += 1
            elif self.text[self.pos] == '\n':
                # newline not preceded by escape: keep as newline
                result.append('\n')
                self.pos += 1
            elif self.text[self.pos].isspace():
                # other whitespace: convert to space
                result.append(' ')
                self.pos += 1
            else:
                result.append(self.text[self.pos])
                self.pos += 1
        return ''.join(result)
