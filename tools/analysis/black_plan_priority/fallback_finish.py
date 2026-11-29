import json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-plan-priority');previous=json.load(open(p/'fallback-corrected.json'));moves=previous['moves'].copy();start=previous['start_ply'];records=previous['records'].copy();binary=Path('results/main-black-20261129-one/runtime/bin/match');es=[Engine(binary,1,512,1,shin) for shin in (True,False)];targets=['3g3f','2i3g','2f2i'];achieved=set(previous['achieved'])
def legal(e,moves):
 e.send('position startpos moves '+' '.join(moves));e.send('legalmoves');e.send('d');found=set()
 while True:
  line=e.lines.get(timeout=10)
  if line.startswith('move: '):return found
  w=line.split()
  if w and all(re.fullmatch(r'(?:[1-9][a-i][1-9][a-i]\+?|[PLNSGBR]\*[1-9][a-i])',s) for s in w):found.update(w)
try:
 for i in range(16):
  ply=len(moves)+1;e=es[len(moves)%2];a=e.analyze(moves,18,65,stop_after=55);m=a['bestmove'];source='search';comparison=None;gap=None
  target=next((t for t in targets if t not in achieved),None) if ply%2 else None
  if target and target!=m and target in legal(e,moves):
   c=Engine(binary,1,512,2,True)
   try:comparison=c.analyze(moves,18,65,searchmoves=[m,target],stop_after=55,multipv=2)
   finally:c.close()
   cs=comparison['candidates'];assert all(c['depth']==18 and c['score_type']=='cp' and 'bound' not in c.get('raw','') for c in cs)
   scores={c['pv'][0]:int(c['score']) for c in cs};gap=max(scores.values())-scores[target]
   if gap<=100:m=target;source='specified-plan'
   print('target',ply,target,scores,'gap',gap,source,flush=True)
  if m in ('resign','win'):break
  if ply%2 and m in targets:achieved.add(m)
  moves.append(m);records.append(dict(ply=ply,move=m,source=source,analysis=a,comparison=comparison,target=target,gap=gap));print(ply,m,source,flush=True)
  (p/'fallback-corrected.json').write_text(json.dumps(dict(start_ply=start,moves=moves,records=records,achieved=sorted(achieved)),indent=2)+'\n')
  if len(achieved)==len(targets):break
finally:
 for e in es:e.close()
