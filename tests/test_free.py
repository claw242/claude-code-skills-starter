"""Tests of the free starter repository (3 skills). Standard library only.
Run from the repository root: python3 -B -m unittest discover -s tests"""
import json, os, re, subprocess, sys, tempfile, shutil, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(ROOT, "skills")
SCRIPTS = {"todo-sweeper": "todo_sweep.py", "branch-hygiene": "branch_report.py", "large-file-guard": "big_blobs.py"}


def run(name, *args):
    p = subprocess.run([sys.executable, "-B", os.path.join(SK, name, "scripts", SCRIPTS[name])] + list(args),
                       capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def git_env(tmp):
    return dict(os.environ, HOME=tmp, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t" + chr(64) + "example.invalid",
                GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t" + chr(64) + "example.invalid")


class Structure(unittest.TestCase):
    def test_three_skills_with_front_matter(self):
        self.assertEqual(sorted(os.listdir(SK)), sorted(SCRIPTS))
        for n in SCRIPTS:
            with open(os.path.join(SK, n, "SKILL.md"), encoding="utf-8") as fh:
                text = fh.read()
            m = re.match(r"^---\nname: (.+)\ndescription: (.+)\n---\n", text)
            self.assertIsNotNone(m, n)
            self.assertEqual(m.group(1), n)
            self.assertIn("## Example input", text)
            self.assertIn("## Example output", text)
            self.assertIn("## En francais", text)
            self.assertIn("cree avec l'aide de l'IA", text)

    def test_ascii_only(self):
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git")]
            for f in files:
                with open(os.path.join(base, f), "rb") as fh:
                    fh.read().decode("ascii")


class Behaviour(unittest.TestCase):
    def test_todo_sweeper(self):
        tmp = tempfile.mkdtemp()
        try:
            with open(os.path.join(tmp, "a.py"), "w") as fh:
                fh.write("# TODO(ana): one\n# FIXME two\nx = 1\n")
            code, out, _ = run("todo-sweeper", "--dir", tmp)
            self.assertEqual(code, 0)
            self.assertIn("Totals: FIXME=1, TODO=1", out)
            self.assertIn("- FIXME a.py:2 two", out)
            self.assertIn("- TODO a.py:1 one [ana]", out)
            data = json.loads(run("todo-sweeper", "--dir", tmp, "--json")[1])
            self.assertEqual(len(data), 2)
        finally:
            shutil.rmtree(tmp)

    def make_repo(self, tmp):
        env, repo = git_env(tmp), os.path.join(tmp, "repo")
        os.makedirs(repo)

        def g(*a, **kw):
            subprocess.run(["git"] + list(a), cwd=repo, env=dict(env, **kw), check=True, capture_output=True)
        g("init", "-q", "-b", "main")
        with open(os.path.join(repo, "a.txt"), "w") as fh:
            fh.write("a\n")
        g("add", "."); g("commit", "-qm", "first")
        g("checkout", "-q", "-b", "done"); 
        with open(os.path.join(repo, "b.txt"), "w") as fh:
            fh.write("b\n")
        g("add", "."); g("commit", "-qm", "b")
        g("checkout", "-q", "main"); g("merge", "-q", "--no-ff", "done", "-m", "merge")
        with open(os.path.join(repo, "big.dat"), "wb") as fh:
            fh.write(b"x" * 300000)
        g("add", "."); g("commit", "-qm", "big"); g("rm", "-q", "big.dat"); g("commit", "-qm", "unbig")
        return repo

    def test_git_skills(self):
        tmp = tempfile.mkdtemp()
        try:
            repo = self.make_repo(tmp)
            code, out, _ = run("branch-hygiene", "--dir", repo)
            self.assertEqual(code, 0)
            self.assertRegex(out, r"done\s+\d+d\s+merged")
            self.assertIn("git branch -d done", out)
            code, out, _ = run("large-file-guard", "--dir", repo)
            self.assertEqual(code, 0)
            self.assertRegex(out, r"29\d\.\d KB  big\.dat")
            branches = subprocess.run(["git", "branch"], cwd=repo, capture_output=True, text=True).stdout
            self.assertIn("done", branches)
        finally:
            shutil.rmtree(tmp)

    def test_not_a_repo_exit_code(self):
        tmp = tempfile.mkdtemp()
        try:
            self.assertEqual(run("branch-hygiene", "--dir", tmp)[0], 2)
            self.assertEqual(run("large-file-guard", "--dir", tmp)[0], 2)
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
