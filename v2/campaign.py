"""LocalNet-only AVM 8 experiment. Creator sponsors box storage separately."""
import pyteal as pt


def pay(amount):
    return pt.Seq(
        pt.InnerTxnBuilder.Begin(),
        pt.InnerTxnBuilder.SetFields({
            pt.TxnField.type_enum: pt.TxnType.Payment,
            pt.TxnField.receiver: pt.Txn.sender(),
            pt.TxnField.amount: amount,
            pt.TxnField.fee: pt.Int(0),
        }),
        pt.InnerTxnBuilder.Submit(),
    )


def program():
    app, tx, g = pt.App, pt.Txn, pt.Global
    goal, deadline, total, paid = map(pt.Bytes, ("goal", "deadline", "total", "paid"))
    zero, one = pt.Int(0), pt.Int(1)
    args = tx.application_args
    sender = tx.sender()
    amount = pt.ScratchVar(pt.TealType.uint64)
    previous = app.box_get(sender)
    claim = app.box_get(sender)
    payment = pt.Gtxn[0]
    create = pt.Seq(
        pt.Assert(g.group_size() == one, args.length() == pt.Int(2)),
        pt.Assert(pt.Len(args[0]) == pt.Int(8), pt.Len(args[1]) == pt.Int(8)),
        pt.Assert(pt.Btoi(args[0]) > zero, pt.Btoi(args[1]) > g.round()),
        app.globalPut(goal, pt.Btoi(args[0])),
        app.globalPut(deadline, pt.Btoi(args[1])),
        app.globalPut(total, zero),
        app.globalPut(paid, zero),
        pt.Approve(),
    )
    contribute = pt.Seq(
        pt.Assert(g.round() < app.globalGet(deadline), g.group_size() == pt.Int(2), tx.group_index() == one),
        pt.Assert(payment.type_enum() == pt.TxnType.Payment, payment.sender() == sender,
                  payment.receiver() == g.current_application_address(), payment.amount() > zero,
                  payment.close_remainder_to() == g.zero_address(), payment.rekey_to() == g.zero_address()),
        previous,
        amount.store(payment.amount() + pt.If(previous.hasValue(), pt.Btoi(previous.value()), zero)),
        app.box_put(sender, pt.Itob(amount.load())),
        app.globalPut(total, app.globalGet(total) + payment.amount()),
        # Donations must stay fully available after minimum balance changes.
        pt.Assert(pt.Balance(g.current_application_address()) >=
                  pt.MinBalance(g.current_application_address()) + app.globalGet(total)),
        pt.Approve(),
    )
    withdraw = pt.Seq(
        pt.Assert(sender == g.creator_address(), app.globalGet(total) >= app.globalGet(goal)),
        app.globalPut(paid, one),
        pay(app.globalGet(total)),
        pt.Approve(),
    )
    refund = pt.Seq(
        pt.Assert(app.globalGet(total) < app.globalGet(goal)),
        claim,
        pt.Assert(claim.hasValue()),
        amount.store(pt.Btoi(claim.value())),
        pt.Assert(app.box_delete(sender)),
        app.globalPut(total, app.globalGet(total) - amount.load()),
        pay(amount.load()),
        pt.Approve(),
    )
    return pt.Seq(
        pt.Assert(tx.rekey_to() == g.zero_address(), tx.on_completion() == pt.OnComplete.NoOp),
        pt.If(tx.application_id() == zero).Then(create),
        pt.Assert(args.length() == one, app.globalGet(paid) == zero),
        pt.If(args[0] == pt.Bytes("contribute")).Then(contribute),
        pt.Assert(g.group_size() == one, g.round() >= app.globalGet(deadline)),
        pt.Cond([args[0] == pt.Bytes("withdraw"), withdraw], [args[0] == pt.Bytes("refund"), refund]),
    )


def compile_campaign():
    return pt.compileTeal(program(), pt.Mode.Application, version=8)


if __name__ == "__main__":
    print(compile_campaign())
