import json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-plan-priority');moves=json.load(open('results/black-hineri-low-formation/free.json'))['moves'][:36];binary=Path('results/main-black-20261129-one/runtime/bin/match')
pool=['3g3f','4i5h','4h3i'];e=Engine(binary,1,512,3,True)
try:a=e.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=3)
finally:e.close()
(p/'compare37.json').write_text(json.dumps(dict(moves=moves,pool=pool,analysis=a),indent=2)+'\n');print('compare37',[(c['pv'][0],c['score']) for c in a['candidates']],flush=True)
cs=a['candidates'];assert all(c['depth']==18 and c['score_type']=='cp' and 'bound' not in c.get('raw','') for c in cs)
scores={c['pv'][0]:int(c['score']) for c in cs}
if max(scores.values())-scores['3g3f']>300:sys.exit(0)
moves+=['3g3f'];start=len(moves);records=[];es=[Engine(binary,1,512,1,shin) for shin in (True,False)]
try:
 for i in range(16):
  ply=len(moves)+1;a=es[len(moves)%2].analyze(moves,18,65,stop_after=55);m=a['bestmove'];source='search';comparison=None
  target={39:'2i3g',41:'4i5h',43:'2f2i'}.get(ply)
  if target:
   v=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input='moves '+' '.join(moves+[target])+'\n',text=True,capture_output=True);assert v.returncode==0,v.stderr
   pool=list(dict.fromkeys([m,target]));e=Engine(binary,1,512,len(pool),True)
   try:comparison=e.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=len(pool))
   finally:e.close()
   cs=comparison['candidates'];assert all(c['depth']==18 and c['score_type']=='cp' and 'bound' not in c.get('raw','') for c in cs)
   scores={c['pv'][0]:int(c['score']) for c in cs};gap=max(scores.values())-scores[target];print('plan',ply,target,scores,'gap',gap,flush=True)
   if gap>300:
    (p/'fallback-order-stop.json').write_text(json.dumps(dict(moves=moves,target=target,analysis=comparison),indent=2)+'\n');break
   m=target;source='specified-plan'
  if m in ('resign','win'):break
  moves.append(m);records.append(dict(ply=ply,move=m,source=source,analysis=a,comparison=comparison));print(ply,m,source,flush=True)
  (p/'fallback-order.json').write_text(json.dumps(dict(start_ply=start,moves=moves,records=records),indent=2)+'\n')
finally:
 for e in es:e.close()
