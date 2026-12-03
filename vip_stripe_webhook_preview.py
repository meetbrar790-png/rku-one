"""Stripe test webhook verification adapter; no HTTP route or allocation.

The caller supplies the original raw request body and Stripe-Signature
header. The official Stripe SDK verifies signature and timestamp.
Only test-mode completed checkout events are accepted for further checks.
A verified event alone never authorizes allocation.
"""
def verify_test_webhook(raw_body, signature, signing_secret):
    if not isinstance(raw_body, bytes) or not raw_body:
        raise ValueError("Missing raw webhook body")
    if not isinstance(signature, str) or not signature:
        raise ValueError("Missing signature")
    if not isinstance(signing_secret, str) or not signing_secret.startswith("whsec_"):
        raise ValueError("Missing webhook configuration")
    import stripe
    event = stripe.Webhook.construct_event(raw_body, signature, signing_secret, tolerance=300)
    if event.get("livemode") is not False:
        raise ValueError("Only test events are permitted")
    if event.get("type") not in ("checkout.session.completed", "checkout.session.async_payment_succeeded"):
        return None
    session = event["data"]["object"]
    if session.get("livemode") is not False or session.get("object") != "checkout.session":
        raise ValueError("Invalid test checkout session")
    return {"event_id": event["id"], "session_id": session["id"]}
