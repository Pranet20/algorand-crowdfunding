# Algorand crowdfunding · contribution accounting

A PyTeal example that tracks contributions in microAlgos using one global
integer, `total_funds`. The approval and clear programs target AVM version 6.

**Local demonstration only.** There is no payout or refund path. Funds sent
to the application cannot be withdrawn through this contract. Use disposable
LocalNet balances only. Do not send real funds or use this as a live fundraiser.

## Compile and check

```sh
python -m pip install -r requirements.txt
python crowdfunding.py
python -m unittest -v
```

Creation uses one standalone NoOp application creation transaction. A contribution
requires one atomic group in this order.

1. Pay a positive amount to the application's account.
2. Call the application with NoOp from the same sender.

The contract verifies group position, transaction type, receiver, sender and
amount, and rejects rekeying and closing payments. A direct transfer without
the app call will not update the counter. The counter is independent of the
account balance. The tests check compiled instructions and artifact consistency.
They do not execute transactions on an Algorand node.
