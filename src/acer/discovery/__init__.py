"""Causal discovery: tests an expert DAG against data and proposes edits for people to decide.

- ``overlap``: the default. causal-learn FCI over sites that record different fields.
- ``pc``, ``multisite``: per-site PC with consensus, for sites that record every field.
- ``crosscheck``: exploratory GES, NOTEARS and DirectLiNGAM.
- ``iod``: which links overlapping sites can decide at all.
"""
