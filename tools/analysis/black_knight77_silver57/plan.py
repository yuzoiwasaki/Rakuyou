import json,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-knight77-silver57');binary=Path('results/main-black-20261129-one/runtime/bin/match')
for name in ['silver64-rook76','pawn75-free']:
 moves=json.load(open('results/black-pawn75-support/'+name+'.json'))['moves'][:40];records=[];es=[Engine(binary,1,512,1,shin) for shin in (True,False)]
 try:
  for i in range(6):
   a=es[len(moves)%2].analyze(moves,18,65,stop_after=55);specified={41:'8i7g',43:'5g5f',45:'6h5g'}.get(len(moves)+1);m=specified or a['bestmove']
   r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input='moves '+' '.join(moves+[m])+'\n',capture_output=True,text=True);assert r.returncode==0,r.stderr
   moves.append(m);records.append(dict(ply=len(moves),move=m,specified=bool(specified),analysis=a));print(name,len(moves),m,'specified' if specified else 'searched','best',a['bestmove'],a['candidates'][0]['score'],flush=True)
   (p/(name+'-plan.json')).write_text(json.dumps(dict(start_ply=41,moves=moves,records=records),indent=2)+'\n')
 finally:
  for e in es:e.close()
