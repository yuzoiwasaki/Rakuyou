import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-before-pawn66');base=json.load(open('results/black-plan-priority/king39-extended.json'))['moves'];binary=Path('results/main-black-20261129-one/runtime/bin/match')
for name,ply,move in [('wait-pawn16',39,'1g1f'),('center-pawn56',39,'5g5f'),('early-rook26',37,'3f2f')]:
 moves=base[:ply-1]+[move];records=[];es=[Engine(binary,1,512,1,shin) for shin in (True,False)]
 try:
  for i in range(12):
   a=es[len(moves)%2].analyze(moves,18,65,stop_after=55);m=a['bestmove']
   if m in ('resign','win'):break
   moves.append(m);records.append(dict(ply=len(moves),move=m,analysis=a));print(name,len(moves),m,flush=True)
   (p/(name+'.json')).write_text(json.dumps(dict(start_ply=ply,moves=moves,records=records),indent=2)+'\n')
 finally:
  for e in es:e.close()
