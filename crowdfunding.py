from pyteal import *

def approval_program():
    total_key = Bytes("total_funds")

    on_create = Seq(
        App.globalPut(total_key, Int(0)),
        Approve()
    )

    contribute = Seq(
        App.globalPut(
            total_key,
            App.globalGet(total_key) + Txn.amount()
        ),
        Approve()
    )

    return Cond(
        [Txn.application_id() == Int(0), on_create],
        [Txn.on_completion() == OnComplete.NoOp, contribute]
    )

def clear_state_program():
    return Approve()

if __name__ == "__main__":
    with open("approval.teal", "w") as f:
        f.write(compileTeal(approval_program(), Mode.Application, version=6))

    with open("clear.teal", "w") as f:
        f.write(compileTeal(clear_state_program(), Mode.Application, version=6))
