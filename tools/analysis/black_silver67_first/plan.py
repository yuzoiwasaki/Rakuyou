import json,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-silver67-first');base=json.load(open('results/main-black-20261201-one.json'))['games'][0]['moves'];moves=base[:16]+['6h6g'];records=[];binary=Path('results/main-black-20261201-one/runtime/bin/match');es=[Engine(binary,1,512,1,shin) for shin in (True,False)]
plan={19:'3i3h',21:'4g4f',23:'3h4g',25:'4i5h',27:'3g3f',29:'2i3g',31:'2h2i'}
try:
 for i in range(26):
  ply=len(moves)+1;a=es[len(moves)%2].analyze(moves,18,65,stop_after=55);m=plan.get(ply,a['bestmove']);comparison=None;delta=0
  if m!=a['bestmove']:
   r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input='moves '+' '.join(moves+[m])+'\n',capture_output=True,text=True);assert r.returncode==0,r.stderr
   e=Engine(binary,1,512,2,True)
   try:comparison=e.analyze(moves,18,65,searchmoves=[m,a['bestmove']],stop_after=55,multipv=2)
   finally:e.close()
   chosen=next(c for c in comparison['candidates'] if c['pv'][0]==m);delta=int(comparison['candidates'][0]['score'])-int(chosen['score'])
  moves.append(m);records.append(dict(ply=ply,move=m,specified=ply in plan,analysis=a,comparison=comparison,regret_cp=delta));print(ply,m,'specified',ply in plan,'best',a['bestmove'],'delta',delta,flush=True)
  (p/'early-right.json').write_text(json.dumps(dict(start_ply=17,moves=moves,records=records),indent=2)+'\n')
  if delta>250:print('Stop: large cost',flush=True);break
finally:
 for e in es:e.close()
