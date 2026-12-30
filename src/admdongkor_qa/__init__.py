"""Reusable QA checks for admdongkor administrative boundary datasets."""

from admdongkor_qa.checks import (
    check_attribute_consistency,
    find_gaps,
    find_overlapping_pairs,
    summarize_layer,
)

__all__ = [
    "check_attribute_consistency",
    "find_gaps",
    "find_overlapping_pairs",
    "summarize_layer",
]
