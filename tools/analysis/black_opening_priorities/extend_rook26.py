import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-opening-priorities');g=json.load(open(p/'rook26.json'));moves=g['moves'].copy();records=[];es=[Engine(Path('results/main-black-20261129-two/runtime/bin/match'),1,512,1,shin) for shin in (True,False)]
try:
 for i in range(12):
  a=es[len(moves)%2].analyze(moves,18,65,stop_after=55);m=a['bestmove']
  if m in ('resign','win'):break
  moves.append(m);records.append(dict(ply=len(moves),move=m,analysis=a));print(len(moves),m,flush=True)
  (p/'rook26-extended.json').write_text(json.dumps(dict(start_ply=23,moves=moves,records=records),indent=2)+'\n')
finally:
 for e in es:e.close()
