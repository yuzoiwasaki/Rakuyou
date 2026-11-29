import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-silver66-king39');moves=json.load(open('results/black-knight85-silver66/silver66.json'))['moves'][:52]
e=Engine(Path('results/main-black-20261129-one/runtime/bin/match'),1,512,10,True)
try:a=e.analyze(moves,18,100,stop_after=90,multipv=10)
finally:e.close()
(p/'comparison.json').write_text(json.dumps([dict(ply=53,moves=moves,analysis=a)],indent=2)+'\n')
print([(c['pv'][0],c['score'],c['depth'],c['pv'][:9]) for c in a['candidates']],flush=True)
