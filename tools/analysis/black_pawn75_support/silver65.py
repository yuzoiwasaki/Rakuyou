import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-pawn75-support');base=json.load(open('results/black-plan-priority/king39-extended.json'))['moves'][:36];binary=Path('results/main-black-20261129-one/runtime/bin/match');moves=base+['7f7e','5c6d','3f7f'];e=Engine(binary,1,512,4,False)
try:a=e.analyze(moves,18,65,searchmoves=['6d6e','6a7b','4c4d','9c9d'],stop_after=55,multipv=4)
finally:e.close()
(p/'white40-comparison.json').write_text(json.dumps(dict(moves=moves,analysis=a),indent=2)+'\n');print('white40',[(c['pv'][0],c['score'],c['depth']) for c in a['candidates']],flush=True)
moves+=['6d6e'];records=[];es=[Engine(binary,1,512,1,shin) for shin in (True,False)]
try:
 for i in range(12):
  a=es[len(moves)%2].analyze(moves,18,65,stop_after=55);m=a['bestmove']
  if m in ('resign','win'):break
  moves.append(m);records.append(dict(ply=len(moves),move=m,analysis=a));print('silver65',len(moves),m,flush=True)
  (p/'silver65-rollout.json').write_text(json.dumps(dict(start_ply=37,moves=moves,records=records,specified_plies=[37,38,39,40]),indent=2)+'\n')
finally:
 for e in es:e.close()
