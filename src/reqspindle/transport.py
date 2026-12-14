"""Deliver one staged document, with a single recovery attempt at zero bytes."""


def deliver(build, recover, encode, write, flush=lambda: None, *,
            recover_failure=None, on_failure=None):
    committed = 0
    writing = False

    def attempt(builder):
        nonlocal committed, writing
        code, report = builder()
        data = memoryview(encode(report))
        writing = True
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
        if committed == 0 and recover_failure is not None:
            transport_failed = writing
            recover = lambda: recover_failure(transport_failed)
        if committed == 0 and recover is not None:
            try:
                return attempt(recover)
            except Exception:
                pass
        if on_failure is not None:
            try:
                on_failure()
            except OSError:
                pass
        return 2


def write_all(write, payload):
    """Retry positive short writes until every byte has been delivered."""
    view = memoryview(payload)
    while view:
        progress = write(view)
        if type(progress) is not int or not 0 < progress <= len(view):
            raise OSError("Output write did not make reliable progress")
        view = view[progress:]
