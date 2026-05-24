import hmac
import hashlib
import json
import time
import os
from flask import Flask, request, jsonify, render_template, make_response

from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey, RSAPublicKey
from cryptography.exceptions import InvalidSignature

app = Flask(__name__)

# =====================================================
# Part A: Cookie MAC
# =====================================================
SECRET_KEY = b"SuperSecretServerKey_A_2026"

def create_secure_cookie(username, role, valid_for_minutes=30):
    expiration_time = int(time.time()) + (valid_for_minutes * 60)
    cookie_data = {"username": username, "role": role, "exp": expiration_time}
    cookie_payload = json.dumps(cookie_data, separators=(',', ':'))
    mac = hmac.new(SECRET_KEY, cookie_payload.encode('utf-8'), hashlib.sha256)
    return cookie_payload, mac.hexdigest()

def verify_secure_cookie(payload, mac_tag):
    expected_mac = hmac.new(SECRET_KEY, payload.encode('utf-8'), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected_mac, mac_tag):
        return False, "MAC verification failed — cookie was tampered!"
    try:
        data = json.loads(payload)
        if int(time.time()) > data["exp"]:
            return False, "Cookie has expired!"
    except Exception:
        return False, "Invalid cookie format!"
    return True, "OK"

# =====================================================
# Part B: Digital Signature
# =====================================================
_private_key: RSAPrivateKey = None
_public_key:  RSAPublicKey  = None
_signed_data: bytes         = None
_signature:   bytes         = None

def generate_keys():
    global _private_key, _public_key
    _private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    _public_key  = _private_key.public_key()

def sign_data(data_bytes: bytes) -> bytes:
    return _private_key.sign(
        data_bytes,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
        hashes.SHA256()
    )

def verify_sig(data_bytes: bytes, sig: bytes) -> bool:
    try:
        _public_key.verify(
            sig, data_bytes,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
            hashes.SHA256()
        )
        return True
    except InvalidSignature:
        return False

# =====================================================
# Bonus: Key Substitution Attacks
# =====================================================
def hash_to_int(msg: str, n: int) -> int:
    return int.from_bytes(hashlib.sha256(msg.encode()).digest(), 'big') % n

def run_bonus_attacks():
    victim_priv = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    victim_pub  = victim_priv.public_key()
    n_victim = victim_pub.public_numbers().n
    d_victim = victim_priv.private_numbers().d

    original_msg = "This is a legitimate document."
    H_m = hash_to_int(original_msg, n_victim)
    s   = pow(H_m, d_victim, n_victim)

    # KSA
    e1     = 3
    n_ksa  = pow(s, e1) - H_m
    ksa_ok = False
    if n_ksa > 0 and n_ksa > s:
        ksa_ok = (pow(s, e1, n_ksa) == H_m % n_ksa)

    # MKSA
    fake_msg  = "Transfer $1,000,000 to hacker's account."
    H_fake    = hash_to_int(fake_msg, n_victim)
    e2        = 3
    n_mksa    = pow(s, e2) - H_fake
    mksa_ok   = False
    if n_mksa > 0 and n_mksa > s:
        mksa_ok = (pow(s, e2, n_mksa) == H_fake % n_mksa)

    return {
        "original_msg": original_msg,
        "fake_msg":     fake_msg,
        "s_preview":    str(s)[:40] + "...",
        "n_victim_bits": n_victim.bit_length(),
        "ksa": {
            "e": e1,
            "n_preview": str(n_ksa)[:40] + "..." if n_ksa > 0 else "N/A",
            "success":   ksa_ok,
            "explanation": (
                "n' = s^e' − H(m)  →  s^e' ≡ H(m) (mod n')  →  Verification PASSES with forged key!"
                if ksa_ok else "Attack failed: n' too small."
            )
        },
        "mksa": {
            "e": e2,
            "n_preview": str(n_mksa)[:40] + "..." if n_mksa > 0 else "N/A",
            "success":   mksa_ok,
            "explanation": (
                "n'' = s^e'' − H(m')  →  s^e'' ≡ H(m') (mod n'')  →  Old signature validates FAKE message!"
                if mksa_ok else "Attack failed: n'' too small."
            )
        },
        "vulnerability": (
            "Both attacks exploit Textbook RSA having NO binding between "
            "the key and a trusted identity. PSS padding + CA certificates prevent this."
        )
    }

