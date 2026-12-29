import base64
import json
from unittest.mock import Mock

import pytest

from fraud_detection.generators.transaction_generator import TransactionGenerator
from fraud_detection.infrastructure.aws.kinesis_consumer import parse_kinesis_records
from fraud_detection.infrastructure.aws.kinesis_producer import KinesisProducer
from fraud_detection.infrastructure.aws.s3_repository import AwsIntegrationError


def test_producer_output_is_readable_by_consumer() -> None:
    transaction = TransactionGenerator(seed=42).generate(1)[0]
    client = Mock()
    client.put_record.return_value = {"SequenceNumber": "7"}

    assert KinesisProducer(client, "transactions").publish(transaction) == "7"

    sent = client.put_record.call_args.kwargs
    assert sent["StreamName"] == "transactions"
    assert sent["PartitionKey"] == transaction.customer_id
    event = {"Records": [{"kinesis": {"data": base64.b64encode(sent["Data"]).decode()}}]}
    assert [item.to_dict() for item in parse_kinesis_records(event)] == [transaction.to_dict()]


def test_consumer_rejects_incomplete_payload() -> None:
    data = base64.b64encode(json.dumps({"transaction_id": "x"}).encode()).decode()
    with pytest.raises(ValueError):
        list(parse_kinesis_records({"Records": [{"kinesis": {"data": data}}]}))


def test_producer_wraps_client_failure() -> None:
    client = Mock()
    client.put_record.side_effect = RuntimeError("network")
    with pytest.raises(AwsIntegrationError):
        KinesisProducer(client, "transactions").publish(TransactionGenerator(seed=1).generate(1)[0])
