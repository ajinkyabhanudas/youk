In the formula editor for calculated fields, suggest the available mathematical operators as the user types: plus, minus, multiply, divide, percent and parentheses.

Please add `suggest_operators(db, text)`, where `text` is what has been typed in the formula so far. It returns a list of dicts in the same form as `suggest_fields`: `insert` is the character that goes into the formula (`+`, `-`, `*`, `/`, `%`, `(`, `)`) and `label` is the wording shown next to it in the list.
