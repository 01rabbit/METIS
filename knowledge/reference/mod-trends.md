# 防衛省サイバーコンテストの出題傾向（2023〜2026）

## 前提
- 2026-02 の大会は運営が VLC セキュリティアリーナで、11/29 の U-25 と同じ。いちばん参考になる。2025 は AGEST、2024 まではバルク。
- 過去の大会に OSINT という分野はない。OSINT に近い問題が 2023 と 2024 に1問ずつあるだけ。U-25 では OSINT が2問出る予定。
- 2026 大会の VLC の癖:
  - ソースコードを配らないブラックボックス型が多い。
  - 自作フィルタの回避が多い（`..//`、IP の10進表記、`&#09;`）。
  - 日本語のタイトルから攻撃名を連想させる（例:「越境パス」→ パストラバーサル）。
  - 全体に易しめで、早解き勝負になる。上位は AI エージェントで自動化していた。

## Web
- SQLi:
  - SQLite で `sqlite_master` → テーブル → UNION（2026、CAPTCHA 付き）。
  - ORDER BY 句への注入（2025）。
- パストラバーサル:
  - `../` が弾かれ、`..//` で通る（2026）。
  - コメントアウトされた API を、Content-Type を直して叩く（2025）。
- SSRF: localhost のブラックリストを、10進表記 `2130706433` で回避する（2026）。
- XSS（管理者 bot が巡回する）:
  - `<script>` は弾かれる。`<audio>` などのイベントか `java&#09;script:` で回避する（2026）。
  - 外部の受信先が必要になる可能性がある → 早めに参加者に確認する。
- パラメータ改ざん: hidden の admin=1、回答数の書き換え、Base64 JSON へのキーの追加（2025）。
- その他:
  - 2024: localStorage、GraphQL の introspection、JWT の HS256 鍵を rockyou で割る、全角記号の正規化による XSS。
  - 2023: JWT の alg:none、robots.txt、HTML コメント。
  - Tor の onion とクライアント認証（2026、難問）。

## Pwn
- gets や strcpy の BOF で隣の変数を書き換える（0xdeadbeef、0x6d646f77 をリトルエンディアンで送る）。毎年出る。
- 自前のカナリア値（0xc0ffee11）を保ったまま、リターンアドレスを win 関数に向ける（2026）。
- フォーマット文字列でスタック上の乱数を読み、10進で答える（2023、2026）。
- ヒープ: オーバーフローでコマンド文字列を書き換え、隠しメニューで実行させる（2026）。UAF（2025）。
- Shellshock（CVE-2014-6271/7169）（2023、2025）。

## Forensics
- NTFS: ADS、削除ファイル、USN ジャーナルによるリネーム追跡（2024）。ゴミ箱、USB のシリアル番号（2023）。
- メモリダンプ: 環境変数の Base58、コマンド履歴にある 7z のパスワード（2024）。
- 2026:
  - 入れ子の SquashFS。
  - PDF 内の JavaScript（8進配列で難読化）。
  - SQLite 内の Base64（まず strings）。
  - ext4 内のランサムウェアの XOR 鍵（Ghidra で特定）。
  - バイナリに埋め込まれた PNG を切り出して zsteg で LSB を見る。本物は1枚だけで、残りはダミー。
- アクセスログからセッション ID（Base64 の「時刻,ID,名前」）を偽造する（2025）。

## Network
- FTP の総当たりから、成功（230 応答）したパスワードを探す。
- TCP ストリームから ZIP を取り出す。
- 分割された pcap を結合（mergecap）し、HTTP JSON の Base64 画像を復元する。
- ポートスキャンの pcap からオープンポートを列挙する。偽装された送信元を ICMP の MAC アドレスから特定する（2025）。
- DNS トンネリング: dns.qry.name のサブドメインを連結する。小文字だけなら Base32（2026）。DoH や PTR（2024）。
- ICMP のペイロードの隠しチャネル: 変化したバイトだけを拾う（2026）。
- WPA2 のキャプチャ: rockyou で割り、airdecap-ng で復号し、その先の ChaCha20 を解く（2026）。
- メールの Received ヘッダから n 番目のサーバの IP を答える。数える方向に注意し、回答は3回まで（2025）。
- HTTP の Range ヘッダから CVE-2011-3192 を特定し、CVSS v2 を答える（2025）。SNMP のコミュニティ名（2023）。

