# 🔐 Advanced Cryptography & Security Flask App

A comprehensive Python web application built with Flask that demonstrates core cybersecurity concepts. This project implements secure cookies via HMAC, RSA digital signatures with PSS padding, and simulates advanced cryptographic vulnerabilities (Key Substitution Attacks) against textbook RSA.

## 🚀 Features & Project Structure

This application is divided into three main functional modules:

### 1. 🍪 Part A: Secure Cookies (HMAC)
Demonstrates the creation and verification of secure, tamper-proof session cookies using **HMAC-SHA256**.
* **Key Functions:**
    * Generates a secure cookie payload containing username, role, and expiration time.
    * Creates a digital signature (MAC tag) to ensure data integrity.
    * Verifies the MAC tag to detect tampering and prevents unauthorized role escalation.

### 2. ✍️ Part B: RSA Digital Signatures
A practical implementation of Public-Key Cryptography using **RSA-2048** with **PSS padding**.
* **Key Functions:**
    * Generates a secure RSA key pair.
    * Signs custom file content or messages using the private key and SHA-256.
    * Verifies the authenticity of the data using the public key, detecting any unauthorized modifications.

### 3. 🛑 Bonus: Key Substitution Attacks
An educational simulation of advanced vulnerabilities in *Textbook RSA* (RSA without proper padding).
* **Key Functions:**
    * Demonstrates the **Key Substitution Attack (KSA)**, showing how an attacker can forge a public key to validate an existing signature.
    * Demonstrates the **Message Key Substitution Attack (MKSA)**, illustrating how an old signature can be repurposed to validate a completely fake message.
    * Highlights the critical necessity of PSS padding and Certificate Authorities (CAs) in real-world implementations.

## 🛠️ API Endpoints

The backend exposes several RESTful endpoints to interact with the cryptographic functions:

* **Part A (Cookies):**
    * `POST /api/login`: Generates secure cookies.
    * `POST /api/verify-cookie`: Validates a given cookie payload and MAC.
    * `POST /api/tamper-cookie`: Simulates a tampering attempt and tests the verification logic.
* **Part B (Signatures):**
    * `POST /api/generate-keys`: Generates the RSA key pair.
    * `POST /api/sign-file`: Signs provided data.
    * `POST /api/verify-file`: Verifies the signature against the provided data.
* **Bonus (Attacks):**
    * `POST /api/bonus-attacks`: Runs the KSA and MKSA simulations and returns the mathematical results.

## ⚙️ Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/yourusername/crypto-flask-app.git](https://github.com/yourusername/crypto-flask-app.git)
    cd crypto-flask-app
    ```

2.  **Install dependencies:**
    Ensure you have Python 3 installed. It is recommended to use a virtual environment.
    ```bash
    pip install flask cryptography
    ```

3.  **Run the application:**
    ```bash
    python app.py
    ```
    The server will start on `http://127.0.0.1:5000`.

## 🛡️ Security Disclaimer
This project is intended strictly for **educational and demonstration purposes**. 
* The `SECRET_KEY` in `app.py` is hardcoded for demonstration; in a production environment, this must be securely managed via environment variables.
* The Bonus section intentionally utilizes vulnerable *Textbook RSA* mathematics to demonstrate attack vectors. The primary implementations in Parts A and B utilize industry-standard secure practices.
