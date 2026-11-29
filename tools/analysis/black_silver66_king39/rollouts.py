import json,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-silver66-king39');base=json.load(open('results/black-knight85-silver66/silver66.json'))['moves'][:52];binary=Path('results/main-black-20261129-one/runtime/bin/match')
for name,first in [('pawn86','8g8f'),('bishop57','7i5g')]:
 moves=base+[first];records=[];es=[Engine(binary,1,512,5,True),Engine(binary,1,512,1,False)]
 try:
  for i in range(24):
   black=len(moves)%2==0;n=5 if black else 1;a=es[len(moves)%2].analyze(moves,18,100,stop_after=90,multipv=n)
   cs=a['candidates'];assert all(c['depth']==18 and c['score_type']=='cp' for c in cs)
   candidates=[c for c in cs if not (black and c['pv'][0].startswith('3i'))];assert candidates,'No non-king candidate in top5'
   chosen=candidates[0];m=chosen['pv'][0];delta=int(cs[0]['score'])-int(chosen['score'])
   r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input='moves '+' '.join(moves+[m])+'\n',text=True,capture_output=True);assert r.returncode==0,r.stderr
   moves.append(m);records.append(dict(ply=len(moves),move=m,king_override=m!=a['bestmove'],regret_cp=delta,chosen_score=chosen['score'],analysis=a));print(name,len(moves),m,chosen['score'],'king_override',m!=a['bestmove'],'delta',delta,flush=True)
   (p/(name+'.json')).write_text(json.dumps(dict(start_ply=53,moves=moves,records=records,policy='Black top5 nonking at each root; White unrestricted; PVs unrestricted'),indent=2)+'\n')
 finally:
  for e in es:e.close()
