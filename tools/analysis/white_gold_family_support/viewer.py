import json,re,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.paired_selfplay import UsiEngine
p=Path('results/white-gold-family');selected=json.loads((p/'selected.json').read_text());cont=json.loads((p/'continuation.json').read_text())
code=Path('results/early-silver68-review/prepare.py').read_text();exec(code[code.index('labels='):code.index('arms=[];')])
e=UsiEngine(Path('results/defense-preference-shadow-one/runtime/bin/match'),True,False,1,64,None,0)
def snap(moves):
 e.send('position startpos moves '+' '.join(moves));e.send('d');sf=None
 while True:
  line=e.lines.get(timeout=10);w=line.split()
  if len(w)==4 and '/' in w[0] and w[1] in ('b','w'):sf=' '.join(w[:3])
  if line.startswith('move: '):break
 assert sf
 return dict(state(sf),sfen=sf)
try:
 cards=[dict(id=r['id'],target=r['target'],gap=r['gap'],ply=len(r['moves'])+1,before=snap(r['moves']),after=snap(r['moves']+[r['target']])) for r in selected]
 states=[]
 for n in range(31,len(cont['moves'])+1):
  s=snap(cont['moves'][:n]);label='分岐前'
  if n>31:
   m=cont['moves'][n-1];piece=labels[m[0]] if m[1]=='*' else next(z['label'] for z in states[-1]['pieces'] if z['file']==int(m[0]) and z['rank']==ord(m[1])-96)
   label=('▲' if n%2 else '△')+m[2]+'一二三四五六七八九'[ord(m[3])-97]+piece+('打' if m[1]=='*' else '')+('成' if m.endswith('+') else '')
  states.append(dict(s,ply=n,label=label))
finally:e.close()
histories=[cont['moves']]
for filename in ['comparison.json','screened.json','rook-comparison.json']:
 for row in json.loads((p/filename).read_text()):
  for key in ['analysis','expanded','unrestricted']:
   if key in row:histories.extend(row['moves']+c['pv'] for c in row[key]['candidates'])
r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(m)+'\n' for m in histories),text=True,capture_output=True);assert r.returncode==0,r.stderr
(p/'legality.json').write_text(json.dumps(dict(validated_histories=len(histories),continuation_plies=len(cont['moves'])),indent=2))
old=Path('results/current-100-review/review.html').read_text();a=old.index('function svg(');svg=old[a:old.index('function show(',a)]
html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>７二金・８一飛・３二金の局面群</title><style>body{font-family:system-ui;max-width:1100px;margin:auto;padding:20px;background:#faf9f6}.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}svg{width:100%;max-width:480px}button,select{padding:10px;margin:5px}pre{white-space:pre-wrap}@media(max-width:650px){.grid{grid-template-columns:1fr}}</style><h1>７二金・８一飛・３二金の局面群</h1><p>登録候補は６局面。完全一致の定跡で、下側が先手・上側が後手です。評価差は後手視点、深さ18で比較した候補中の最高評価からの差です。</p><h2>今回の形からの短い指し継ぎ</h2><p>32手目７二金・33手目４六歩・34手目３二金を指定し、その後12手を深さ18・定跡OFFで探索。先手通常／後手新米長玉、1スレッド・Hash512MB。勝敗の検証ではありません。36手目５二玉、38手目３四歩からの角交換は今後の確認点です。</p><button onclick="show(n-1)">←１手</button><button onclick="show(n+1)">１手→</button><span id="ply"></span><div id="line"></div><h2>６つの登録候補</h2><select id="select" onchange="card(+this.value)"></select><p id="caption"></p><div class="grid"><section><h3>着手前</h3><div id="before"></div></section><section><h3>着手後</h3><div id="after"></div></section></div><script>const cards=CARDS;const states=STATES;let n=0;SVG
function show(i){n=Math.max(0,Math.min(states.length-1,i));const s=states[n];document.getElementById('ply').textContent=s.ply+'手目 '+s.label;document.getElementById('line').innerHTML=svg(s)}
const names=['端歩あり・７二金','実戦の形・７二金','４六歩への３二金','９六歩への３二金','４六歩への８一飛','２八玉への８一飛'];cards.forEach((c,i)=>{const o=document.createElement('option');o.value=i;o.textContent=names[i];document.getElementById('select').appendChild(o)});
function card(i){const c=cards[i];document.getElementById('caption').textContent=c.ply+'手目／比較候補の最高評価との差 '+c.gap+'点';document.getElementById('before').innerHTML=svg(c.before);document.getElementById('after').innerHTML=svg(c.after)}show(0);card(0);</script>'''
html=html.replace('CARDS',json.dumps(cards,ensure_ascii=False)).replace('STATES',json.dumps(states,ensure_ascii=False)).replace('SVG',svg)
(p/'review.html').write_text(html);(p/'viewer-check.js').write_text(html.split('<script>')[1].split('</script>')[0]);print('Validated histories:',len(histories))
