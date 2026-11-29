import json,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-plan-priority');moves=json.load(open(p/'king39-extended.json'))['moves'][:38];pool=['7f7e','6g6f','3f2f','4i5h']
e=Engine(Path('results/main-black-20261129-one/runtime/bin/match'),1,512,len(pool),True)
try:a=e.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=len(pool))
finally:e.close()
(p/'compare39.json').write_text(json.dumps(dict(moves=moves,pool=pool,analysis=a),indent=2)+'\n')
for c in a['candidates']:print(c['pv'][0],c['score'],c['depth'],' '.join(c['pv'][:10]))
