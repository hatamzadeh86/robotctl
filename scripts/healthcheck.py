#!/usr/bin/env python3
"""End-to-end smoke test for robotctl (repo version, isolated)."""
import ast
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    script_dir = Path(__file__).resolve().parent
    repo_root = script_dir.parent
    robotctl = repo_root / "robotctl"

    if not robotctl.is_file():
        print(f"FAIL: {robotctl} not found", file=sys.stderr)
        return 1
    if not os.access(robotctl, os.X_OK):
        print(f"FAIL: {robotctl} not executable. Run: chmod +x robotctl", file=sys.stderr)
        return 1

    failures = []

    def ok(msg):
        print(f"OK: {msg}")

    def fail(msg):
        print(f"FAIL: {msg}", file=sys.stderr)
        failures.append(msg)

    def run(*args):
        result = subprocess.run(
            [str(robotctl), *args],
            cwd=os.getcwd(),
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            fail(f"command failed: robotctl {' '.join(args)}")
            if result.stderr.strip():
                fail(f"  stderr: {result.stderr.strip()}")
            return None
        return result

    tmp = tempfile.mkdtemp(prefix="robotctl-hc-")
    try:
        os.chdir(tmp)

        # --version
        r = run("--version")
        if r:
            version = r.stdout.strip().split()[-1] if r.stdout.strip() else ""
            if version:
                ok(f"version: {version}")
            else:
                fail("no version in --version output")

        # init
        r = run("init", "testproj")
        if r:
            if (Path(tmp) / "robot.yaml").is_file():
                ok("init (robot.yaml created)")
            else:
                fail("robot.yaml missing after init")
            if (Path(tmp) / "ws" / "src").is_dir():
                ok("ws/src created")
            else:
                fail("ws/src missing")

        # new-pkg cpp + node
        run("new-pkg", "my_pkg", "--type", "cpp")
        run("new-node", "my_pkg", "test_node")
        if (Path(tmp) / "ws/src/my_pkg/src/test_node.cpp").is_file():
            ok("cpp node generated")
        else:
            fail("cpp node missing")
        if (Path(tmp) / "ws/src/my_pkg/CMakeLists.txt").is_file():
            ok("CMakeLists.txt generated")
        else:
            fail("CMakeLists.txt missing")
        if (Path(tmp) / "ws/src/my_pkg/package.xml").is_file():
            ok("package.xml generated")
        else:
            fail("package.xml missing")

        # new-pkg python + node
        run("new-pkg", "my_py", "--type", "python")
        run("new-node", "my_py", "py_node")
        if (Path(tmp) / "ws/src/my_py/my_py/__init__.py").is_file():
            ok("__init__.py generated")
        else:
            fail("__init__.py missing")
        if (Path(tmp) / "ws/src/my_py/setup.py").is_file():
            ok("setup.py generated")
        else:
            fail("setup.py missing")

        # setup.py parses
        try:
            ast.parse((Path(tmp) / "ws/src/my_py/setup.py").read_text())
            ok("setup.py parses")
        except SyntaxError as e:
            fail(f"setup.py syntax error: {e}")

        # main guard in py_node
        py_node_src = (Path(tmp) / "ws/src/my_py/my_py/py_node.py").read_text()
        if 'if __name__ == "__main__":' in py_node_src:
            ok("py_node main guard")
        else:
            fail("py_node missing main guard")

        # new-msg
        run("new-msg", "my_msgs", "RobotState")
        if (Path(tmp) / "ws/src/my_msgs/msg/RobotState.msg").is_file():
            ok("RobotState.msg generated")
        else:
            fail("RobotState.msg missing")

        # gen-urdf
        run("gen-urdf")
        if (Path(tmp) / "simple_arm.urdf").is_file():
            ok("simple_arm.urdf generated")
        else:
            fail("simple_arm.urdf missing")

        # sync
        run("sync")
        ok("sync")

        # list
        run("list")
        ok("list")

    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("")
    if failures:
        print(f"FAILED ({len(failures)} failure(s))")
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())