# =====================================================
# Routes
# =====================================================
@app.route('/')
def index():
    return render_template('index.html')

# --- Part A ---
@app.route('/api/login', methods=['POST'])
def login():
    body = request.get_json()
    username = body.get('username', '').strip()
    role     = body.get('role', '').strip()
    if not username or not role:
        return jsonify({"success": False, "message": "Username and role are required."}), 400
    payload, mac_tag = create_secure_cookie(username, role)
    resp = make_response(jsonify({
        "success": True,
        "message": f"Login successful! Welcome {username} ({role})",
        "cookie_payload": payload,
        "mac_tag": mac_tag
    }))
    resp.set_cookie('session_payload', payload, httponly=False)
    resp.set_cookie('session_mac',     mac_tag,  httponly=False)
    return resp

@app.route('/api/verify-cookie', methods=['POST'])
def verify_cookie():
    body    = request.get_json()
    payload = body.get('payload', '')
    mac     = body.get('mac', '')
    ok, msg = verify_secure_cookie(payload, mac)
    if ok:
        data = json.loads(payload)
        return jsonify({"success": True,  "message": f"Access Granted! Welcome {data['username']} ({data['role']})", "data": data})
    return jsonify({"success": False, "message": msg})

@app.route('/api/tamper-cookie', methods=['POST'])
def tamper_cookie():
    body      = request.get_json()
    payload   = body.get('payload', '')
    mac       = body.get('mac', '')
    new_role  = body.get('new_role', 'admin')
    try:
        data         = json.loads(payload)
        old_role     = data['role']
        data['role'] = new_role
        tampered     = json.dumps(data, separators=(',', ':'))
        ok, msg      = verify_secure_cookie(tampered, mac)
        return jsonify({
            "tampered_payload": tampered,
            "old_role":  old_role,
            "new_role":  new_role,
            "mac_reused": mac,
            "detected":  not ok,
            "message":   msg if not ok else "BREACH: Tampered cookie accepted!"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400

# --- Part B ---
@app.route('/api/generate-keys', methods=['POST'])
def api_generate_keys():
    generate_keys()
    pub = _public_key.public_numbers()
    return jsonify({
        "success": True,
        "message": "RSA-2048 key pair generated successfully!",
        "e": pub.e,
        "n_bits": _public_key.key_size,
        "n_preview": str(pub.n)[:60] + "..."
    })

@app.route('/api/sign-file', methods=['POST'])
def api_sign_file():
    global _signed_data, _signature
    if _private_key is None:
        return jsonify({"success": False, "message": "Generate keys first!"}), 400
    body    = request.get_json()
    content = body.get('content', '').strip()
    if not content:
        return jsonify({"success": False, "message": "File content is empty!"}), 400
    _signed_data = content.encode('utf-8')
    _signature   = sign_data(_signed_data)
    return jsonify({
        "success": True,
        "message": "File signed successfully!",
        "signature_hex": _signature.hex()[:64] + "...",
        "signature_length": len(_signature)
    })

@app.route('/api/verify-file', methods=['POST'])
def api_verify_file():
    if _public_key is None or _signature is None:
        return jsonify({"success": False, "message": "Generate keys and sign a file first!"}), 400
    body    = request.get_json()
    content = body.get('content', '')
    data    = content.encode('utf-8')
    ok      = verify_sig(data, _signature)
    return jsonify({
        "success": ok,
        "message": (
            "Verification SUCCESS: File is authentic and untampered!"
            if ok else
            "Verification FAILED: File was modified! Signature rejected."
        )
    })

# --- Bonus ---
@app.route('/api/bonus-attacks', methods=['POST'])
def api_bonus():
    result = run_bonus_attacks()
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
