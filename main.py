import os
import sys


def _read():
    try:
        names = [n for n in os.listdir('/input') if n.endswith('.in')]
    except Exception:
        names = []
    if names:
        stem = os.path.splitext(names[0])[0]
        with open(os.path.join('/input', names[0]), 'rb') as fh:
            return fh.read(), stem
    return sys.stdin.buffer.read(), None


def _write(data, stem):
    if stem is not None:
        os.makedirs('/output', exist_ok=True)
        with open(os.path.join('/output', stem + '.out'), 'wb') as fh:
            fh.write(data)
    else:
        sys.stdout.buffer.write(data)


def main():
    data, stem = _read()
    # Per service: [request count, error count, latency sum].
    totals = {}
    get = totals.get
    lines = data.splitlines()
    for line in lines[1:]:
        service, code, latency = line.split()
        lat = int(latency)
        err = 1 if code[0] == 53 else 0  # '5' => 500-599, codes are capped at 599
        entry = get(service)
        if entry is None:
            totals[service] = [1, err, lat]
        else:
            entry[0] += 1
            entry[1] += err
            entry[2] += lat
    rows = sorted(totals.items(), key=lambda kv: (-kv[1][1], kv[0]))
    out = []
    for service, (count, errors, total) in rows:
        out.append(service + b' ' + str(count).encode() + b' ' +
                   str(errors).encode() + b' ' + str(total).encode())
    _write(b'\n'.join(out) + (b'\n' if out else b''), stem)


if __name__ == '__main__':
    main()
