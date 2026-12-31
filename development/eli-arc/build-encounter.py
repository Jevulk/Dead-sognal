from pathlib import Path
p=Path(__file__).parent
template=(p/'encounter.template.html').read_text()
for token,name in [('/* HISTORY_SOURCE */','history.cjs'),('/* ENCOUNTER_SOURCE */','encounter.js')]:
 assert template.count(token)==1
 template=template.replace(token,(p/name).read_text())
(p/'index.html').write_text(template)