## Crypto
- エンコードの多段重ね:
  - EXIF の Base64 → ROT13（`synt{}`）（2026）。
  - URL → HTML 実体参照 → Base64 → hex の順で解き、断片を逆順に並べる（2025）。
- 古典暗号: Vigenère + Playfair（2026）、ROT13 と Vigenère（2023）。
- RSA 256bit は FactorDB で素因数分解する。LCG のシードの全探索。AES-CBC の IV=0（2024）。
- ECC の小さな離散対数を総当たりする（2025、2026 の例題）。
- 数独の盤面の MD5 を AES の鍵にする。ML-DSA の nonce 再利用（2026）。

## Programming
- 素数、ロジスティック写像、LFSR の周期、XML の名前空間付き抽出、画像の逆変換。
- 規則性に気づけば一瞬で解ける型（パスカルの三角形の mod 3、2026）。
- TCP のバイナリプロトコル（4バイト LE の長さ + コマンド）を socket と struct で話す（2026）。
- ライフゲームの逆算を Z3 で解く（2026）。VBA マクロや難読化 JS を読む（2025）。

## Misc / Trivia
- QR コードの分割、回転、反転の復元。BMP のパレット操作（2024、2025）。
- RFC ネタ: HTCPCP（BREW、418）、CoAP の電球の点滅をモールス信号として読む（2026）。
- nc で流れるアスキーアートの差分から文字を拾う（2026）。
- 用語知識（Rijndael、CVE-1999-0001、MFA の3要素、EDR）。

## OSINT（近い問題）
- 2023: 画像検索で高松城を特定する。答えは城名ではなく、写っている櫓の名前（艮櫓）をヘボン式で答える。月見櫓と取り違えやすい。
- 2024: 巨大な画像を元画像と比べ、追加されたバーコードを読む。

## flag の形式と回答の癖
- 基本は `flag{...}`。中身は問題ごとの指定に従う（n桁の数字、IP アドレス、カンマ区切り、0埋めなしの数値）。
- 例外: `FLAG{}`（2024）、`FLAG(...)`（2026 CoAP）、特殊形式 `⟦answer:knowledge/reference/mod-trends.md#1⟧`（2024）。
- おとり:
  - `flog{}` を表示するデコイ（2024）。
  - パストラバーサルで得た旧フラグ（2026）。
  - 埋め込み PNG の大半がダミー（2026）。
- ヒントは減点制。上位はヒント減点の差で順位が分かれた。回答回数の制限がある問題もある。VirusTotal などへのアップロードは禁止（2025 規約）。

## 主要な writeup
- 2026: https://zenn.dev/waki285/articles/2026-modctf-writeup 、https://zenn.dev/snomata/articles/d0a8e664051278 、https://zenn.dev/snomata/articles/89463f01fa05fc 、https://qiita.com/Taraoo/items/663ed066bffbf662e4d7 、https://hackmd.io/@neji-san/silent 、https://futakura.com/blog/post/mod-cyber-contest-2026-writeup
- 2025: https://nanimokangaeteinai.hateblo.jp/entry/2025/02/02/210029 、https://qiita.com/sa_hm490/items/5c63cb353b0497d773d0
- 2024: https://nanimokangaeteinai.hateblo.jp/entry/2024/02/25/210059 、https://qiita.com/oboboo/items/634a4841afaa7452675d
- 2023: https://qiita.com/kusano_k/items/4985775b1cfb87478479
