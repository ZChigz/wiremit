import os
from decimal import Decimal, InvalidOperation

from flask import Flask, jsonify, request
from sqlalchemy import text
from sqlalchemy.engine import URL

from app.models import db, Customer, Recipient, Transfer
from app.fees import calculate_fee

#  Helper fucntion for responses
def transfer_to_dict(transfer):
    return {
        "id": transfer.id,
        "customerId": transfer.customer_id,
        "recipientId": transfer.recipient_id,
        "amount": float(transfer.amount),
        "fee": float(transfer.fee),
        "total": float(transfer.total),
        "status": transfer.status,
        "createdAt": transfer.created_at.isoformat()
    }

def create_app(test_config=None):
    app = Flask(__name__)

    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL") or URL.create(
        "postgresql",
        username=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "wiremit_db"),
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    @app.get("/health")
    def health():
        try:
            db.session.execute(text("SELECT 1"))
            return jsonify({"status": "ok"}), 200
        except Exception:
            return jsonify({"status": "error"}), 500

    @app.post("/transfers")
    def create_transfer():
        data = request.get_json(silent=True)

        if not data:
            return jsonify({
                "error": "Request body must be valid JSON"
            }), 400

        customer_id = data.get("customerId")
        recipient_id = data.get("recipientId")
        amount = data.get("amount")

        if customer_id is None:
            return jsonify({
                "error": "customerId is required"
            }), 400

        if recipient_id is None:
            return jsonify({
                "error": "recipientId is required"
            }), 400

        if amount is None:
            return jsonify({
                "error": "amount is required"
            }), 400

        try:
            amount = Decimal(str(amount))
        except (InvalidOperation, ValueError, TypeError):
            return jsonify({"error": "amount must be a valid number"}), 400

        if not amount.is_finite():
            return jsonify({"error": "amount must be a finite number"}), 400

        if amount < Decimal("10.00") or amount > Decimal("1000.00"):
            return jsonify({
                "error": "amount must be between 10.00 and 1000.00"
            }), 400

        # Checking is customer exists
        customer = db.session.get(Customer, customer_id)
        if customer is None:
            return jsonify({
                "error": "Customer with id does not exist"
            }), 400

        # Find recipient
        recipient = db.session.get(Recipient, recipient_id)
        if recipient is None:
            return jsonify({
                "error": "Recipient does not exist"
            }), 400

        if recipient.customer_id != customer_id:
            return jsonify({
                "error": "Recipient does not belong to the customer"
            }), 400


        # Calculate fee
        fee = calculate_fee(amount)
        total = amount + fee


        # Create transfer
        transfer = Transfer(
            customer_id = customer.id,
            recipient_id = recipient.id,
            amount = amount,
            fee = fee,
            total = total,
            status = "PENDING"
        )

        db.session.add(transfer)
        db.session.commit()
        return jsonify(transfer_to_dict(transfer)), 201
    
    # Get transfer by ID
    @app.get("/transfers/<int:transfer_id>")
    def get_transfer(transfer_id):
        transfer = db.session.get(Transfer, transfer_id)

        if transfer is None:
            return jsonify({
                "error": "Transfer not found"
            }), 404

        return jsonify(transfer_to_dict(transfer)), 200

    #  CAncel Tramnsfer
    @app.patch("/transfers/<int:transfer_id>/cancel")
    def cancel_transfer(transfer_id):
        transfer = db.session.get(Transfer, transfer_id)

        if transfer is None:
            return jsonify({
                "error": "Transfer not found"
            }), 404

        if transfer.status != "PENDING":
            return jsonify({
                "error": "Only PENDING transfers can be cancelled"
            }), 409

        transfer.status = "CANCELLED"

        db.session.commit()

        return jsonify(transfer_to_dict(transfer)), 200
    
    #  Get customer transfers
    @app.get("/customers/<int:customer_id>/transfers")
    def get_customer_transfers(customer_id):
        customer = db.session.get(Customer, customer_id)

        if customer is None:
            return jsonify({
                "error": "Customer not found"
            }), 404

        status = request.args.get("status")

        query = Transfer.query.filter_by(
            customer_id=customer_id
        )

        if status:
            query = query.filter_by(status=status.upper())

        transfers = query.order_by(
            Transfer.created_at.desc()
        ).all()

        return jsonify([
            transfer_to_dict(transfer)
            for transfer in transfers
        ]), 200
    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)