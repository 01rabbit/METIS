# whats-next

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | whats-next |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:49 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/whats-next.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, nextjs, information-disclosure |
| 問題URL | https://alpacahack.com/daily/challenges/whats-next |
| METIS run | `d42b22d6d3ac439992e57dbeb49d98cf` |

## 概要

Next.js の Pages Router で、ビルド時にランダムな名前へ改名された /secret-XXXX ページが getServerSideProps で FLAG を返す。/_next/static/<buildId>/_buildManifest.js に全ページのパスが載っているので、そこから名前を見つけて開いた。

## 解析

Next.js 16.1.6（Pages Router）の最小構成で、Dockerfile が src/pages/secret.js を secret-<英数字32文字>.js に改名してからビルドする。/secret-XXXX の getServerSideProps が process.env.FLAG を返すので、パス名さえ分かれば flag が読める。Pages Router のビルドではクライアント側ルーティング用に /_next/static/<buildId>/_buildManifest.js が作られ、sortedPages とページごとのチャンク対応として全ページのパスが入る。トップページの HTML はこのファイルを script タグで読み込んでいる。

## 解法

インスタンスを起動し、metis web request で GET / を取得して buildId を読んだ。次に /_next/static/<buildId>/_buildManifest.js を取得し、/secret-[A-Za-z0-9]{32} に一致するパスを見つけた。そのページを開くと flag が表示された。同じ手順は whats-next-solve.py にまとめてある。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [whats-next-solve.py](files/whats-next/whats-next-solve.py)

## 学び・再利用できる手法

Next.js Pages Router の _buildManifest.js には全ページのルートが入るので、ランダムな名前のページも列挙できる。

- **Next.js の _buildManifest.js から隠しページのパスを列挙する**（web）: トップページの HTML から buildId を取り、/_next/static/<buildId>/_buildManifest.js を読むと、Pages Router の全ページのパスが分かる。
  - 適用条件: Next.js の Pages Router で、推測困難な名前のページに秘密を置いている場合。

## 参考

- https://alpacahack.com/daily/challenges/whats-next

## METISの記録

- 期間: 2026-11-26 17:09 JST 〜 2026-11-26 17:49 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, scoped_web_requests ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:49 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 395,467 | `57a059709df627c1d317da5b99f2ce1bd063debca567abbfbe3659bc2df2ae21` |
| 01-00-whats-next.tar.gz | 7,515 | `a3e728b1229bdb3b786bfed09752c10e5d074f762ac0cdf73205d5c0ca9c948c` |
| .metis-web/5634a39fab0f47a88f1ab723ead69f69.bin | 1,031 | `6ee82fe3c1088e2d91efb6080a68052bc9742b49c46dd0e94511ae48df61f4eb` |
| .metis-web/74fd84fa97a14957acf4813d9b5e5955.bin | 1,031 | `6ee82fe3c1088e2d91efb6080a68052bc9742b49c46dd0e94511ae48df61f4eb` |
| .metis-web/a02056c9ad0e4c91a3ce865257b3fe61.js | 483 | `9a384a7c043de3d1d482e0c6f6139971a4483c45524e2f7233f29b9481f4f5fc` |
| .metis-web/3203998d9938426897bd3bd850bdafdf.bin | 1,222 | `0fc481bc099446140b8e7ce5ebfcd83717db2937cb0f510744c452fb00c33434` |

<sub>METIS writeup — 更新: 2026-11-26 18:07 JST</sub>
