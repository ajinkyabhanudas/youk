"""Projects with number fields and calculated fields that hold a formula."""
import ast
import operator
import re
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS projects (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS fields (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, formula TEXT);
CREATE TABLE IF NOT EXISTS field_values (project_id INTEGER, field_id INTEGER, value REAL, UNIQUE (project_id, field_id));
"""

OPERATIONS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
}


def init(db):
    db.executescript(SCHEMA)


def add_project(db, name):
    return db.execute("INSERT INTO projects (name) VALUES (?)", (name,)).lastrowid


def add_field(db, name, formula=None):
    """Field names are single words. A field with a formula is calculated."""
    if not re.fullmatch(r"[A-Za-z_]\w*", name):
        raise ValueError("Field names are single words")
    if formula is not None:
        ast.parse(formula, mode="eval")
    return db.execute("INSERT INTO fields (name, formula) VALUES (?, ?)", (name, formula)).lastrowid


def set_value(db, project_id, name, value):
    field_id = db.execute("SELECT id FROM fields WHERE name = ? AND formula IS NULL", (name,)).fetchone()[0]
    db.execute("INSERT OR REPLACE INTO field_values VALUES (?, ?, ?)", (project_id, field_id, value))


def get_value(db, project_id, name):
    """The value of a field for a project; calculated fields are worked out from their formula."""
    row = db.execute("SELECT id, formula FROM fields WHERE name = ?", (name,)).fetchone()
    if row is None:
        raise ValueError("Unknown field: " + name)
    if row[1] is not None:
        return _calculate(db, project_id, ast.parse(row[1], mode="eval").body)
    value = db.execute("SELECT value FROM field_values WHERE project_id = ? AND field_id = ?",
                       (project_id, row[0])).fetchone()
    return value[0] if value else 0


def _calculate(db, project_id, node):
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATIONS:
        left, right = _calculate(db, project_id, node.left), _calculate(db, project_id, node.right)
        return OPERATIONS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -_calculate(db, project_id, node.operand)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.Name):
        return get_value(db, project_id, node.id)
    raise ValueError("Not allowed in a formula")


def suggest_fields(db, text):
    """Fields offered in the formula editor for the word being typed at the end of the text."""
    word = re.search(r"\w*$", text).group()
    rows = db.execute("SELECT name, formula FROM fields WHERE name LIKE ? ORDER BY name", (word + "%",))
    return [{"insert": name, "label": name + (" (calculated)" if formula else "")} for name, formula in rows]


OPERATORS = [("+", "plus"), ("-", "minus"), ("*", "multiply"), ("/", "divide"), ("%", "remainder after dividing (modulo), not a percentage"),
             ("(", "open parenthesis"), (")", "close parenthesis")]


def suggest_operators(db, text):
    """Operators that can come next: after a value one that continues it, otherwise an opening parenthesis."""
    after_value = re.search(r"[\w.)]\s*$", text) is not None
    is_open = text.count("(") > text.count(")")
    return [{"insert": sign, "label": label} for sign, label in OPERATORS
            if (sign == "(") != after_value and (sign != ")" or is_open)]
