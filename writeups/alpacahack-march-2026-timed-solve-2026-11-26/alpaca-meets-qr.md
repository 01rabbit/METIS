# alpaca-meets-qr

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | alpaca-meets-qr |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:13 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/alpaca-meets-qr.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, qr, image |
| 問題URL | https://alpacahack.com/daily/challenges/alpaca-meets-qr |
| METIS run | `fecfb1368bb647b2830c9f7e01dea97f` |

## 概要

問題文は SECCON 14 の会場でアルパカのぬいぐるみが QR コードの紙を持っている写真1枚だけだった。写真の QR を OpenCV で読むと flag がそのまま得られた。

## 解析

配布ファイルはなく、問題ページの埋め込み JSON の description に JPEG 画像の URL がある。画像を取得して run に .metis-added/qr.jpeg として登録した。写真の中の QR コードは元の解像度のままで読み取れる大きさだった。

## 解法

alpaca-meets-qr-dec.py で cv2.QRCodeDetector().detectAndDecode を元画像に掛けると、flag 形式の文字列が返った。この値を候補ファイルに書き、サインイン済みブラウザで提出した。ワーカーの段階ではブラウザ拡張に alpacahack.com の権限がなく提出できなかったが、Daybreak が提出を引き取った。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [alpaca-meets-qr-dec.py](files/alpaca-meets/alpaca-meets-qr-dec.py)

## 学び・再利用できる手法

画像だけの問題では、まず写っているコード類（QR、バーコード）をそのまま読んでみる。

- **写真に写った QR コードを OpenCV で直接デコードする**（misc）: cv2.QRCodeDetector().detectAndDecode を元解像度の画像に掛ければ、斜めや背景込みの写真でも読めることが多い。
  - 適用条件: 問題文や配布物が写真・スクリーンショットで、QR などの二次元コードが写っている場合。

## 参考

- https://alpacahack.com/daily/challenges/alpaca-meets-qr

## METISの記録

- 期間: 2026-11-26 17:02 JST 〜 2026-11-26 17:13 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, read_only_artifact_analysis ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:13 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 385,204 | `73a6fa5403610f313b63d2ef812dd90c8eaa60bee7fe75d67990c31c7383d5ed` |
| .metis-added/qr.jpeg | 99,554 | `4220805d45bfe33fa6e27517879d11c14cb840a225756afea751dceccc00f71d` |

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
