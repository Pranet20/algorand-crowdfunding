"""Compile the local demonstration contract. No wallet or network access."""
from pathlib import Path

from pyteal import (
    App, Approve, Assert, Bytes, Cond, Global, Gtxn, Int, Mode, OnComplete,
    Seq, Txn, TxnType, compileTeal,
)


def approval_program():
    total = Bytes("total_funds")
    create = Seq(
        Assert(Global.group_size() == Int(1)),
        App.globalPut(total, Int(0)),
        Approve(),
    )
    # The payment and call succeed or fail together. An app call has no payment amount.
    payment = Gtxn[0]
    contribute = Seq(
        Assert(Global.group_size() == Int(2)),
        Assert(Txn.group_index() == Int(1)),
        Assert(payment.type_enum() == TxnType.Payment),
        Assert(payment.sender() == Txn.sender()),
        Assert(payment.receiver() == Global.current_application_address()),
        Assert(payment.amount() > Int(0)),
        Assert(payment.close_remainder_to() == Global.zero_address()),
        Assert(payment.rekey_to() == Global.zero_address()),
        App.globalPut(total, App.globalGet(total) + payment.amount()),
        Approve(),
    )
    return Seq(
        Assert(Txn.rekey_to() == Global.zero_address()),
        Assert(Txn.on_completion() == OnComplete.NoOp),
        Cond(
            [Txn.application_id() == Int(0), create],
            [Txn.application_id() != Int(0), contribute],
        ),
    )


def clear_state_program():
    return Approve()


def compile_programs():
    for filename, program in (("approval.teal", approval_program), ("clear.teal", clear_state_program)):
        yield filename, compileTeal(program(), Mode.Application, version=6)


if __name__ == "__main__":
    for name, source in compile_programs():
        Path(__file__).with_name(name).write_text(source, encoding="utf-8")
