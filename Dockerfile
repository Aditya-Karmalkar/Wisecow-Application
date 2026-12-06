FROM debian:bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive
ENV PATH="/usr/games:${PATH}"
ENV SRVPORT=4499

RUN apt-get update \
    && apt-get install --yes --no-install-recommends \
        bash \
        cowsay \
        fortune-mod \
        netcat-openbsd \
        passwd \
        sed \
        coreutils \
    && groupadd --gid 10001 wisecow \
    && useradd --uid 10001 --gid wisecow --home-dir /home/wisecow \
        --create-home --shell /usr/sbin/nologin wisecow \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY --chown=10001:10001 wisecow/wisecow.sh /usr/local/bin/wisecow.sh
RUN chmod 0555 /usr/local/bin/wisecow.sh

USER 10001:10001
EXPOSE 4499
STOPSIGNAL SIGTERM

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD nc -z -w 2 127.0.0.1 4499 || exit 1

ENTRYPOINT ["/usr/local/bin/wisecow.sh"]
