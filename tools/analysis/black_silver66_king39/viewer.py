import json,re,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.paired_selfplay import UsiEngine
p=Path('results/black-silver66-king39')
code=Path('results/early-silver68-review/prepare.py').read_text();exec(code[code.index('labels='):code.index('arms=[];')])
variants=[('pawn86','53手目８六歩から飛車交換','53手目８六歩を指定。54銀×25に55８五歩〜57８四歩〜59８三歩成。60銀×76・61と金×72で双方の飛車が持ち駒になる。77手目まで玉を動かす候補からの選び直しは０回。３九玉・４九金・７八金を維持。77手目直前の先手探索値−365。',53),('bishop57','53手目５七角から指す','53手目５七角を指定。以後の先手は上位５候補のうち玉を動かさない最上位、後手は制約なし。55手目のみ２八玉に代えて６八金を選択（差33cp）。59５八金。72飛×84・73角×84で飛車交換。77手目直前の先手探索値0。指定・選び直しは各局面に表示。',53)]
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
   states.append(dict(s,ply=n,label=label,specified=n==start or any(r['ply']==n and r.get('king_override',False) for r in g.get('records',[]))))
  games.append(dict(title=title,note=note,states=states));histories.append(moves)
finally:e.close()
for name in ['pawn86','bishop57']:
 g=json.loads((p/(name+'.json')).read_text())
 for r in g['records']:
  assert all(c['depth']==18 for c in r['analysis']['candidates'])
  histories.extend(g['moves'][:r['ply']-1]+c['pv'] for c in r['analysis']['candidates'])
for row in json.loads((p/'comparison.json').read_text()):
 cs=row['analysis']['candidates'];assert all(c['depth']==18 and c['score_type']=='cp' and 'bound' not in c.get('raw','') for c in cs);histories.extend(row['moves']+c['pv'] for c in cs)
r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(m)+'\n' for m in histories),text=True,capture_output=True);assert r.returncode==0,r.stderr
(p/'legality.json').write_text(json.dumps(dict(validated_histories=len(histories)),indent=2)+'\n')
old=Path('results/current-100-review/review.html').read_text();a=old.index('function svg(');svg=old[a:old.index('function show(',a)]
html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>６六銀の先で３九玉を維持する</title><style>body{font-family:system-ui;max-width:1000px;margin:auto;padding:20px;background:#faf9f6}svg{width:100%;max-width:540px}button,select{padding:10px;margin:5px}p{line-height:1.7}</style><h1>６六銀の先で３九玉を維持する</h1><p>先手新米長玉／後手通常、main138368a、深さ18・定跡OFF・1スレッド・Hash512MB。初手を指定。その後の先手は各局面のMultiPV上位５候補から玉を動かさない最上位を選び、後手は自由探索。探索内部の読み筋では玉の移動を禁止していません。定跡変更なし。</p><p>２五歩は取らせる前提です。53手目MultiPV10では８六歩−193、５七角−220、２八玉−241（先手視点）。玉を残す条件での構想検証であり、通常の自由対局や強さ改善の証拠とは区別します。</p><select id="select" onchange="choose(+this.value)"></select><p id="note"></p><button onclick="show(0)">分岐前</button><button onclick="show(n-1)">←１手</button><button onclick="show(n+1)">１手→</button><button onclick="show(99)">最後</button><h2 id="ply"></h2><p id="specified"></p><div id="board"></div><p id="moves"></p><script>const games=DATA;let selected=0,n=0;SVG
games.forEach((g,i)=>{const o=document.createElement('option');o.value=i;o.textContent=g.title;document.getElementById('select').appendChild(o)});
function choose(i){selected=i;show(0)}function show(i){const g=games[selected];n=Math.max(0,Math.min(g.states.length-1,i));const s=g.states[n];document.getElementById('note').textContent=g.note;document.getElementById('ply').textContent=s.ply+'手目 '+s.label;document.getElementById('specified').textContent=s.specified?'比較のために指定、または玉を残す条件で選び直した手です':'';document.getElementById('board').innerHTML=svg(s);document.getElementById('moves').textContent=g.states.slice(1,n+1).map(x=>x.ply+' '+x.label).join(' → ')}show(0);</script>'''
html=html.replace('DATA',json.dumps(games,ensure_ascii=False)).replace('SVG',svg);(p/'review.html').write_text(html);(p/'viewer-check.js').write_text(html.split('<script>')[1].split('</script>')[0]);(p/'states.json').write_text(json.dumps(games,ensure_ascii=False)+'\n');print('Validated histories',len(histories))
