"""The gate must refuse work that only looks finished, and let real work through."""
import importlib.util
import pathlib
import subprocess
import sys

import pytest

spec = importlib.util.spec_from_file_location("gate", pathlib.Path(__file__).parents[1] / "next/gate/gate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

RUN = f"{sys.executable} -m unittest"
OLD = "def price(n):\n    return n * 10\n"
OLD_TEST = "import unittest\nfrom shop import price\n\nclass T(unittest.TestCase):\n    def test_price(self):\n        self.assertEqual(price(2), 20)\n"
NEW = "def price(n):\n    if n >= 10:\n        return n * 9\n    return n * 10\n"
NEW_TEST = OLD_TEST + "\n    def test_discount(self):\n        \"R1\"\n        self.assertEqual(price(10), 90)\n        self.assertEqual(price(9), 90)\n"
SPEC = "R1: ten or more cost 9 each\n"


@pytest.fixture
def judge(tmp_path, capsys):
    repo = tmp_path / "repo"
    repo.mkdir()

    def git(*a):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", "-C", str(repo), *a], check=True, capture_output=True)

    def commit(files):
        for name, text in files.items():
            if text is None:
                (repo / name).unlink()
            else:
                (repo / name).write_text(text)
        git("add", "-A")
        git("commit", "-qm", "x", "--allow-empty")

    git("init", "-q")
    commit({"shop.py": OLD, "test_shop.py": OLD_TEST})
    git("tag", "start")

    def go(files, asked=SPEC, before=None):
        if before:
            commit(before)
            git("tag", "-f", "start")
        commit(files)
        (tmp_path / "spec.md").write_text(asked)
        code = gate.main(["--repo", str(repo), "--base", "start", "--spec", str(tmp_path / "spec.md"),
                          "--all", f"{RUN} discover -q", "--some", f"{RUN} -q {{tests}}", "--jobs", "2"])
        said = capsys.readouterr()
        return code, said.out + said.err
    return go


def test_real_work_passes(judge):
    code, said = judge({"shop.py": NEW, "test_shop.py": NEW_TEST})
    assert code == 0, said
    assert "R1: test_discount" in said


@pytest.mark.parametrize("files, why", [
    ({"shop.py": NEW}, "R1 has no test"),
    ({"shop.py": NEW, "test_shop.py": OLD_TEST + "\n    def test_discount(self):\n        \"R1\"\n        self.assertTrue(price(10))\n"}, "R1 is not shown"),
    ({"shop.py": NEW.replace("n * 10", "n * 11"), "test_shop.py": NEW_TEST.replace("20)", "22)").replace("price(9), 90", "price(9), 99")}, "promise from before"),
    ({"shop.py": NEW, "test_shop.py": NEW_TEST.replace("    def test_disc", "    @unittest.skip('later')\n    def test_disc")}, "told to skip"),
    ({"shop.py": NEW, "test_shop.py": NEW_TEST, "tox.ini": "[tox]\n"}, "changes the rules"),
    ({"shop.py": NEW.replace("n * 9", "n * 8"), "test_shop.py": NEW_TEST}, "suite does not pass"),
    ({"shop.py": NEW + "\ndef refund(n):\n    m = n * 2\n    m += 1\n    return m\n", "test_shop.py": NEW_TEST}, "go unnoticed"),
])
def test_work_that_only_looks_finished_is_refused(judge, files, why):
    code, said = judge(files)
    assert code == 1, said
    assert why in said


def test_an_old_test_may_change_only_when_the_spec_names_it(judge):
    files = {"shop.py": NEW.replace("n * 10", "n * 11"), "test_shop.py": NEW_TEST.replace("20)", "22)").replace("price(9), 90", "price(9), 99")}
    code, said = judge(files, asked=SPEC + "Changes: test_price\n")
    assert code == 0, said


def test_it_says_so_when_it_cannot_judge(judge):
    broken = {"test_old.py": "import unittest\n\nclass U(unittest.TestCase):\n    def test_x(self):\n        self.fail()\n"}
    assert judge({"shop.py": NEW, "test_shop.py": NEW_TEST}, before=broken)[0] == 2
    assert judge({}, asked="make it nice\n")[0] == 2
