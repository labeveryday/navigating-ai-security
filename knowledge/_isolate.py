"""Linux-only worker. Set limits and kernel restrictions before starting Poppler."""
import ctypes as c
import errno
import os
import platform
import resource
import sys


# Use the Landlock ABI on x86-64 and AArch64. Older hosts must fail closed.
class PathRule(c.Structure):
    _pack_ = 1
    _fields_ = [("allowed_access", c.c_uint64), ("parent_fd", c.c_int32)]


def restrict_files(binary, pdf):
    libc = c.CDLL(None)
    if platform.machine() not in {"x86_64", "aarch64"} or os.geteuid() == 0:
        raise RuntimeError
    create, add, restrict = 444, 445, 446
    abi = libc.syscall(create, 0, 0, 1)
    if abi < 3 or libc.prctl(38, 1, 0, 0, 0):  # PR_SET_NO_NEW_PRIVS
        raise RuntimeError
    mask = c.c_uint64((1 << (16 if abi >= 5 else 15)) - 1)
    rules = libc.syscall(create, c.byref(mask), c.sizeof(mask), 0)
    if rules < 0:
        raise RuntimeError
    # EXECUTE=1, READ_FILE=4, READ_DIR=8. No write, rename or truncate grants.
    paths = [(pdf, 4), (binary, 5)]
    for path in ("/lib64/ld-linux-x86-64.so.2", "/lib/ld-linux-aarch64.so.1"):
        if os.path.isfile(path):
            paths.append((path, 5))
    for path in ("/usr/lib", "/usr/share/poppler", "/etc/fonts", "/usr/share/fonts",
                 "/usr/share/fontconfig", "/var/cache/fontconfig", "/etc/ld.so.cache"):
        if os.path.exists(path):
            paths.append((path, 12 if os.path.isdir(path) else 4))
    for path, mode in paths:
        fd = os.open(path, os.O_PATH | os.O_CLOEXEC)
        rule = PathRule(mode, fd)
        if libc.syscall(add, rules, 1, c.byref(rule), 0):
            raise RuntimeError
        os.close(fd)
    if libc.syscall(restrict, rules, 0):
        raise RuntimeError
    os.close(rules)


def restrict_calls():
    # Default deny, including network, process creation, ptrace and IPC.
    sec = c.CDLL("libseccomp.so.2")
    sec.seccomp_init.restype = c.c_void_p
    ctx = c.c_void_p(sec.seccomp_init(0x00050000 | errno.EPERM))
    if not ctx:
        raise RuntimeError
    names = """
    read readv pread64 write writev close lseek fstat newfstatat statx openat
    access faccessat faccessat2 fcntl readlinkat readlink getdents64 getcwd
    brk mmap mprotect munmap mremap madvise futex arch_prctl set_tid_address
    set_robust_list rseq rt_sigaction rt_sigprocmask rt_sigreturn sigaltstack
    exit exit_group getuid geteuid getgid getegid getpid gettid getrandom
    prlimit64 clock_gettime gettimeofday time sysinfo sched_getaffinity
    uname getrusage execve ioctl
    """
    for name in names.split():
        number = sec.seccomp_syscall_resolve_name(name.encode())
        if number >= 0 and sec.seccomp_rule_add(ctx, 0x7fff0000, number, 0):
            raise RuntimeError
    if sec.seccomp_load(ctx):
        raise RuntimeError


def limit_resources():
    """Apply the same per-parser budgets on native Linux and inside Docker."""
    for limit, value in ((resource.RLIMIT_CORE, 0), (resource.RLIMIT_CPU, 12),
                         (resource.RLIMIT_AS, 512 << 20), (resource.RLIMIT_FSIZE, 16 << 20),
                         (resource.RLIMIT_NOFILE, 64)):
        resource.setrlimit(limit, (value, value))


if __name__ == "__main__":
    try:
        binary, *args = sys.argv[1:]
        if binary not in {"/usr/bin/pdfinfo", "/usr/bin/pdfdetach", "/usr/bin/pdftotext"}:
            raise RuntimeError
        limit_resources()
        restrict_files(binary, "source.pdf")
        restrict_calls()
        os.execve(binary, [binary, *args], {"LANG": "C", "LC_ALL": "C"})
    except (OSError, RuntimeError, ValueError, c.ArgumentError):
        sys.exit(125)
