#!/usr/bin/env python3
"""Test fixture framework with setup/teardown."""
import traceback, time

class TestResult:
    def __init__(self):
        self.passed = []; self.failed = []; self.errors = []; self.skipped = []
    @property
    def total(self): return len(self.passed) + len(self.failed) + len(self.errors) + len(self.skipped)
    def summary(self):
        return f"{len(self.passed)} passed, {len(self.failed)} failed, {len(self.errors)} errors, {len(self.skipped)} skipped"

class TestSuite:
    def __init__(self, name=""):
        self.name = name; self._tests = []; self._setup = None; self._teardown = None

    def setup(self, fn): self._setup = fn; return fn
    def teardown(self, fn): self._teardown = fn; return fn

    def test(self, fn=None, skip=False):
        def decorator(f):
            self._tests.append((f.__name__, f, skip))
            return f
        return decorator(fn) if fn else decorator

    def run(self, verbose=False):
        result = TestResult()
        for name, fn, skip in self._tests:
            if skip:
                result.skipped.append(name)
                if verbose: print(f"  SKIP {name}")
                continue
            ctx = {}
            try:
                if self._setup: self._setup(ctx)
                fn(ctx)
                result.passed.append(name)
                if verbose: print(f"  PASS {name}")
            except AssertionError as e:
                result.failed.append((name, str(e)))
                if verbose: print(f"  FAIL {name}: {e}")
            except Exception as e:
                result.errors.append((name, str(e)))
                if verbose: print(f"  ERROR {name}: {e}")
            finally:
                try:
                    if self._teardown: self._teardown(ctx)
                except: pass
        return result

if __name__ == "__main__":
    suite = TestSuite("demo")
    @suite.setup
    def setup(ctx): ctx["db"] = {"users": []}
    @suite.test
    def test_add(ctx):
        ctx["db"]["users"].append("alice")
        assert len(ctx["db"]["users"]) == 1
    result = suite.run(verbose=True)
    print(result.summary())

def test():
    s = TestSuite("test")
    log = []
    @s.setup
    def setup(ctx): ctx["val"] = 42; log.append("setup")
    @s.teardown
    def teardown(ctx): log.append("teardown")
    @s.test
    def passes(ctx): assert ctx["val"] == 42
    @s.test
    def fails(ctx): assert False, "oops"
    @s.test(skip=True)
    def skipped(ctx): pass
    r = s.run()
    assert len(r.passed) == 1
    assert len(r.failed) == 1
    assert len(r.skipped) == 1
    assert "setup" in log and "teardown" in log
    assert r.total == 3
    assert "1 passed" in r.summary()
    print("  fixture: ALL TESTS PASSED")
