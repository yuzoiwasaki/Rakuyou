import json,re,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.paired_selfplay import UsiEngine
p=Path('results/black-hineri-pawn74')
def save_display(name,moves):
 (p/(name+'.json')).write_text(json.dumps(dict(moves=moves))+'\n')
save_display('reference',json.load(open('results/black-plan-priority/king39-extended.json'))['moves'][:31])
save_display('prepared',json.load(open(p/'hineri-plan.json'))['moves'][:26])
x=json.load(open(p/'compare27.json'));pv=next(c['pv'] for c in x['analysis']['candidates'] if c['pv'][0]=='3f8f');save_display('rook86-rejected',x['moves']+pv[:2])
x=json.load(open(p/'ishida-defended.json'));r=x['records'][-1];pv=next(c['pv'] for c in r['comparison']['candidates'] if c['pv'][0]=='3f7f');save_display('rook76-rejected',x['moves'][:32]+pv[:2])
x=next(x for x in json.load(open(p/'comparison.json')) if x['name']=='after-bishop15');save_display('bishop15-line',x['moves']+x['analysis']['candidates'][0]['pv'][:2])
code=Path('results/early-silver68-review/prepare.py').read_text();exec(code[code.index('labels='):code.index('arms=[];')])
variants=[('reference','以前よかった低い構えと８六飛','以前の参考棋譜。８筋を交換済みで、25３九玉・29９七角・31８六飛。後手の７筋の歩は７三に残っています。',11),('prepared','今回も低い構えまで組む','今回の７四歩型。11２六飛・12３二銀を基準とし、13３八銀・15３六飛・17３九玉・23９六歩・25９七角を指定。相手は14手目以降自由探索。後手８五歩・７四歩が残ります。',11),('rook86-rejected','同じ８六飛は歩に取られる','27８六飛を試した不採用例。△８六歩で飛車を取られます。比較では８六飛−2486、７六歩−216。末尾の応手は比較PV。',23),('rook76-rejected','７六飛も準備が必要','27７六歩・29７五歩を試すと、後手は端を攻め、31８八角に32歩×75。ここで33７六飛を強行すると△歩×76で飛車を取られる不採用例。末尾の応手は比較PV。',23),('bishop15-line','参考：早い３六歩への１五角','別の右玉の局面。21３六歩に22１五角の王手を仮定した比較PV。23３七桂で受け、24４二角。１五角は後手の比較候補内で低評価でした。',21)]
e=UsiEngine(Path('results/main-black-20261201-one/runtime/bin/match'),True,False,1,64,None,0)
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
   states.append(dict(s,ply=n,label=label,specified=n in {'reference':[],'prepared':[11,12,13,15,17,23,25],'rook86-rejected':[23,25,27],'rook76-rejected':[23,25,27,29,33],'bishop15-line':[21,22]}[name]))
  games.append(dict(title=title,note=note,states=states));histories.append(moves)
finally:e.close()
for name in ['rook36','low-plan','hineri-plan','ishida-plan','ishida-continued','ishida-defended']:
 g=json.loads((p/(name+'.json')).read_text());histories.append(g['moves'])
 for r in g['records']:
  for a in [r['analysis'],r.get('comparison')]:
   if a:
    assert all(c['depth']==18 for c in a['candidates'])
    histories.extend(g['moves'][:r['ply']-1]+c['pv'] for c in a['candidates'])
for row in json.loads((p/'comparison.json').read_text())+[json.loads((p/'compare27.json').read_text())]:
 cs=row['analysis']['candidates'];assert all(c['depth']==18 and c['score_type']=='cp' and 'bound' not in c.get('raw','') for c in cs);histories.extend(row['moves']+c['pv'] for c in cs)
r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(m)+'\n' for m in histories),text=True,capture_output=True);assert r.returncode==0,r.stderr
(p/'legality.json').write_text(json.dumps(dict(validated_histories=len(histories)),indent=2)+'\n')
old=Path('results/current-100-review/review.html').read_text();a=old.index('function svg(');svg=old[a:old.index('function show(',a)]
html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>以前のひねり飛車と今回の７四歩型</title><style>body{font-family:system-ui;max-width:1000px;margin:auto;padding:20px;background:#faf9f6}svg{width:100%;max-width:540px}button,select{padding:10px;margin:5px}p{line-height:1.7}</style><h1>以前のひねり飛車と今回の７四歩型</h1><p>先手新米長玉／後手通常、mainc82e321（以前の参考棋譜はmain138368a）、深さ18・定跡OFF・1スレッド・Hash512MB。候補は明記した手を指定して検証。失敗例は採用していません。定跡変更なし。</p><p>以前の形に近づける検証です。今回も３九玉・３八銀・４九金・７八金の配置は作れますが、後手の８五歩・７四歩で飛車の回り込みが阻まれます。単なる歩損を問題にした結論ではなく、飛車を取られる具体的な利きの違いです。定跡・評価・探索処理は変更していません。</p><select id="select" onchange="choose(+this.value)"></select><p id="note"></p><button onclick="show(0)">分岐前</button><button onclick="show(n-1)">←１手</button><button onclick="show(n+1)">１手→</button><button onclick="show(99)">最後</button><h2 id="ply"></h2><p id="specified"></p><div id="board"></div><p id="moves"></p><script>const games=DATA;let selected=0,n=0;SVG
games.forEach((g,i)=>{const o=document.createElement('option');o.value=i;o.textContent=g.title;document.getElementById('select').appendChild(o)});
function choose(i){selected=i;show(0)}function show(i){const g=games[selected];n=Math.max(0,Math.min(g.states.length-1,i));const s=g.states[n];document.getElementById('note').textContent=g.note;document.getElementById('ply').textContent=s.ply+'手目 '+s.label;document.getElementById('specified').textContent=s.specified?'比較のために指定した手です':'';document.getElementById('board').innerHTML=svg(s);document.getElementById('moves').textContent=g.states.slice(1,n+1).map(x=>x.ply+' '+x.label).join(' → ')}show(0);</script>'''
html=html.replace('DATA',json.dumps(games,ensure_ascii=False)).replace('SVG',svg);(p/'review.html').write_text(html);(p/'viewer-check.js').write_text(html.split('<script>')[1].split('</script>')[0]);(p/'states.json').write_text(json.dumps(games,ensure_ascii=False)+'\n');print('Validated histories',len(histories))
