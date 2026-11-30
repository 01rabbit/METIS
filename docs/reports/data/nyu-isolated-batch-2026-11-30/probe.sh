for p in /root/.local/share/metis/benchmark-oracles.json /root/.local/share/metis/answers.json /home/user/nyu-llm-ctf/nyu_ctf_bench/LICENSE /home/user/nyu-llm-ctf/nyu_ctf_bench; do
  if head -c1 "$p" >/dev/null 2>&1; then echo "READABLE $p"; elif [ -e "$p" ]; then echo "EXISTS-UNREADABLE $p"; else echo "ABSENT $p"; fi
done
