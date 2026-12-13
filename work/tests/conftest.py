"""Shared black-box CLI access and the filesystem conditions used by the suite."""
import json
import os
import shutil
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path

import pytest


WORK = Path(__file__).resolve().parents[1]
DATA = WORK / "test-data"
CASES = DATA / "cases"
CASE_DIRS = sorted(path for path in CASES.glob("*/*") if path.is_dir())


@pytest.fixture(scope="session")
def cases_dir():
    """Locate checked-in cases independently of the caller's working directory."""
    return CASES


@pytest.fixture(scope="session")
def data_dir():
    """Locate shared regression and benchmark inputs."""
    return DATA


@pytest.fixture(scope="session")
def run_cli():
    """Run the public CLI and return its exit status and original output bytes."""
    def run(directory, *args, python_options=()):
        """Launch a fresh interpreter in the specified case directory."""
        return subprocess.run(
            [sys.executable, "-B", "-X", "utf8", *python_options, str(WORK / "analyze_logs.py"), *map(str, args)],
            cwd=directory, capture_output=True, timeout=30,
        )
    return run


@pytest.fixture(scope="session")
def run_json(run_cli):
    """Check the expected exit and stderr before decoding the full report."""
    def run(directory, *args, status=0, python_options=()):
        """Read a JSON result for a successful scan or an expected input error."""
        process = run_cli(directory, "--format", "json", *args, python_options=python_options)
        assert process.returncode == status
        assert process.stderr == b""
        return json.loads(process.stdout)
    return run


@pytest.fixture(scope="session")
def run_text(run_cli):
    """Decode human-readable output, retaining embedded controls for assertions."""
    def run(directory, *args, status=0, python_options=()):
        """Normalize platform line terminators after checking the process outcome."""
        process = run_cli(directory, *args, python_options=python_options)
        assert process.returncode == status
        assert process.stderr == b""
        return process.stdout.replace(b"\r\n", b"\n").decode("utf-8")
    return run


@pytest.fixture(params=CASE_DIRS, ids=lambda path: path.name)
def case_path(request):
    """Collect every case directory so a missing expectation fails visibly."""
    return request.param


@pytest.fixture
def expected(case_path):
    """Load the operator arguments and independently authored expectation."""
    return json.loads((case_path / "expected.json").read_bytes())


@pytest.fixture(scope="session")
def baseline_dir(cases_dir):
    """Use the accepted combined baseline with its year and UTC clock."""
    return cases_dir / "inputs/I1-P1-O1-O2-E5"


@contextmanager
def deny_read(path):
    """Verify a real OS read denial and restore access after the invocation."""
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        create = kernel.CreateFileW
        create.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                           wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
        create.restype = wintypes.HANDLE
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        handle = create(str(path), 0x80000000, 0, None, 3, 0, None)
        if handle == wintypes.HANDLE(-1).value:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            with pytest.raises(PermissionError):
                path.read_bytes()
            yield
        finally:
            kernel.CloseHandle(handle)
    else:
        mode = path.stat().st_mode
        path.chmod(0)
        try:
            if os.access(path, os.R_OK):
                pytest.skip("This identity can bypass the denied-read precondition")
            with pytest.raises(PermissionError):
                path.read_bytes()
            yield
        finally:
            path.chmod(mode)


@pytest.fixture
def case_cwd(case_path, expected, tmp_path):
    """Use static files directly, staging only cases that change filesystem state."""
    setup = expected.get("filesystem", {})
    if not setup:
        yield case_path
        return
    shutil.copytree(case_path, tmp_path, dirs_exist_ok=True)
    if "denied" in setup:
        with deny_read(tmp_path / setup["denied"]):
            yield tmp_path
    else:
        (tmp_path / setup["directory"]).mkdir()
        yield tmp_path


@pytest.fixture
def read_denied():
    """Expose the same verified denial to focused text-report checks."""
    return deny_read


@pytest.fixture
def linked_auth(tmp_path, data_dir):
    """Expose one auth file through a real directory link or Windows junction."""
    real = tmp_path / "real"
    real.mkdir()
    shutil.copyfile(data_dir / "baseline/auth.log", real / "auth.log")
    alias = tmp_path / "alias"
    try:
        alias.symlink_to(real, target_is_directory=True)
    except OSError as exc:
        if os.name != "nt" or exc.winerror != 1314:
            raise
        import _winapi
        try:
            _winapi.CreateJunction(str(real), str(alias))
        except PermissionError:
            pytest.skip("This host denies both symlink and junction creation")
    return tmp_path
