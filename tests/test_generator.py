import re

from fraud_detection.generators.transaction_generator import TransactionGenerator


def test_generator_is_deterministic_with_seed() -> None:
    first = [item.to_dict() for item in TransactionGenerator(seed=42).generate(10)]
    second = [item.to_dict() for item in TransactionGenerator(seed=42).generate(10)]
    assert first == second


def test_generator_masks_card_tokens() -> None:
    transaction = TransactionGenerator(seed=42).generate(1)[0]
    # Prefixo mascarado e um hash curto: nenhum número de cartão aparece.
    assert re.fullmatch(r"card_\*{4}_[0-9a-f]{10}", transaction.masked_card)
