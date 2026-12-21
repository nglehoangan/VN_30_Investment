"""Native non-blocking file lease for POSIX and Windows."""

from contextlib import contextmanager
import os


@contextmanager
def exclusive_nonblocking(handle):
    if os.name == "nt":
        import msvcrt

        handle.seek(0)
        if handle.tell() == 0:
            handle.write(b"\0")
            handle.flush()
            handle.seek(0)
        try:
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as error:
            raise BlockingIOError("NATIVE_LOCK_BUSY") from error
        try:
            yield
        finally:
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl

        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise BlockingIOError("NATIVE_LOCK_BUSY") from error
        try:
            yield
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def run_leased(argv, lease, *, input, timeout, check=False, **options):
    """Keep the caller's lease until child completion, including timeout cleanup."""
    import subprocess
    os.fstat(lease)
    if os.name != "nt":
        return subprocess.run(argv, input=input, timeout=timeout, check=check,
                              pass_fds=(lease,), **options)
    return _windows_run(argv, input, timeout, check, options)


def _windows_run(argv, payload, timeout, check, options):
    """Do not run child code until Windows owns its lifetime via a non-inherited job."""
    import ctypes as c
    from ctypes import wintypes as w
    import subprocess

    kernel = c.WinDLL("kernel32", use_last_error=True)

    def api(name, result, *arguments):
        fn = getattr(kernel, name)
        fn.restype, fn.argtypes = result, arguments
        return fn

    def checked(value):
        if not value:
            raise c.WinError(c.get_last_error())
        return value

    class Limits(c.Structure):
        _fields_ = [('cpu', c.c_int64 * 2), ('flags', w.DWORD),
                    ('workingSet', c.c_size_t * 2), ('processes', w.DWORD),
                    ('affinity', c.c_size_t), ('priority', w.DWORD), ('scheduling', w.DWORD)]

    class Extended(c.Structure):
        _fields_ = [('basic', Limits), ('io', c.c_uint64 * 6), ('memory', c.c_size_t * 4)]

    class ThreadEntry(c.Structure):
        _fields_ = [(key, w.DWORD) for key in ('size', 'usage', 'tid', 'pid', 'base', 'delta', 'flags')]

    close = api('CloseHandle', w.BOOL, w.HANDLE)
    create = api('CreateJobObjectW', w.HANDLE, w.LPVOID, w.LPCWSTR)
    configure = api('SetInformationJobObject', w.BOOL, w.HANDLE, w.INT, w.LPVOID, w.DWORD)
    assign = api('AssignProcessToJobObject', w.BOOL, w.HANDLE, w.HANDLE)
    snapshot = api('CreateToolhelp32Snapshot', w.HANDLE, w.DWORD, w.DWORD)
    first = api('Thread32First', w.BOOL, w.HANDLE, c.POINTER(ThreadEntry))
    following = api('Thread32Next', w.BOOL, w.HANDLE, c.POINTER(ThreadEntry))
    open_thread = api('OpenThread', w.HANDLE, w.DWORD, w.BOOL, w.DWORD)
    resume = api('ResumeThread', w.DWORD, w.HANDLE)
    limits = Extended()
    limits.basic.flags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    job = checked(create(None, None))
    process = None
    try:
        checked(configure(job, 9, c.byref(limits), c.sizeof(limits)))
        capture = options.pop('capture_output')
        if not capture:
            raise ValueError('LEASED_CAPTURE_REQUIRED')
        process = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, close_fds=True,
                                   creationflags=0x4, **options)  # CREATE_SUSPENDED
        checked(assign(job, int(process._handle)))
        threads = snapshot(4, 0)  # TH32CS_SNAPTHREAD
        if threads == w.HANDLE(-1).value:
            raise c.WinError(c.get_last_error())
        try:
            entry = ThreadEntry()
            entry.size = c.sizeof(entry)
            checked(first(threads, c.byref(entry)))
            while entry.pid != process.pid:
                entry.size = c.sizeof(entry)
                checked(following(threads, c.byref(entry)))
            thread = checked(open_thread(2, False, entry.tid))  # THREAD_SUSPEND_RESUME
            try:
                if resume(thread) != 1:
                    raise OSError('CHILD_RESUME_FAILED')
            finally:
                close(thread)
        finally:
            close(threads)
        out, err = process.communicate(payload, timeout=timeout)
        result = subprocess.CompletedProcess(argv, process.returncode, out, err)
        if check:
            result.check_returncode()
        return result
    finally:
        close(job)
        if process is not None:
            if process.poll() is None:
                process.kill()
            process.wait()
            for stream in (process.stdin, process.stdout, process.stderr):
                stream.close()
