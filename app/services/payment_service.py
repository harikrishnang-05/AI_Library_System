def process_payment(user_id, transaction_id, amount):
    payment = Payment(
        user_id=user_id,
        transaction_id=transaction_id,
        amount=amount,
        payment_status="SUCCESS"
    )
    db.session.add(payment)
    db.session.commit()

    return payment