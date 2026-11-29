import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-opening-priorities');base=json.load(open('results/main-black-20261129-two.json'))['games'][0]['moves'];binary=Path('results/main-black-20261129-two/runtime/bin/match')
for name,ply,move in [('rook26',11,'2h2f'),('silver38',11,'3i3h'),('gold58',29,'4i5h'),('rook29',29,'2h2i')]:
 moves=base[:ply-1]+[move];records=[];es=[Engine(binary,1,512,1,shin) for shin in (True,False)]
 try:
  for i in range(12):
   a=es[len(moves)%2].analyze(moves,18,65,stop_after=55);m=a['bestmove']
   if m in ('resign','win'):break
   moves.append(m);records.append(dict(ply=len(moves),move=m,analysis=a));print(name,len(moves),m,flush=True)
   (p/(name+'.json')).write_text(json.dumps(dict(start_ply=ply,moves=moves,records=records),indent=2)+'\n')
 finally:
  for e in es:e.close()
