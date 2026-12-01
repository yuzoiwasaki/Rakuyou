import json,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-hineri-pawn74');root=json.load(open('results/main-black-20261201-one.json'))['games'][0]['moves'];moves=root[:10]+['2h2f','3a3b','3i3h'];records=[];binary=Path('results/main-black-20261201-one/runtime/bin/match');es=[Engine(binary,1,512,5,True),Engine(binary,1,512,1,False)]
plan={15:'2f3f',17:'4h3i'}
try:
 for i in range(24):
  ply=len(moves)+1;black=ply%2==1;n=5 if black else 1;a=es[len(moves)%2].analyze(moves,18,100,stop_after=90,multipv=n)
  cs=a['candidates'];m=plan.get(ply)
  if m is None:m=next(c['pv'][0] for c in cs if not(black and ply>17 and c['pv'][0].startswith('3i')))
  comparison=None
  if m not in [c['pv'][0] for c in cs]:
   e=Engine(binary,1,512,2,True)
   try:comparison=e.analyze(moves,18,100,searchmoves=[m,a['bestmove']],stop_after=90,multipv=2)
   finally:e.close()
  pool=comparison['candidates'] if comparison else cs;chosen=next(c for c in pool if c['pv'][0]==m);delta=int(pool[0]['score'])-int(chosen['score'])
  r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input='moves '+' '.join(moves+[m])+'\n',capture_output=True,text=True);assert r.returncode==0,r.stderr
  moves.append(m);records.append(dict(ply=ply,move=m,analysis=a,comparison=comparison,selected=m!=a['bestmove'],regret_cp=delta));print(ply,m,'best',a['bestmove'],'delta',delta,flush=True)
  (p/'low-plan.json').write_text(json.dumps(dict(start_ply=11,moves=moves,records=records,specified=[11,12,13,15,17],policy='After17 keepBlackK39 by top5 root selection; opponent free after12'),indent=2)+'\n')
  if delta>300:print('Stop: large root cost',flush=True);break
finally:
 for e in es:e.close()
