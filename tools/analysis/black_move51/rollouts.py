import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-move51-alternatives');base=json.load(open('results/black-plan-priority/king39-73.json'))['moves'][:50];binary=Path('results/main-black-20261129-one/runtime/bin/match')
for name,move in [('pawn56','5g5f'),('pawn65','6f6e'),('rook26','3f2f'),('knight65','7g6e')]:
 moves=base+[move];records=[];es=[Engine(binary,1,512,1,shin) for shin in (True,False)]
 try:
  for i in range(8):
   a=es[len(moves)%2].analyze(moves,18,65,stop_after=55);m=a['bestmove']
   if m in ('resign','win'):break
   moves.append(m);records.append(dict(ply=len(moves),move=m,analysis=a));print(name,len(moves),m,flush=True)
   (p/(name+'.json')).write_text(json.dumps(dict(start_ply=51,moves=moves,records=records),indent=2)+'\n')
 finally:
  for e in es:e.close()
