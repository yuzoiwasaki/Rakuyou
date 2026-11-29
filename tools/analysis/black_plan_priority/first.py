import json,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-plan-priority');moves=json.load(open('results/black-closed-bishop-before-pawn76/rook26-extended/continuation.json'))['moves'][:24];pool=['4h3i','9g9f','1g1f','3f8f'];binary=Path('results/main-black-20261129-one/runtime/bin/match')
e=Engine(binary,1,512,len(pool),True)
try:a=e.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=len(pool))
finally:e.close()
(p/'compare25.json').write_text(json.dumps(dict(moves=moves,pool=pool,analysis=a),indent=2)+'\n');print('compare25',[(c['pv'][0],c['score'],c['depth']) for c in a['candidates']],flush=True)
moves+=['4h3i'];records=[];es=[Engine(binary,1,512,1,shin) for shin in (True,False)]
try:
 for i in range(12):
  a=es[len(moves)%2].analyze(moves,18,65,stop_after=55);m=a['bestmove'];moves.append(m);records.append(dict(ply=len(moves),move=m,analysis=a));print(len(moves),m,flush=True)
  (p/'king39-free.json').write_text(json.dumps(dict(start_ply=25,moves=moves,records=records),indent=2)+'\n')
finally:
 for e in es:e.close()
