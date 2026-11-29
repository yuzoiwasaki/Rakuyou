import json,re,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.paired_selfplay import UsiEngine
p=Path('results/black-plan-priority')
code=Path('results/early-silver68-review/prepare.py').read_text();exec(code[code.index('labels='):code.index('arms=[];')])
out=p/'king39-73-review';out.mkdir(exist_ok=True)
variants=[(p/'king39-73.json','３九玉の手順を73手目まで続行','11手目２六飛・25手目３九玉を指定した既存の49手目までの続き。その後24手はすべて自由探索。51５八金は６七銀を支え、62手目６七銀に63手目同金と取り返す受けに働きました。71手目に玉は４八へ移っています。',{25})]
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
for file in [p/'compare51.json']:
 if file.name in ('manifest.json','states.json','legality.json'):continue
 row=json.loads(file.read_text());rows=row if isinstance(row,list) else [row]
 for row in rows:
  if not isinstance(row,dict) or 'moves' not in row:continue
  histories.append(row['moves'])
  if 'analysis' in row:
   cs=row['analysis']['candidates'];assert all(c['depth']==18 and c['score_type']=='cp' and 'bound' not in c.get('raw','') for c in cs)
   histories.extend(row['moves']+c['pv'] for c in cs)
  for r in row.get('records',[]):
   for key in ('analysis','comparison'):
    if r.get(key):histories.extend(row['moves'][:r['ply']-1]+c['pv'] for c in r[key]['candidates'])
r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(m)+'\n' for m in histories),text=True,capture_output=True);assert r.returncode==0,r.stderr
(out/'legality.json').write_text(json.dumps(dict(validated_histories=len(histories)),indent=2)+'\n')
old=Path('results/current-100-review/review.html').read_text();a=old.index('function svg(');svg=old[a:old.index('function show(',a)]
html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>３九玉から交換後の指し回し：73手目まで</title><style>body{font-family:system-ui;max-width:950px;margin:auto;padding:20px;background:#faf9f6}svg{width:100%;max-width:540px}button,select{padding:10px;margin:5px}p{line-height:1.7}.specified{color:#984e00}</style><h1>３九玉から交換後の指し回し：73手目まで</h1><p>先手が新米長玉、後手が通常版。main138368a、深さ18・定跡OFF・1スレッド・Hash512MB。指定手以外は自由探索。定跡変更なし。短い構想検証で、勝率や交換の強制を示すものではありません。</p><p>51手目の比較（先手視点・深さ18）：５八金−215／４六歩−337／２六飛−529／４八金−727／５九金−753。今回は低い配置を固定するより、５八金で６七銀を支える意味がありそうです。73手目着手前の探索評価は−9。これは終局結果や棋力向上の証拠ではありません。</p><select id="select" onchange="choose(+this.value)"></select><p id="note"></p><button onclick="show(0)">分岐前</button><button onclick="show(n-1)">←１手</button><button onclick="show(n+1)">１手→</button><button onclick="show(99)">最後</button><button onclick="show(27)">51手目５八金</button><button onclick="show(35)">60手目前</button><button onclick="show(39)">63手目同金</button><button onclick="show(47)">71手目４八玉</button><h2 id="ply"></h2><p class="specified" id="specified"></p><div id="board"></div><p id="moves"></p><script>const games=DATA;let selected=0,n=0;SVG
games.forEach((g,i)=>{const o=document.createElement('option');o.value=i;o.textContent=g.title;document.getElementById('select').appendChild(o)});
function choose(i){selected=i;show(0)}function show(i){const g=games[selected];n=Math.max(0,Math.min(g.states.length-1,i));const s=g.states[n];document.getElementById('note').textContent=g.note;document.getElementById('ply').textContent=s.ply+'手目 '+s.label;document.getElementById('specified').textContent=s.specified?'構想を試すために指定した手です':'';document.getElementById('board').innerHTML=svg(s);document.getElementById('moves').textContent=g.states.slice(1,n+1).map(x=>x.ply+' '+x.label+(x.specified?'［指定］':'')).join(' → ')}show(0);</script>'''
html=html.replace('DATA',json.dumps(games,ensure_ascii=False)).replace('SVG',svg);(out/'review.html').write_text(html);(out/'viewer-check.js').write_text(html.split('<script>')[1].split('</script>')[0]);(out/'states.json').write_text(json.dumps(games,ensure_ascii=False)+'\n');print('Validated histories',len(histories))
