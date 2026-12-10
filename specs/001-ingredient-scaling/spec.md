# Feature Specification: Ingredient-based scaling

**Feature Branch**: `feature/ingredient-scaling`

**Created**: 2026-12-10

**Status**: Accepted for local implementation

**Input**: Adjust any measured ingredient and adapt the rest to the chosen batch ratios.

## User Scenarios & Testing

### P1: Scale a batch using available stock
Given a selected recipe batch, staff select a measured ingredient, enter an amount in its listed unit, and apply. The selected ingredient shows the entered quantity; all other measured quantities change by the same ratio. Choosing a different anchor still scales from the selected batch, without compounding display rounding. Test with Spicy Mayo from both 1× and 20 L.

### P2: Preserve preset-specific quantities
Given a preset with its own quantities, rescaling preserves those quantities' ratios. Test by halving the Daikon 4× preset and checking against that preset, not 1×.

### Edge cases
Blank, zero, negative, malformed, or non-finite inputs do not change the displayed batch. Zero or unmeasured ingredients cannot be anchors. Unmeasured amounts remain unchanged. Repeated ingredient names with separate entries are separately selectable.

## Requirements

- FR-001: Allow any positive, measured ingredient to be the anchor, in its existing unit, for every recipe.
- FR-002: Scale all measured ingredients proportionally from the selected batch, including hand-tuned presets, without changing recipes or estimated yield labels.
- FR-003: Keep changes temporary; offer reset to the selected batch and clear adjustment when changing recipe, batch, or signing out.
- FR-004: Show a validation message for invalid input and preserve the previous adjustment.

## Success Criteria

- SC-001: All six Spicy Mayo amounts are correct after doubling a measured ingredient from 1×; the 20 L option remains unchanged after reset.
- SC-002: A halved 4× Pickled Daikon batch uses half of every preset amount.
- SC-003: Invalid input leaves all shown amounts unchanged; a recipe switch leaves no ingredient adjustment active.

## Assumptions

Staff work in the recipe's existing units. Tiny fractional values follow the existing three-decimal quantity display. No shared or permanent edits are made.
