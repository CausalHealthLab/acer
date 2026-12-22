"""ACER: Agentic Engine for Causal Research.

A stage-gated workflow for causal discovery and causal inference across healthcare
datasets, for researchers working with an AI agent. The order is fixed: data
pre-processing (stages 01-04), causal discovery to agree a DAG (05-06), then causal
inference structured by that DAG (07-10).

Start with the guidance shipped in the package:

    acer guide show AGENTS.md                  # rules for an AI agent
    acer guide show docs/causal_workflow.md    # how discovery and inference fit together
    acer guide show docs/reference.md          # commands, settings, files, Python functions
    acer guide copy .                          # copy it all into your project

In Python, use ``acer.guidance.read("AGENTS.md")``.
"""

__version__ = "0.4.3"
