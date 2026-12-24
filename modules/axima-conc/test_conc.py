"""axima-conc 算法测试."""
from __future__ import annotations
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conc import Actor, EventLoop, Mutex, Semaphore, run_coroutines


def test_event_loop_round_robin():
    def worker(name):
        for i in range(3):
            yield name
        return name
    res = run_coroutines(worker("A"), worker("B"))
    assert res == ["A", "B"]


def test_mutex_exclusion():
    log = []
    m = Mutex()
    def task(name):
        yield from m.acquire()
        log.append("enter:" + name)
        log.append("exit:" + name)
        m.release()
    run_coroutines(task("A"), task("B"))
    assert log == ["enter:A", "exit:A", "enter:B", "exit:B"]


def test_semaphore():
    s = Semaphore(2)
    assert s.value == 2
    def task():
        yield from s.acquire()
    run_coroutines(task(), task())
    assert s.value == 0
    s.release()
    assert s.value == 1


def test_actor():
    a = Actor("counter", lambda x: x + 1)
    for i in range(3): a.send(i)
    log = a.drain()
    assert [v for _, v in log] == [1, 2, 3]


def test_mutex_double_release():
    m = Mutex()
    try:
        m.release(); raise AssertionError("expected RuntimeError")
    except RuntimeError:
        pass


def main():
    tests = [test_event_loop_round_robin, test_mutex_exclusion, test_semaphore,
             test_actor, test_mutex_double_release]
    fails = 0
    for fn in tests:
        try: fn(); print(f"[PASS] {fn.__name__}")
        except Exception: fails += 1; print(f"[FAIL] {fn.__name__}"); traceback.print_exc()
    if fails: print(f"[FAIL] axima-conc: {fails} failed"); return 1
    print("[PASS] axima-conc all tests passed")
    return 0


if __name__ == "__main__": raise SystemExit(main())
