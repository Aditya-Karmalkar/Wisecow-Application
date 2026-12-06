#!/usr/bin/env bash
# Adapted from the Wisecow project by Rahul Nyrah, under Apache-2.0.

set -uo pipefail

SRVPORT="${SRVPORT:-4499}"
RSPFILE=""
RSPDIR=""

cleanup() {
    if [[ -n "$RSPFILE" ]]; then
        rm -f -- "$RSPFILE"
    fi
    if [[ -n "$RSPDIR" ]]; then
        rmdir -- "$RSPDIR" 2>/dev/null || true
    fi
}

handle_request() {
    local request_line=""
    local header=""
    local cow=""
    local escaped_cow=""
    local body=""
    local content_length=""

    IFS= read -r request_line || return 0
    while IFS= read -r header; do
        [[ "$header" == $'\r' || -z "$header" ]] && break
    done

    cow="$(fortune | cowsay)"
    escaped_cow="$(printf '%s' "$cow" | sed \
        -e 's/&/\&amp;/g' \
        -e 's/</\&lt;/g' \
        -e 's/>/\&gt;/g')"
    body="<pre>${escaped_cow}</pre>"
    content_length="$(printf '%s' "$body" | wc -c | tr -d '[:space:]')"

    {
        printf 'HTTP/1.1 200 OK\r\n'
        printf 'Content-Type: text/html; charset=utf-8\r\n'
        printf 'Content-Length: %s\r\n' "$content_length"
        printf 'Connection: close\r\n\r\n'
        printf '%s' "$body"
    } > "$RSPFILE"
}

main() {
    if [[ ! "$SRVPORT" =~ ^[0-9]+$ ]] || (( SRVPORT < 1 || SRVPORT > 65535 )); then
        echo "SRVPORT must be a valid TCP port." >&2
        return 2
    fi

    for command_name in fortune cowsay nc mkfifo; do
        if ! command -v "$command_name" >/dev/null 2>&1; then
            echo "Required command not found: $command_name" >&2
            return 1
        fi
    done

    RSPDIR="$(mktemp -d "${TMPDIR:-/tmp}/wisecow.XXXXXX")" || return 1
    RSPFILE="$RSPDIR/response"
    mkfifo "$RSPFILE" || return 1
    trap cleanup EXIT
    trap 'exit 0' INT TERM

    echo "Wisecow is listening on port ${SRVPORT}."
    while true; do
        # The FIFO lets netcat send the generated response back on the same socket.
        cat "$RSPFILE" | nc -lN "$SRVPORT" | handle_request || true
        sleep 0.1
    done
}

main "$@"
