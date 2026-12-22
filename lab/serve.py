# serve.py WWW [--web] [--tls LABDIR] [--dns POOLS] -- the far machine's
# servers, for lab/net. every socket is bound before the parent returns, so
# the answer that runs next never races a server that is not up yet.
import os, selectors, socket, ssl, struct, sys, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

www, args = sys.argv[1], sys.argv[2:]
opt = {}
while args:
    k = args.pop(0)
    opt[k] = args.pop(0) if k in ("--tls", "--dns") else True


class Web(SimpleHTTPRequestHandler):
    server_version, sys_version = "lab", ""

    def __init__(self, *a, **k):
        super().__init__(*a, directory=www, **k)

    def log_message(self, *a):
        pass

    def send_head(self):
        if self.path == "/redirect":
            self.send_response(301)
            self.send_header("Location", "/file.txt")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return None
        return super().send_head()

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = b"got: " + self.rfile.read(n) + b"\n"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


servers = []
if opt.get("--web"):
    for port in (80, 8000, 8080):
        servers.append(ThreadingHTTPServer(("", port), Web))
if opt.get("--tls"):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    lab = opt["--tls"]
    ctx.load_cert_chain(os.path.join(lab, "cert.pem"), os.path.join(lab, "key.pem"))
    for port in (443, 8443):
        s = ThreadingHTTPServer(("", port), Web)
        s.socket = ctx.wrap_socket(s.socket, server_side=True)
        servers.append(s)

# ---- dns: A, PTR and MX for the pool names --------------------------------
dns = None
if opt.get("--dns"):
    pools = opt["--dns"]
    hosts = open(os.path.join(pools, "hosts")).read().split()
    ips = open(os.path.join(pools, "ips")).read().split()
    a = dict(zip(hosts, ips))
    ptr = {".".join(reversed(i.split("."))) + ".in-addr.arpa": h for h, i in a.items()}
    # one socket per address: a reply has to come FROM the address that was
    # asked (dig @10.0.0.5), and a wildcard socket answers from the first one
    dns = selectors.DefaultSelector()
    for ip in ips:
        u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        u.bind((ip, 53))
        dns.register(u, selectors.EVENT_READ)


def qname(m, i):
    parts = []
    while m[i]:
        parts.append(m[i + 1:i + 1 + m[i]].decode("ascii", "replace"))
        i += m[i] + 1
    return ".".join(parts), i + 1


def enc(name):
    return b"".join(bytes([len(p)]) + p.encode() for p in name.split(".") if p) + b"\0"


def answer(m):
    qid, flags = struct.unpack(">HH", m[:4])
    name, end = qname(m, 12)
    qtype = struct.unpack(">H", m[end:end + 2])[0]
    q = m[12:end + 4]
    key = name.lower().rstrip(".")
    short = key[:-4] if key.endswith(".lab") else key
    rr, rcode = [], 0
    if qtype == 1 and short in a:
        rr.append((1, socket.inet_aton(a[short])))
    elif qtype == 12 and key in ptr:
        rr.append((12, enc(ptr[key] + ".lab")))
    elif qtype == 15 and short in a:
        rr.append((15, struct.pack(">H", 10) + enc("mail.lab")))
    elif not (short in a or key in ptr):
        rcode = 3
    out = struct.pack(">HHHHHH", qid, 0x8580 | (flags & 0x0100) | rcode, 1, len(rr), 0, 0) + q
    for t, data in rr:
        out += b"\xc0\x0c" + struct.pack(">HHIH", t, 1, 300, len(data)) + data
    return out


def dns_loop():
    while True:
        for key, _ in dns.select():
            u = key.fileobj
            m, peer = u.recvfrom(512)
            try:
                u.sendto(answer(m), peer)
            except Exception:
                pass


# ---- everything is listening: hand the shell back --------------------------
if os.fork():
    os._exit(0)
os.setsid()
fd = os.open(os.devnull, os.O_RDWR)
for f in (0, 1, 2):
    os.dup2(fd, f)
threads = [threading.Thread(target=s.serve_forever, daemon=True) for s in servers]
if dns:
    threads.append(threading.Thread(target=dns_loop, daemon=True))
for t in threads:
    t.start()
for t in threads:
    t.join()
