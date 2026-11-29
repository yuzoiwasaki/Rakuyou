import json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-hineri-low-formation');g=json.load(open('results/black-closed-bishop-before-pawn76/rook26-extended/continuation.json'));out=[]
for ply,pool in [(25,['9g9f','1g1f','3f8f','4i5h']),(31,['9g9f','4h3i','5f8f','4i5h','7g7f'])]:
 moves=g['moves'][:ply-1]
 v=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(moves+[m])+'\n' for m in pool),text=True,capture_output=True);assert v.returncode==0,v.stderr
 e=Engine(Path('results/main-black-20261129-one/runtime/bin/match'),1,512,len(pool),True)
 try:a=e.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=len(pool))
 finally:e.close()
 assert all(c['depth']==18 and c['score_type']=='cp' and 'bound' not in c.get('raw','') for c in a['candidates'])
 out.append(dict(ply=ply,moves=moves,pool=pool,analysis=a));(p/'comparison.json').write_text(json.dumps(out,indent=2)+'\n')
 print(ply,[(c['pv'][0],c['score']) for c in a['candidates']],flush=True)
