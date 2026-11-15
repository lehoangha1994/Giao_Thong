"""Công cụ đánh giá độc lập; không phụ thuộc model, FastAPI hoặc cơ sở dữ liệu."""

from evaluation.events import EventSample, evaluate_events

__all__ = ["EventSample", "evaluate_events"]
