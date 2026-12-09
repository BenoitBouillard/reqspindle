"""Deliver one staged document, with a single recovery attempt at zero bytes."""


def deliver(build, recover, encode, write, flush=lambda: None):
    committed = 0

    def attempt(builder):
        nonlocal committed
        code, report = builder()
        data = memoryview(encode(report))
        while committed < len(data):
            count = write(data[committed:])
            if not isinstance(count, int) or count < 0 or count > len(data) - committed:
                # The writer violated its progress contract. Delivery is uncertain.
                committed = -1
                raise OSError
            if count == 0:
                raise OSError
            committed += count
        flush()
        return code

    try:
        return attempt(build)
    except Exception:
        if committed == 0 and recover is not None:
            try:
                return attempt(recover)
            except Exception:
                pass
        return 2
