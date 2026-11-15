"""Cấu hình pytest dùng chung, giúp import package dự án từ thư mục gốc."""

import sys
import os

# Đảm bảo thư mục gốc dự án nằm trong PYTHONPATH
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

