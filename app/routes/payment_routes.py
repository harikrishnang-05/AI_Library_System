from flask import Blueprint, request, jsonify
from app.models.payment import Payment
from app.models.transaction import Transaction
from app.extensions import db
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

payment_bp = Blueprint("payment_api", __name__, url_prefix="/api/payment")


#  PROCESS PAYMENT
@payment_bp.route("/pay/<int:transaction_id>", methods=["POST"])
@jwt_required()
def process_payment(transaction_id):
    user_id = int(get_jwt_identity())

    transaction = Transaction.query.get(transaction_id)

    if not transaction:
        return jsonify({"error": "Transaction not found"}), 404

    # SECURITY CHECK
    if transaction.user_id != user_id:
        return jsonify({"error": "Unauthorized"}), 403

    # Already paid
    existing_payment = Payment.query.filter_by(transaction_id=transaction_id).first()
    if existing_payment:
        return jsonify({"error": "Payment already done"}), 400

    #  Dummy amount 
    amount = 50

    payment = Payment(
        user_id=user_id,
        transaction_id=transaction_id,
        amount=amount,
        payment_status="SUCCESS",
        payment_date=datetime.utcnow()
    )

    db.session.add(payment)
    db.session.commit()

    return jsonify({
        "message": "Payment successful",
        "transaction_id": transaction_id
    }), 200


#  GET USER PAYMENTS
@payment_bp.route("/my-payments", methods=["GET"])
@jwt_required()
def my_payments():
    user_id = int(get_jwt_identity())

    payments = Payment.query.filter_by(user_id=user_id).all()

    return jsonify([
        {
            "id": p.id,
            "transaction_id": p.transaction_id,
            "amount": p.amount,
            "status": p.payment_status,
            "date": p.payment_date
        } for p in payments
    ])