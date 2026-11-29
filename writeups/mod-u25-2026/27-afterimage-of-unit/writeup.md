# 部隊の残像（Pwn / 20 点）

> 公式解答例と照合（2026-11-30）: この問題は解答例 p.243–258 を採用した。手順は解答例と一致するが、UserA の記録は配布物に無いソースを読んだと書いている（配布 zip は ts7_server・flag.txt・Dockerfile・README.md のみ）。解答例は [official/](../official/README.md) にある。

- 解答者: チームメイトが解答（手法未記録）
- flag: `（未記録）`
- 問題文: statement.md / 配布物: files/ / 当方の成果物: analysis/（ある場合）

http://pwn-04.ctfd.contest/。METIS の solver は配布物 record_dist.zip を run の scope 外として読めず停止（.metis-added の名前で export する必要があった）。
