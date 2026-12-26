import signal, sys, time

def acaba(*_):
    print("Me piden que acabe. Guardo y salgo.", flush=True)
    sys.exit(0)

signal.signal(signal.SIGTERM, acaba)
print("En marcha.", flush=True)
while True:
    time.sleep(1)
