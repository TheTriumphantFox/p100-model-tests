class SgfTree:
    def __init__(self, properties=None, children=None):
        self.properties = properties or {}
        self.children = children or []

    def __eq__(self, other):
        if not isinstance(other, SgfTree):
            return False
        if self.properties.keys() != other.properties.keys():
            return False
        for key in self.properties:
            if self.properties[key] != other.properties[key]:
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
    if not input_string:
        raise ValueError("tree missing")

    parser = _SgfParser(input_string)
    return parser.parse_tree()


class _SgfParser:
    def __init__(self, text):
        self.text = text
        self.pos = 0

    def parse_tree(self):
        if self.pos >= len(self.text) or self.text[self.pos] != '(':
            raise ValueError("tree missing")
        self.pos += 1  # consume '('

        if self.pos >= len(self.text) or self.text[self.pos] != ';':
            raise ValueError("tree with no nodes")
        self.pos += 1  # consume ';'

        root = self.parse_node()

        current = root
        while self.pos < len(self.text) and self.text[self.pos] == ';':
            self.pos += 1  # consume ';'
            child = self.parse_node()
            current.children.append(child)
            current = child

        if self.pos >= len(self.text) or self.text[self.pos] != ')':
            raise ValueError("tree missing")
        self.pos += 1  # consume ')'

        return root

    def parse_node(self):
        properties = {}
        children = []

        while self.pos < len(self.text) and self.text[self.pos] not in ';)':
            if self.text[self.pos] == '(':
                child = self.parse_tree()
                children.append(child)
            else:
                key, values = self.parse_property()
                properties[key] = values

        return SgfTree(properties=properties, children=children)

    def parse_property(self):
        start = self.pos
        while self.pos < len(self.text) and self.text[self.pos].isalpha():
            self.pos += 1
        key = self.text[start:self.pos]

        if not key:
            raise ValueError("properties without delimiter")

        if not key.isupper():
            raise ValueError("property must be in uppercase")

        values = []
        while self.pos < len(self.text) and self.text[self.pos] == '[':
            value = self.parse_value()
            values.append(value)

        if not values:
            raise ValueError("properties without delimiter")

        return key, values

    def parse_value(self):
        if self.pos >= len(self.text) or self.text[self.pos] != '[':
            raise ValueError("properties without delimiter")
        self.pos += 1  # consume '['

        result = []
        while self.pos < len(self.text) and self.text[self.pos] != ']':
            ch = self.text[self.pos]
            if ch == '\\':
                self.pos += 1
                if self.pos < len(self.text):
                    esc = self.text[self.pos]
                    if esc == '\n':
                        pass  # newline after backslash is removed
                    elif esc in (' ', '\t', '\r'):
                        result.append(' ')
                    else:
                        result.append(esc)
                    self.pos += 1
            else:
                if ch in (' ', '\t', '\r'):
                    result.append(' ')
                else:
                    result.append(ch)
                self.pos += 1

        if self.pos >= len(self.text) or self.text[self.pos] != ']':
            raise ValueError("properties without delimiter")
        self.pos += 1  # consume ']'

        return ''.join(result)
