"""Granite Docling V2 release links and homepage copy."""

PLAYGROUND_URL = "https://huggingface.co/spaces/ibm-granite/granite-docling-v2-playground"
MODEL_2B_URL = "https://huggingface.co/ibm-granite/granite-docling-v2-2b"
MODEL_500M_URL = "https://huggingface.co/ibm-granite/granite-docling-v2-500m"
REPORT_URL = "https://arxiv.org/abs/2611.37727"

RELEASE_DESCRIPTION = (
    "Two compact, open vision-language models that turn a page into structured "
    "DocLang — keeping its text, tables, formulas, pictures and reading order intact."
)

# Proposal C: the hero keeps Docling's pitch; the release is a callout beside
# the animated tour.
CALLOUT_BODY = (
    "Two compact, open vision-language models — 2B for accuracy, 500M for speed — "
    "that read a whole page in one pass and return the same DoclingDocument. "
    "Also runs with Transformers, vLLM and MLX."
)
