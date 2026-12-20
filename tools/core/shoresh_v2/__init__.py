"""Shoresh v2: Directional Aegean-CV scribal-convention probabilistic engine.

Pure Python standard library only; supports Linear A (`LA`) and Cretan Hieroglyphic (`CH`).

Attribution: di Mino
"""
from .engine import CandidateHit, FamilyEvaluation, ResultV2, SemanticEvaluation, ShoreshV2
from .lexicon import (
    DEFAULT_CV_INDEX,
    FAMILIES,
    STRATA,
    CompiledFamilySpace,
    IndexStaleError,
    build_cv_index,
    load_cv_spaces,
    load_live_spaces,
    stale_cv_inputs,
)
from .nulls import (
    PositionalModel,
    build_positional_model,
    empirical_p_ge,
    generate_null_g,
    generate_null_t,
    generate_null_v,
    grid_resolution_floor,
    kober_cluster_permutation_p,
    randomized_p_ge,
)
from .scribal import (
    PROV_ABJAD,
    PROV_ATTESTED,
    PROV_RECONSTRUCTED,
    SourceUnit,
    forward_align_log_prob,
    morphological_realizations,
    tokenize_source_form,
    viterbi_align_trace,
)
from .signs import (
    GoldSetViolationError,
    SignAtom,
    SignReading,
    UnmappedSignError,
    build_gold_guard,
    canonicalize_word,
    parse_sign,
    parse_word,
)

__all__ = [
    "DEFAULT_CV_INDEX",
    "FAMILIES",
    "PROV_ABJAD",
    "PROV_ATTESTED",
    "PROV_RECONSTRUCTED",
    "STRATA",
    "CandidateHit",
    "CompiledFamilySpace",
    "FamilyEvaluation",
    "GoldSetViolationError",
    "IndexStaleError",
    "PositionalModel",
    "ResultV2",
    "SemanticEvaluation",
    "ShoreshV2",
    "SignAtom",
    "SignReading",
    "SourceUnit",
    "UnmappedSignError",
    "build_cv_index",
    "build_gold_guard",
    "build_positional_model",
    "canonicalize_word",
    "empirical_p_ge",
    "forward_align_log_prob",
    "generate_null_g",
    "generate_null_t",
    "generate_null_v",
    "grid_resolution_floor",
    "kober_cluster_permutation_p",
    "load_cv_spaces",
    "load_live_spaces",
    "morphological_realizations",
    "parse_sign",
    "parse_word",
    "randomized_p_ge",
    "stale_cv_inputs",
    "tokenize_source_form",
    "viterbi_align_trace",
]
