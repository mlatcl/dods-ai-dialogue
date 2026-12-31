"""The installed study can calculate document distances. No API calls."""

from __future__ import annotations

import pytest

distance = pytest.importorskip("vongole.functions.distance")


def test_documents_on_different_topics_are_apart():
    """Without POT the function returns zeros and a note, not an error."""
    result = distance.run_document_distance_analysis(
        embeddings=[[1.0, 0.0], [1.0, 0.0], [0.0, 1.0], [0.0, 1.0]],
        doc_ids=["a", "a", "b", "b"],
        responsibilities=[[1.0, 0.0], [1.0, 0.0], [0.0, 1.0], [0.0, 1.0]],
        n_perm=9,
    )
    assert "POT is required" not in str(result)
    # The order is that of the fields in 05_distance: P, topic_means, doc_mass,
    # doc_ids_kept, ground_cost, emd_matrix.
    emd_matrix = result[5]
    assert emd_matrix[0] == pytest.approx([0.0, 1.0])
    assert emd_matrix[1] == pytest.approx([1.0, 0.0])
