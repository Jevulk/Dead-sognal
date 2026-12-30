from pathlib import Path
p=Path(__file__).parent
template=(p/'walk-template.html').read_text()
(p/'walk.html').write_text(template.replace('/*GEOMETRY*/',(p/'geometry.json').read_text()))
