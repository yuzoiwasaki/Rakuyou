import json,re,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.paired_selfplay import UsiEngine
p=Path('results/black-pawn75-support')
code=Path('results/early-silver68-review/prepare.py').read_text();exec(code[code.index('labels='):code.index('arms=[];')])
variants=[('pawn75-free','37手目７五歩だけ指定','37手目比較：７七桂−114、７五歩−236、２六飛−407。７五歩だけ指定し16手を自由探索。後手は９四歩から金を進め、先手は51６六飛・53２八玉へ。',37),('silver64-rook76','７五歩・６四銀・７六飛','37〜39手目を指定し16手を自由探索。後手７二金〜８三金〜８四金が課題。48６五銀には49７七飛。52角×97成で後手から角交換。',37),('silver65-rollout','６五銀に飛車を逃がす','37〜40手目７五歩・６四銀・７六飛・６五銀を指定。41３六飛・42５五歩・43７七桂・44５四銀・45７六飛・46４五銀。後手銀も転回できる。以後12手は自由探索。',37),('baseline','37手目７七桂から前回の順','比較用の前回棋譜。39６六歩・43６七銀から51５八金へ。',37)]
e=UsiEngine(Path('results/main-black-20261129-one/runtime/bin/match'),True,False,1,64,None,0)
def snap(moves):
 e.send('position startpos moves '+' '.join(moves));e.send('d');sf=None
 while True:
  line=e.lines.get(timeout=10);w=line.split()
  if len(w)==4 and '/' in w[0] and w[1] in ('b','w'):sf=' '.join(w[:3])
  if line.startswith('move: '):break
 assert sf
 return dict(state(sf),sfen=sf)
games=[];histories=[]
try:
 for name,title,note,start in variants:
  file=Path('results/black-plan-priority/king39-73.json') if name=='baseline' else p/(name+'.json');g=json.loads(file.read_text());moves=g['moves'][:51] if name=='baseline' else g['moves'];states=[]
  for n in range(start-1,len(moves)+1):
   s=snap(moves[:n]);label='分岐前'
   if n>=start:
    m=moves[n-1];piece=labels[m[0]] if m[1]=='*' else next(z['label'] for z in states[-1]['pieces'] if z['file']==int(m[0]) and z['rank']==ord(m[1])-96)
    label=('▲' if n%2 else '△')+m[2]+'一二三四五六七八九'[ord(m[3])-97]+piece+('打' if m[1]=='*' else '')+('成' if m.endswith('+') else '')
   states.append(dict(s,ply=n,label=label,specified=n in ({'pawn75-free':[37],'silver64-rook76':[37,38,39],'silver65-rollout':[37,38,39,40],'baseline':[]}[name])))
  games.append(dict(title=title,note=note,states=states));histories.append(moves)
finally:e.close()
for name in ['pawn75-free','silver64-rook76','silver65-rollout']:
 g=json.loads((p/(name+'.json')).read_text())
 for r in g['records']:
  assert all(c['depth']==18 for c in r['analysis']['candidates'])
  histories.extend(g['moves'][:r['ply']-1]+c['pv'] for c in r['analysis']['candidates'])
rows=json.loads((p/'comparison.json').read_text())+json.loads((p/'follow.json').read_text())+[json.loads((p/'white40-comparison.json').read_text())]
for row in rows:
 cs=row['analysis']['candidates'];assert all(c['depth']==18 and c['score_type']=='cp' and 'bound' not in c.get('raw','') for c in cs);histories.extend(row['moves']+c['pv'] for c in cs)
r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(m)+'\n' for m in histories),text=True,capture_output=True);assert r.returncode==0,r.stderr
(p/'legality.json').write_text(json.dumps(dict(validated_histories=len(histories)),indent=2)+'\n')
old=Path('results/current-100-review/review.html').read_text();a=old.index('function svg(');svg=old[a:old.index('function show(',a)]
html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>７五歩と７六飛の構想</title><style>body{font-family:system-ui;max-width:1000px;margin:auto;padding:20px;background:#faf9f6}svg{width:100%;max-width:540px}button,select{padding:10px;margin:5px}p{line-height:1.7}</style><h1>７五歩と７六飛の構想</h1><p>先手新米長玉／後手通常、main138368a、深さ18・定跡OFF・1スレッド・Hash512MB。各案で明示した１〜４手を指定し、その後は自由探索。定跡変更なし。</p><p>７五歩から７六飛で支える構想を検証。７七桂は最初の37手目、６四銀への応手、６五銀から飛車が逃げた後で意味が異なります。短い指し継ぎであり、強さの改善を確認したものではありません。</p><select id="select" onchange="choose(+this.value)"></select><p id="note"></p><button onclick="show(0)">分岐前</button><button onclick="show(n-1)">←１手</button><button onclick="show(n+1)">１手→</button><button onclick="show(99)">最後</button><h2 id="ply"></h2><p id="specified"></p><div id="board"></div><p id="moves"></p><script>const games=DATA;let selected=0,n=0;SVG
games.forEach((g,i)=>{const o=document.createElement('option');o.value=i;o.textContent=g.title;document.getElementById('select').appendChild(o)});
function choose(i){selected=i;show(0)}function show(i){const g=games[selected];n=Math.max(0,Math.min(g.states.length-1,i));const s=g.states[n];document.getElementById('note').textContent=g.note;document.getElementById('ply').textContent=s.ply+'手目 '+s.label;document.getElementById('specified').textContent=s.specified?'比較のために指定した手です':'';document.getElementById('board').innerHTML=svg(s);document.getElementById('moves').textContent=g.states.slice(1,n+1).map(x=>x.ply+' '+x.label).join(' → ')}show(0);</script>'''
html=html.replace('DATA',json.dumps(games,ensure_ascii=False)).replace('SVG',svg);(p/'review.html').write_text(html);(p/'viewer-check.js').write_text(html.split('<script>')[1].split('</script>')[0]);(p/'states.json').write_text(json.dumps(games,ensure_ascii=False)+'\n');print('Validated histories',len(histories))
