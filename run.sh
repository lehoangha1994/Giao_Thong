#!/usr/bin/env sh
# Traffic AI - file chạy chung cho Linux/macOS (tác giả: LÊ HOÀNG HÀ).
# Dùng: ./run.sh            -> menu
#       ./run.sh check|test|api|video|evaluate|ui|setup --force
# Lần đầu tự tạo .venv và cài thư viện trong requirements.txt.
set -e
cd "$(dirname "$0")"

if [ ! -x .venv/bin/python ]; then
    PY=""
    for cand in python3.13 python3.12 python3 python; do
        if command -v "$cand" >/dev/null 2>&1 && \
           "$cand" -c 'import sys; sys.exit(0 if sys.hexversion >= 0x30C0000 else 1)' 2>/dev/null; then
            PY="$cand"
            break
        fi
    done
    if [ -z "$PY" ]; then
        echo "[LỖI] Không tìm thấy Python 3.12 trở lên." >&2
        exit 1
    fi
    echo "Đang tạo môi trường ảo .venv bằng $PY ..."
    "$PY" -m venv .venv
fi

.venv/bin/python run.py setup
exec .venv/bin/python run.py "$@"
