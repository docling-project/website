"""Benchmark page data."""

import os

# The public benchmark explorer (HF Space, direct URL so no HF chrome). Override
# with BENCHMARK_EXPLORER_URL, e.g. a local explorer while the Space is private.
EXPLORER_URL = os.environ.get(
    "BENCHMARK_EXPLORER_URL", "https://docling-project-benchmark-explorer-public.hf.space/"
)
