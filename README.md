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

## Version 2 campaign lab

Open [the standalone simulator](v2/index.html) locally in a browser. Start a campaign, switch contributors and advance to the deadline. Try both sides of the goal. This is an in-memory illustration with no wallet, fees or network calls. Reload to reset it.

The separate [AVM 8 experiment](v2/campaign.py) leaves the original contract unchanged. Compile it with `python -m v2.campaign`. It is unverified on-chain and for disposable LocalNet balances only.

- Creation takes two unsigned 8-byte big-endian arguments, a positive goal in microAlgos and a future deadline round. Use four global integers, no local state and the original clear program.
- The creator must separately sponsor the application minimum balance and box reserves. These funds have no recovery path. A contribution cannot consume that reserve.
- Before the deadline, group the payment and a NoOp call with argument `contribute`. Reference the box named by the sender's 32-byte public key. Repeated contributions accumulate.
- At or after the deadline, only the creator can call `withdraw` once if the goal was reached. Otherwise each contributor calls `refund` with their own box reference. Both settlement calls need pooled fees for one extra inner transaction.
- Before considering any wider use, exercise both paths on LocalNet including insufficient reserves, deadline boundaries, repeated claims and balance reconciliation. Compilation and the browser simulation do not execute AVM transactions.
