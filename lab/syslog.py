# syslog.py FILE -- a minimal syslog daemon for lab/net: listens on /dev/log
# and appends every datagram to FILE, one line each, as it arrived (the <PRI>
# prefix included, so a card can see which facility.level logger sent).
# the socket is bound before this forks into the background.
import os, socket, sys

s = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
try:
    os.unlink("/dev/log")
except FileNotFoundError:
    pass
s.bind("/dev/log")
os.chmod("/dev/log", 0o666)
if os.fork():
    os._exit(0)
os.setsid()
while True:
    m = s.recv(8192)
    with open(sys.argv[1], "ab") as f:
        f.write(m.rstrip(b"\0\n") + b"\n")
