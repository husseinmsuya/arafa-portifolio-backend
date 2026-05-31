import os
import resend
from flask import Flask, request, jsonify
from flask_cors import CORS


app = Flask(__name__)

# CORS — allow your Vercel frontend
origins_env = os.getenv("ALLOWED_ORIGINS", "*")
allow_origins = [o.strip() for o in origins_env.split(",")] if origins_env != "*" else ["*"]
CORS(app, origins=allow_origins, methods=["GET", "POST", "OPTIONS"], allow_headers=["*"])


@app.get("/")
def root():
    return jsonify({"ok": True, "service": "arafa-portfolio-backend"})


@app.get("/health")
def health():
    return jsonify({"status": "healthy"})


@app.post("/api/contact")
def contact():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    # Basic validation
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    subject = data.get("subject", "").strip()
    message = data.get("message", "").strip()

    if not name or len(name) > 100:
        return jsonify({"error": "Invalid name"}), 422
    if not email:
        return jsonify({"error": "Invalid email"}), 422
    if not subject or len(subject) > 150:
        return jsonify({"error": "Invalid subject"}), 422
    if not message or len(message) > 2000:
        return jsonify({"error": "Invalid message"}), 422

    resend_api_key = os.getenv("RESEND_API_KEY")
    mail_to = os.getenv("MAIL_TO", "dadiarafa28@gmail.com")
    mail_from = os.getenv("MAIL_FROM", "onboarding@resend.dev")

    # If Resend not configured, accept but log only
    if not resend_api_key:
        print(f"[contact] (no Resend API key configured) from={email} subject={subject}")
        return jsonify({"ok": True, "delivered": False, "message": "Received (email not configured)."})

    resend.api_key = resend_api_key

    body_html = f"""
    <h2>New Contact Form Submission</h2>
    <p><strong>Name:</strong> {name}</p>
    <p><strong>Email:</strong> <a href="mailto:{email}">{email}</a></p>
    <p><strong>Subject:</strong> {subject}</p>
    <hr/>
    <p><strong>Message:</strong></p>
    <p>{message.replace(chr(10), '<br/>')}</p>
    """

    try:
        resend.Emails.send({
            "from": mail_from,
            "to": [mail_to],
            "reply_to": email,
            "subject": f"[Portfolio] {subject}",
            "html": body_html,
        })
    except Exception as e:
        print(f"[contact] Resend error: {e}")
        return jsonify({"error": "Failed to send email"}), 500

    return jsonify({"ok": True, "delivered": True})


if __name__ == "__main__":
    app.run(debug=True)