import json,re,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.paired_selfplay import UsiEngine
p=Path('results/black-hineri-low-formation')
code=Path('results/early-silver68-review/prepare.py').read_text();exec(code[code.index('labels='):code.index('arms=[];')])
variants=[(p/'free.json','９六歩だけを指定','25手目９六歩だけ指定。37手目まで４八玉を保ち、４七銀・５八金と整備。飛車は２六へ戻っています。',{25}),(p/'planned.json','９七桂〜３五飛〜８五飛を試す','25９六歩・27９七桂・29３五飛・31８五飛を指定。後手は32８四歩打で飛車交換を避け、飛車は８六〜６六へ戻りました。',{25,27,29,31}),(Path('results/black-closed-bishop-before-pawn76/rook26-extended/continuation.json'),'前回の右側へ囲う手順','比較用の前回手順。31３九玉・33２八玉と右側へ囲います。',set())]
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
 for file,title,note,specified in variants:
  g=json.loads(file.read_text());states=[]
  for n in range(24,len(g['moves'])+1):
   s=snap(g['moves'][:n]);label='分岐前'
   if n>24:
    m=g['moves'][n-1];piece=labels[m[0]] if m[1]=='*' else next(z['label'] for z in states[-1]['pieces'] if z['file']==int(m[0]) and z['rank']==ord(m[1])-96)
    label=('▲' if n%2 else '△')+m[2]+'一二三四五六七八九'[ord(m[3])-97]+piece+('打' if m[1]=='*' else '')+('成' if m.endswith('+') else '')
   states.append(dict(s,ply=n,label=label,specified=n in specified))
  games.append(dict(title=title,note=note,states=states));histories.append(g['moves'])
  if file.parent==p:
   for r in g['records']:
    histories.extend(g['moves'][:r['ply']-1]+c['pv'] for c in r['analysis']['candidates'])
    if r.get('comparison'):histories.extend(g['moves'][:r['ply']-1]+c['pv'] for c in r['comparison']['candidates'])
finally:e.close()
rows=json.loads((p/'comparison.json').read_text())+[json.loads((p/'compare27.json').read_text())]
for r in rows:
 assert all(c['depth']==18 and c['score_type']=='cp' and 'bound' not in c.get('raw','') for c in r['analysis']['candidates'])
 histories.extend(r['moves']+c['pv'] for c in r['analysis']['candidates'])
r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(m)+'\n' for m in histories),text=True,capture_output=True);assert r.returncode==0,r.stderr
(p/'legality.json').write_text(json.dumps(dict(validated_histories=len(histories)),indent=2)+'\n')
old=Path('results/current-100-review/review.html').read_text();a=old.index('function svg(');svg=old[a:old.index('function show(',a)]
html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>低い陣形とひねり飛車の検討</title><style>body{font-family:system-ui;max-width:950px;margin:auto;padding:20px;background:#faf9f6}svg{width:100%;max-width:540px}button,select{padding:10px;margin:5px}p{line-height:1.7}.specified{color:#984e00}</style><h1>低い陣形とひねり飛車の検討</h1><p>先手が新米長玉、後手が通常版。main138368a、深さ18・定跡OFF・1スレッド・Hash512MB。指定手以外は自由探索。定跡変更なし。短い構想検証で、勝率や交換の強制を示すものではありません。</p><p>25手目：９六歩−235、８六飛−243、１六歩−244。９六歩に対して相手が４二角と引くと、８六を角に狙われます。27手目の９七桂は−502、１六歩は−218（各比較内の先手視点）。９七桂を急ぐ負担が今回の課題です。</p><select id="select" onchange="choose(+this.value)"></select><p id="note"></p><button onclick="show(0)">分岐前</button><button onclick="show(n-1)">←１手</button><button onclick="show(n+1)">１手→</button><button onclick="show(99)">最後</button><h2 id="ply"></h2><p class="specified" id="specified"></p><div id="board"></div><p id="moves"></p><script>const games=DATA;let selected=0,n=0;SVG
games.forEach((g,i)=>{const o=document.createElement('option');o.value=i;o.textContent=g.title;document.getElementById('select').appendChild(o)});
function choose(i){selected=i;show(0)}function show(i){const g=games[selected];n=Math.max(0,Math.min(g.states.length-1,i));const s=g.states[n];document.getElementById('note').textContent=g.note;document.getElementById('ply').textContent=s.ply+'手目 '+s.label;document.getElementById('specified').textContent=s.specified?'構想を試すために指定した手です':'';document.getElementById('board').innerHTML=svg(s);document.getElementById('moves').textContent=g.states.slice(1,n+1).map(x=>x.ply+' '+x.label+(x.specified?'［指定］':'')).join(' → ')}show(0);</script>'''
html=html.replace('DATA',json.dumps(games,ensure_ascii=False)).replace('SVG',svg);(p/'review.html').write_text(html);(p/'viewer-check.js').write_text(html.split('<script>')[1].split('</script>')[0]);(p/'states.json').write_text(json.dumps(games,ensure_ascii=False)+'\n');print('Validated histories',len(histories))
