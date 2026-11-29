import json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-hineri-low-formation');moves=json.load(open(p/'free.json'))['moves'][:26]+['8i9g'];start=len(moves);records=[]
es=[Engine(Path('results/main-black-20261129-one/runtime/bin/match'),1,512,1,shin) for shin in (True,False)]
try:
 for i in range(12):
  ply=len(moves)+1;e=es[len(moves)%2];a=e.analyze(moves,18,65,stop_after=55);m=a['bestmove'];source='search';comparison=None
  target={29:'3f3e',31:'3e8e'}.get(ply)
  if target:
   valid=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input='moves '+' '.join(moves+[target])+'\n',text=True,capture_output=True)
   if valid.returncode:raise RuntimeError('Planned move is illegal: '+target)
   pool=list(dict.fromkeys([m,target]));c=Engine(Path('results/main-black-20261129-one/runtime/bin/match'),1,512,len(pool),True)
   try:comparison=c.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=len(pool))
   finally:c.close()
   scores={v['pv'][0]:int(v['score']) for v in comparison['candidates']}
   assert all(v['depth']==18 and v['score_type']=='cp' and 'bound' not in v.get('raw','') for v in comparison['candidates'])
   gap=max(scores.values())-scores[target]
   print('plan',ply,target,scores,'gap',gap,flush=True)
   # A deliberately loose experiment-only stop, not a live rule or acceptance criterion.
   if gap>300:
    (p/'plan-stopped.json').write_text(json.dumps(dict(ply=ply,moves=moves,target=target,analysis=comparison,gap=gap),indent=2)+'\n');break
   m=target;source='specified-plan'
  if m in ('resign','win'):break
  moves.append(m);records.append(dict(ply=ply,move=m,source=source,analysis=a,comparison=comparison));print(ply,m,source,flush=True)
  (p/'planned.json').write_text(json.dumps(dict(start_ply=start,moves=moves,records=records),indent=2)+'\n')
finally:
 for e in es:e.close()
