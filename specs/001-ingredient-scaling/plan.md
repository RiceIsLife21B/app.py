# Implementation Plan

Work locally from the current GitHub main in an isolated feature worktree. Keep the recipe data unchanged. Use the exact rendered batch's pre-rounding numeric quantities as the source. Add a recipe-local Streamlit adjustment form and temporary state; validate before modifying state and clear on existing batch/navigation callbacks. Expose neither internal diagnostics nor persistent activity logs.

Verify using Streamlit AppTest with seeded local authentication: all Spicy Mayo amounts, its 20 L preset, Pickled Daikon overrides, invalid input, reset/navigation, and a nonnumeric amount. Run existing unit tests and diff checks. Do not commit or publish before approval.
