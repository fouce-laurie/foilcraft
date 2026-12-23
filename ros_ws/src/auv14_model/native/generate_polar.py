"""Build the fixed V15 kernel's polar tables from the reference defaults."""
from pathlib import Path
import re
import sys

source = Path(sys.argv[1]).read_text()
tables = []
for name, rows, cols in [('CL_break_deg', 1, 4), ('CL_coeff', 4, 6),
                         ('CD_break_deg', 1, 7), ('CD_coeff', 7, 5)]:
    data = re.search(r'P\.main_wings\.polar\.' + name + r'\s*=\s*\[([^]]+)\]', source)[1]
    matrix = [row.split() for row in data.replace('...', '').split(';')]
    if len(matrix) != rows or any(len(row) != cols for row in matrix):
        raise ValueError(name)
    values = [', '.join(str(float(v)) for v in row) for row in matrix]
    shape = f'[{cols}]' if rows == 1 else f'[{rows}][{cols}]'
    body = values[0] if rows == 1 else ', '.join('{' + v + '}' for v in values)
    tables.append(f'constexpr double {name}{shape} = {{{body}}};')
Path(sys.argv[2]).write_text('\n'.join(tables) + '\n')
