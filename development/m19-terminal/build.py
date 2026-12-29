from pathlib import Path
import json
p=Path(__file__).parent
layout=json.loads((p.parent/'m19-scale/layout.json').read_text())
data=(p/'terminal.json').read_text()
template=(p/'template.html').read_text()
(p/'index.html').write_text(template.replace('/*DATA*/',data).replace('/*ENGINE*/',(p/'engine.js').read_text()).replace('/*LAYOUT*/',json.dumps(layout)))
