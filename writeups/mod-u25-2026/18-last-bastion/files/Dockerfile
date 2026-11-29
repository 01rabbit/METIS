# ローカル練習用インスタンス(手元で PR-2100 保守マイコンを動かす)
# 本番サーバではなく、配布ファーム(練習用ダミー flag 入り)を動かすためのもの。
FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
        qemu-system-arm socat && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/relay
COPY fw.bin /opt/relay/fw.bin
COPY run_instance.sh /opt/relay/run_instance.sh
RUN chmod 0555 /opt/relay/run_instance.sh
EXPOSE 9000
CMD ["sh", "-c", "socat -T300 TCP-LISTEN:9000,reuseaddr,fork EXEC:/opt/relay/run_instance.sh"]
