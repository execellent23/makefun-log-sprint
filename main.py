import os
import sys


def _read():
    # Grading runs read /input/<id>.in; local checks pipe stdin instead.
    in_dir = '/input'
    try:
        files = sorted(f for f in os.listdir(in_dir) if f.endswith('.in'))
    except OSError:
        files = []
    if files:
        name = files[0]
        stem = name[:-3]
        with open(os.path.join(in_dir, name), 'rb') as fh:
            payload = fh.read()
        return payload, stem
    return sys.stdin.buffer.read(), None


def _write(data, stem):
    # Mirror the input mode: file out under /output, else stdout.
    if stem is None:
        sys.stdout.buffer.write(data)
        return
    out_dir = '/output'
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, stem + '.out')
    with open(path, 'wb') as fh:
        fh.write(data)


def main():
    data, stem = _read()
    # Per service: [request count, error count, latency sum].
    # Codes are 100..599, so a leading '5' (byte 53) is exactly 500..599.
    per_service = {}
    lookup = per_service.get
    records = data.splitlines()
    for record in records[1:]:
        service, code, latency_text = record.split()
        latency = int(latency_text)
        is_error = 1 if code[0] == 53 else 0
        entry = lookup(service)
        if entry is None:
            per_service[service] = [1, is_error, latency]
        else:
            entry[0] += 1
            entry[1] += is_error
            entry[2] += latency
    ordered = sorted(per_service.items(), key=lambda item: (-item[1][1], item[0]))
    rows = []
    for service, totals in ordered:
        request_count, error_count, latency_sum = totals
        row = (service + b' ' + str(request_count).encode() + b' ' +
               str(error_count).encode() + b' ' + str(latency_sum).encode())
        rows.append(row)
    body = b'\n'.join(rows)
    if rows:
        body += b'\n'
    _write(body, stem)


if __name__ == '__main__':
    main()
