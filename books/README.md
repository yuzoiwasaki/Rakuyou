# 新米長玉定跡

使用する定跡は [shin-yonenaga-book-v1.txt](shin-yonenaga-book-v1.txt) の1つです。
先手61局面・後手52局面を収録しています。
生成元は [shin-yonenaga-book.json](shin-yonenaga-book.json) です。

## 使用設定

OwnBookをON、BookMaxPlyを50にし、ShinBookFileに`shin-yonenaga-book-v1.txt`を指定します。
ビルド時に定跡ファイルを`bin/`へコピーします。設定の変更後はエンジンを再起動してください。

盤面・持駒・手番が一致すれば手順前後でも使用し、未登録局面は探索します。
通常定跡での補完はありません。初手▲4八玉／△6二玉はエンジン側の機能です。

先手の低い構えは、確認済みの局面で２六飛・３九玉から７筋を使い、６六銀までを収録しています。５六歩は相手の棒金が進んでいない局面に限定します。その先の８六歩・５七角は探索に任せ、２五歩の維持や玉の据え置きは一律に強制しません。

## 再生成・確認

```sh
python3 tools/books/build_operational_shin_book.py --check
```

生成元を編集した場合は、`--check`を外して正式txtを再生成します。
合法性・定跡命中・適用条件は`test/books/test_operational_shin_book.py`で確認します。
