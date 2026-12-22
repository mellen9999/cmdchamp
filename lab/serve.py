# serve.py WWW [--web] [--tls LABDIR] [--dns POOLS] [--chat POOLS] [--put DIR] -- the far machine's
# servers, for lab/net. every socket is bound before the parent returns, so
# the answer that runs next never races a server that is not up yet.
import base64, os, re, selectors, socket, socketserver, ssl, struct, sys, threading, time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

www, args = sys.argv[1], sys.argv[2:]
opt = {}
while args:
    k = args.pop(0)
    opt[k] = args.pop(0) if k in ("--tls", "--dns", "--chat", "--put") else True


class Web(SimpleHTTPRequestHandler):
    server_version, sys_version = "lab", ""

    def __init__(self, *a, **k):
        super().__init__(*a, directory=www, **k)

    def log_message(self, *a):
        pass

    def refuse(self, code, *hdr):
        self.send_response(code)
        for h in hdr:
            self.send_header(*h)
        self.send_header("Content-Length", "0")
        self.end_headers()
        return None

    def send_head(self):
        if self.path == "/redirect":
            return self.refuse(301, ("Location", "/file.txt"))
        if self.path == "/hang":
            time.sleep(60)
            return None
        # two files that want something in the request: a header, a login
        if self.path == "/token.txt" and self.headers.get("X-Token") != "abc":
            return self.refuse(403)
        if self.path == "/private.txt":
            try:
                pw = base64.b64decode(self.headers.get("Authorization", "")[6:]).split(b":", 1)[1]
            except Exception:
                pw = b""
            if pw != b"secret":
                return self.refuse(401, ("WWW-Authenticate", 'Basic realm="lab"'))
        # a stalled download picks up where it stopped
        rng = re.match(r"bytes=(\d+)-$", self.headers.get("Range", ""))
        f = None
        if rng:
            try:
                f = open(self.translate_path(self.path), "rb")
                size, at = os.fstat(f.fileno()).st_size, int(rng.group(1))
            except OSError:
                f = None
        if f is None:
            return super().send_head()
        if at >= size:
            f.close()
            return self.refuse(416, ("Content-Range", "bytes */%d" % size))
        f.seek(at)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(self.path))
        self.send_header("Content-Range", "bytes %d-%d/%d" % (at, size - 1, size))
        self.send_header("Content-Length", str(size - at))
        self.end_headers()
        return f

    def do_PUT(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n)
        name = os.path.basename(self.path)
        if name and opt.get("--put"):
            with open(os.path.join(opt["--put"], name), "wb") as f:
                f.write(body)
        self.refuse(201)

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

    # the name a client asked for lands in sni.log: what -servername sends
    def sni(sock, name, _ctx):
        if name:
            with open(os.path.join(lab, "sni.log"), "a") as f:
                f.write(name + "\n")

    ctx.sni_callback = sni
    for port in (443, 8443):
        s = ThreadingHTTPServer(("", port), Web)
        s.socket = ctx.wrap_socket(s.socket, server_side=True)
        servers.append(s)

# ---- chat: a greeting on every pool port, then goodbye ---------------------
# nc and telnet need something that answers on a port the card picked. on 23,
# the telnet port, it asks the client who it is logging in as first.
class Chat(socketserver.BaseRequestHandler):
    def handle(self):
        c = self.request
        c.settimeout(0.5)
        user = b""
        if self.server.server_address[1] == 23:
            try:
                c.sendall(b"\xff\xfd\x27")
                c.recv(512)
                c.sendall(b"\xff\xfa\x27\x01\xff\xf0")
                m = re.search(rb"USER\x01([^\xff]*)", c.recv(512))
                user = m.group(1) if m else b""
            except OSError:
                pass
        c.sendall(b"220 lab ready\r\n" + (b"login: " + user + b"\r\n" if user else b""))


if opt.get("--chat"):
    for port in ["23"] + open(os.path.join(opt["--chat"], "ports")).read().split():
        try:
            s = socketserver.ThreadingTCPServer(("", int(port)), Chat)
        except OSError:
            continue
        s.daemon_threads = True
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
