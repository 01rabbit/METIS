# 急患搬送ルート（OSINT / 20 点）

> 公式解答例と照合（2026-11-30）: この問題は解答例 p.145–159 を採用した。UserA は IV を LCG から作ると誤記し、UserB は表記の揺れを総当たりした。解答例はメモの表記規則で値を 1 つに決める。解答例は [official/](../official/README.md) にある。

- 解答者: Daybreak
- flag: `⟦answer:writeups/mod-u25-2026/21-medevac-route/writeup.md#1⟧`
- 問題文: statement.md / 配布物: files/ / 当方の成果物: analysis/（ある場合）

## 解き方
1. route_crypt.py: 64bit LCG（A=6364136223846793005, C=1442695040888963407）で BASE, HOSPITAL, ROUTE, PHOTO, RELAY, TIMESTAMP を順に mix → 32 バイト鍵 → AES-CBC（先頭 16 バイトが IV）。
2. route_map.png の付箋「鍵メモ」: R8 防衛白書コラム／コラム内の画像／処理実行時刻／2 地点を結ぶ一般国道の名前（高速道路は改修工事で通行止め）／2 地点の名前／中継地（島）の名前／表記は白書本文・道路の正式名称で統一。
3. 令和8年版防衛白書「＜VOICE＞東京都島しょ地域からの緊急患者搬送」（https://www.mod.go.jp/j/press/wp/wp2026/html/nc025000.html）。WebFetch は 403 で拒否されたため Chrome で読んだ。
   - 画像: ../image/photo030145.jpg → PHOTO = `photo030145`（拡張子なし）
   - BASE = `厚木基地`、HOSPITAL = `東京都立広尾病院`、RELAY = `硫黄島`
   - ROUTE = `一般国道246号`（厚木基地 → 広尾病院。東名が通行止めの想定）
4. cron.log は暗号化の前日分まで、毎日 03:00〜03:05 JST に実行 → 2026-11-15 02:55〜03:10 を総当たり。
5. 候補（基地名 3 × 病院名 3 × 道路名 7 × 中継地 5 × 900 秒）で PKCS#7 と可読性で判定 → TIMESTAMP 1794679263（03:01:03 JST）で
   `medevac_training_log_decrypted_ok: ⟦answer:writeups/mod-u25-2026/21-medevac-route/writeup.md#1⟧`

## 提出
- ⟦answer:writeups/mod-u25-2026/21-medevac-route/writeup.md#1⟧ → correct（10:15）
