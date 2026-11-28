import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/white-gold-family');f=next(f for f in json.loads((p/'selected.json').read_text()) if f['id']=='actual_gold32_4g4f');moves=f['moves']+[f['target']];start=len(moves);records=[]
es=[Engine(Path('results/defense-preference-shadow-one/runtime/bin/match'),1,512,1,shin) for shin in (False,True)]
try:
 for i in range(12):
  a=es[len(moves)%2].analyze(moves,18,65,stop_after=55);m=a['bestmove']
  if m in ('resign','win'):break
  moves.append(m);records.append(dict(ply=len(moves),move=m,analysis=a));print(len(moves),m,flush=True)
  (p/'continuation.json').write_text(json.dumps(dict(start_ply=start,moves=moves,records=records),indent=2)+'\n')
finally:
 for e in es:e.close()
