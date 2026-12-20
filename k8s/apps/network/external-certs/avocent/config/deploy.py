import base64
import hashlib
import http.client
import json
import os
from pathlib import Path
import socket
import ssl
import time

HOST = os.environ["ACS_HOST"]
ADDRESS = os.environ["ACS_ADDRESS"]


def connect(bootstrap=False):
    context = ssl._create_unverified_context() if bootstrap else ssl.create_default_context()
    conn = http.client.HTTPSConnection(HOST, timeout=20, context=context)
    raw = socket.create_connection((ADDRESS, 443), timeout=20)
    try:
        conn.sock = context.wrap_socket(raw, server_hostname=HOST)
    except ssl.SSLCertVerificationError:
        raw.close()
        if bootstrap or not os.getenv("ACS_BOOTSTRAP_SHA256"):
            raise
        return connect(bootstrap=True)
    fingerprint = hashlib.sha256(conn.sock.getpeercert(binary_form=True)).hexdigest()
    if bootstrap and fingerprint != os.environ["ACS_BOOTSTRAP_SHA256"]:
        conn.close()
        raise RuntimeError("Unexpected Avocent bootstrap certificate")
    return conn, fingerprint


def served():
    conn, fingerprint = connect()
    conn.close()
    return fingerprint


def post(action, payload=None):
    user = Path("/credentials/username").read_bytes()
    password = Path("/credentials/password").read_bytes()
    auth = base64.b64encode(user + b":" + password).decode()
    conn, _ = connect()
    try:
        conn.request("POST", "/api/v1/system/certificate/" + action,
                     json.dumps(payload) if payload else None,
                     {"Content-Type": "application/json", "Authorization": "Basic " + auth})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Avocent {action} returned HTTP {response.status}")
        if action == "upload" and json.load(response).get("status") != "certificate upload successful":
            raise RuntimeError("Avocent did not confirm upload")
    finally:
        conn.close()


def main():
    cert, key = Path("/tls/tls.crt"), Path("/tls/tls.key")
    ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER).load_cert_chain(cert, key)
    info = ssl._ssl._test_decode_cert(str(cert))
    if ("DNS", HOST) not in info["subjectAltName"]:
        raise RuntimeError("Certificate does not cover the console hostname")
    if not ssl.cert_time_to_seconds(info["notBefore"]) <= time.time() < ssl.cert_time_to_seconds(info["notAfter"]):
        raise RuntimeError("Certificate outside validity period")
    leaf = cert.read_text().split("-----END CERTIFICATE-----", 1)[0] + "-----END CERTIFICATE-----"
    desired = hashlib.sha256(ssl.PEM_cert_to_DER_cert(leaf)).hexdigest()
    if served() == desired:
        print("Avocent already serves the desired certificate", desired)
        return

    bundle = cert.read_bytes().rstrip() + b"\n" + key.read_bytes()
    post("upload", {"data": base64.b64encode(bundle).decode()})
    try:
        post("apply")
    except (OSError, http.client.RemoteDisconnected):
        # The HTTPS restart may interrupt the response.
        pass
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:
        time.sleep(3)
        try:
            if served() == desired:
                print("Verified Avocent certificate", desired)
                return
        except (OSError, RuntimeError):
            continue
    raise RuntimeError("Avocent did not start serving the desired certificate")


if __name__ == "__main__":
    main()
