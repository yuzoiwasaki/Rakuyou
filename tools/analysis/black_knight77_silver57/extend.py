import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-knight77-silver57');binary=Path('results/main-black-20261129-one/runtime/bin/match');rows=[]
g=json.load(open(p/'silver64-rook76-plan.json'))
for name,moves,pool,n in [('gold45',g['moves'][:44],['6h5g','7f6f','7f3f','7f2f'],4),('gold47-trapped',g['moves'],None,3)]:
 # Horizontal retreat beyond file5 is blocked by own pawn56: exclude illegal moves.
 if pool:pool=['6h5g','7f6f'];n=2
 e=Engine(binary,1,512,n,True)
 try:a=e.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=n)
 finally:e.close()
 rows.append(dict(name=name,moves=moves,analysis=a));print(name,[(c['score'],c['pv'][:9]) for c in a['candidates']],flush=True)
(p/'follow.json').write_text(json.dumps(rows,indent=2)+'\n')
for name,source,end,steps in [('early-formation','pawn75-free-plan',46,14),('gold-escape','silver64-rook76-plan',44,10)]:
 moves=json.load(open(p/(source+'.json')))['moves'][:end];records=[];es=[Engine(binary,1,512,1,shin) for shin in (True,False)]
 try:
  for i in range(steps):
   a=es[len(moves)%2].analyze(moves,18,65,stop_after=55);m=a['bestmove']
   if m in ('resign','win'):break
   moves.append(m);records.append(dict(ply=len(moves),move=m,analysis=a));print(name,len(moves),m,flush=True)
   (p/(name+'.json')).write_text(json.dumps(dict(start_ply=41,moves=moves,records=records),indent=2)+'\n')
 finally:
  for e in es:e.close()
