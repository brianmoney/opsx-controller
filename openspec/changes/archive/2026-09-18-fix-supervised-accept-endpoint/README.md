# fix-supervised-accept-endpoint

The operator endpoint never exposed an `accept` verb, so `opsx-plan accept` on a registered job called a verb the broker refused; this change adds the missing handler and records its acceptance receipts durably.
