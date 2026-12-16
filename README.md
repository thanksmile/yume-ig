# 夜の夢レジ インスタ自動投稿（night.omise_portal）

`queue/` に入れた投稿を、毎日 13時ごろ（日本時間）に Instagram へ自動で出します。
よくなかった投稿は、インスタのアプリで消すだけで大丈夫です（ここに記録が残るので、二度は出ません）。

## しくみ

| 場所 | 何をするか |
| --- | --- |
| `queue/日付_名前/` | 1本分の投稿。`post.json`（日付・時間・文）と画像か動画 |
| `.github/workflows/post.yml` | 毎日動いて、その日の投稿を出す |
| `.github/workflows/refresh.yml` | 毎月1日と15日に、合言葉（IG_TOKEN）の期限をのばす |
| `state/posted.json` | 出した投稿の記録（自動で書かれる） |
| `generator/` | 投稿の画像・動画を作る道具（Claude が使う） |

## 合言葉の決まり

- 合言葉（IG_TOKEN・GH_PAT）は、GitHub の Settings → Secrets にだけ入れる。
- ファイル・チャット・コミットには書かない。

## 毎月の投稿づくり（Claude がやる）

毎月20日ごろ、次の月の12本（週3本・月水金の13時）を作って `queue/` に足す。

1. `generator/spec.py` の `POSTS` を、次の月の中身に書きかえる（形は今のままでよい）。
2. `generator/captions_YYYY-MM.py` を作る（`CAPTIONS` と `DATES`）。
3. `cd generator && npm i && python3 render.py` → `generator/out/` に出る（render.py の BASE を generator のフォルダにする）。
4. 画像を見て、文字がはみ出していないか確かめる。
5. `python3 generator/build_queue.py generator/out generator/captions_YYYY-MM.py`
6. `python3 tools/publish.py --dry --date <1本目の日>` で並びを確かめて、コミットして push。

### 投稿で守る決まり（ホームページと同じ）

- 本物のお店の名前・ロゴ・キャストの顔は出さない。画面の写真は `generator/src/` のデモの画面だけ。
- 県の名前と業種を組み合わせない。地名のハッシュタグも付けない。
- 「売上が上がります」「即日」「すぐに」とは書かない。お試しは「無料」と書かず「合わなければ0円」。
- ほかの会社の名前や、ほかと比べる言い方は書かない。
- 料金は「月額9,800円から」「機能を足しても月額はそのまま」「まずは1か月お試し」だけ。ほかの数字は書かない。
- ハッシュタグは8つまで。
- 中身は、閉店後の作業・計算ミス・バック・給与・レジ締め・ボトル・お試しの流れなど、オーナーの困りごと。
- インサイトの数字をもらえたら、よく見られた中身に寄せる。

## 手で動かす時

GitHub の Actions →「インスタに出す」→ Run workflow。日付を入れると、その日の分を出します。
