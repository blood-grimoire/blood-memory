#!/usr/bin/env python3
"""Independent cross-check for Blood Memory.

A second implementation in Python of the render. It runs the
Blood binary against the court's Blood Mock (the recorded Pulse
PRICE capture), against a denying policy, and through a tallying
proxy for the shape-refusal battery, so a refusal is proven by a
count that does not move. The live tier stands here, not in the
Blood binary: the Xahau testnet node's plain-HTTP port does not
answer from this machine and the house prohibits https in the
spell (pkg/tls is unaudited), so this script reads the Pulse
entries over HTTPS itself and compares them key for key with
the values the spell renders from the recorded capture.

Usage: python3 memory.py check
Every line must read AGREE.
"""

import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request

for _k in list(os.environ):
    if "proxy" in _k.lower():
        del os.environ[_k]
os.environ["NO_PROXY"] = "*"

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(HERE, "..", "blood-mock", "blood_mock")
SPELL = os.path.join(HERE, "blood_memory")
PORT = 8921
PROXY_PORT = 8931
NODE = "https://xahau-test.net/"
ACCOUNT = "rJDxdW4oex8KsgPbb3bBSd9XwYWGrCCAJR"
NAMESPACE = "DD3A53817945ECAFD78A2BA6EB90D4B3A71F57BEABBA0984C2E92A375C154451"
KEYS = {
    "PRICE": "0000000000000000000000000000000000000000000000000000005052494345",
    "LTIME": "0000000000000000000000000000000000000000000000000000004C54494D45",
    "UPDN": "000000000000000000000000000000000000000000000000000000005550444E",
}
UA = {"Content-Type": "application/json",
      "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}


class CountingProxy:
    """Counts every request it forwards to the Mock server."""

    def __init__(self, listen_port, target_port):
        self.count = 0
        self.lock = threading.Lock()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", listen_port))
        self.sock.listen(16)
        self.target_port = target_port
        self.thread = threading.Thread(target=self._serve, daemon=True)

    def start(self):
        self.thread.start()

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass

    def _serve(self):
        while True:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            threading.Thread(target=self._handle, args=(conn,),
                             daemon=True).start()

    @staticmethod
    def _read_message(conn):
        data = b""
        while b"\r\n\r\n" not in data:
            chunk = conn.recv(65536)
            if not chunk:
                return None
            data += chunk
        head, _, rest = data.partition(b"\r\n\r\n")
        length = 0
        for line in head.split(b"\r\n")[1:]:
            if line.lower().startswith(b"content-length:"):
                length = int(line.split(b":", 1)[1].strip())
        while len(rest) < length:
            chunk = conn.recv(65536)
            if not chunk:
                break
            rest += chunk
        return head + b"\r\n\r\n" + rest[:length]

    def _handle(self, conn):
        try:
            conn.settimeout(15)
            request = self._read_message(conn)
            if request is None:
                return
            with self.lock:
                self.count += 1
            with socket.create_connection(("127.0.0.1", self.target_port),
                                          timeout=15) as up:
                up.sendall(request)
                response = self._read_message(up)
            if response is not None:
                conn.sendall(response)
        except OSError:
            pass
        finally:
            try:
                conn.close()
            except OSError:
                pass


def memory_line(result, account, namespace):
    n = result["node"]
    return (f"MEMORY account={account} namespace={namespace} "
            f"key={n['HookStateKey']} data={n['HookStateData']} "
            f"previous_txn={n['PreviousTxnID']} "
            f"previous_ledger={n['PreviousTxnLgrSeq']}")


def rpc(body_obj):
    # curl, not urllib: the node drops this machine's urllib TLS
    # fingerprint intermittently; curl with a browser User-Agent
    # answers reliably (the route the tasking recorded).
    out = subprocess.run(
        ["curl", "-s", "-m", "30", "-A", UA["User-Agent"], "-X", "POST",
         NODE, "-H", "Content-Type: application/json",
         "-d", json.dumps(body_obj)],
        capture_output=True, text=True, timeout=60)
    return json.loads(out.stdout)


def live_entry(key):
    return rpc({"method": "ledger_entry",
                "params": [{"hook_state": {"account": ACCOUNT,
                                           "namespace_id": NAMESPACE,
                                           "key": key},
                            "ledger_index": "validated"}]})["result"]


def run_spell(args):
    return subprocess.run([SPELL] + args, capture_output=True, text=True,
                          timeout=90)


def report(name, ok, detail=""):
    print(f"{'AGREE' if ok else 'DISAGREE'} {name}")
    if not ok and detail:
        print(f"  {detail}")
    return ok


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "check":
        print("usage: python3 memory.py check")
        return 2
    results = []
    recorded = json.load(open(os.path.join(
        HERE, "fixtures", "recorded-pulse-price.json")))
    want = memory_line(recorded["result"], ACCOUNT, NAMESPACE)

    server = subprocess.Popen(
        [MOCK, os.path.join(HERE, "fixtures", "mock-pulse-price.json"),
         str(PORT)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True)
    proxy = CountingProxy(PROXY_PORT, PORT)
    try:
        line = server.stdout.readline().strip()
        assert line == f"MOCK listening on 127.0.0.1:{PORT} fixtures=1", line
        time.sleep(0.2)
        lab_url = f"http://127.0.0.1:{PORT}/"
        proc = run_spell(["fixtures/policy-lab.txt", ACCOUNT, NAMESPACE,
                          KEYS["PRICE"], lab_url])
        lines = proc.stdout.splitlines()
        ok = proc.returncode == 0 and lines and lines[0] == want
        results.append(report("lab fixture memory (Pulse PRICE)", ok,
                              f"stdout={proc.stdout!r}"))
        proc = run_spell(["fixtures/policy-deny.txt", ACCOUNT, NAMESPACE,
                          KEYS["PRICE"], lab_url])
        results.append(report(
            "deny before wire",
            proc.stdout == f"DENY rule=cleartext_http url={lab_url}\n"
            and proc.returncode == 1,
            f"exit={proc.returncode} stdout={proc.stdout!r}"))

        proxy.start()
        time.sleep(0.2)
        proxy_url = f"http://127.0.0.1:{PROXY_PORT}/"
        cases = [
            (["fixtures/policy-proxy.txt", ACCOUNT, NAMESPACE, "5052494345",
              proxy_url], "MEMORY_ERROR field_shape field=key\n"),
            (["fixtures/policy-proxy.txt", ACCOUNT, "XYZ", KEYS["PRICE"],
              proxy_url], "MEMORY_ERROR field_shape field=namespace\n"),
            (["fixtures/policy-proxy.txt", "not-an-account", NAMESPACE,
              KEYS["PRICE"], proxy_url],
             "MEMORY_ERROR account_shape account=not-an-account\n"),
        ]
        refused = 0
        for args, want_out in cases:
            proc = run_spell(args)
            if proc.stdout == want_out and proc.returncode == 2:
                refused += 1
        results.append(report(
            f"L2 shape refusals ({refused} of {len(cases)}, zero reached Mock)",
            refused == len(cases) and proxy.count == 0,
            f"proxy count={proxy.count}"))
        proc = run_spell(["fixtures/policy-proxy.txt", ACCOUNT, NAMESPACE,
                          KEYS["PRICE"], proxy_url])
        results.append(report(
            "positive control through the proxy",
            proc.returncode == 0 and proxy.count == 1,
            f"exit={proc.returncode} count={proxy.count}"))
    finally:
        proxy.close()
        server.kill()

    for name in ("PRICE", "LTIME", "UPDN"):
        rec = json.load(open(os.path.join(
            HERE, "fixtures", f"recorded-pulse-{name.lower()}.json")))
        live = live_entry(KEYS[name])
        ok = (memory_line(live, ACCOUNT, NAMESPACE)
              == memory_line(rec["result"], ACCOUNT, NAMESPACE)
              and live["validated"] is True)
        results.append(report(f"live Xahau testnet read-back {name}", ok,
                              f"live={live!r}"))

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
