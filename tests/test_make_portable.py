"""Tests for scripts/make_portable.py, which builds the upload and paste forms of a skill in portable/<skill>/.

They check that the files on disk are what the script builds, that the two zips have the two layouts the chat apps
ask for and hold the same files, that nothing in a zip points outside it, that tests and maintainer files stay out,
that the instructions file fits its limit, is plain text and quotes the same fixed sentences as SKILL.md, and that
the one-file reference keeps the rules out. Standard library only; also runs under pytest.
"""
import importlib.util
import io
import re
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


gen = load("make_portable", ROOT / "scripts" / "make_portable.py")

# Sentences an assistant must say word for word; the skill and the instructions file must agree on each.
FIXED = [
    "Here is how I understood your request:",
    "This looks like information about individual people. I have not used it. Please keep it in your own systems and "
    "bring totals per period instead.",
    "Small numbers: check your data policy before sharing outside the team.",
    "Needs sign-off by the CF clinical lead.",
    "Ask your ethics committee or QI office.",
    "This is hard to look at. These are clinic totals, not anyone's future. Do you want to pause, or talk it through "
    "with someone on your team?",
    "A signal is not proof of cause. What else changed in this period?",
    "Blanks to fill:",
    "Check first:",
    "So far:",
    "Checked by: ______ on ______.",
    "By [date], we will [increase / reduce] [measure] for [whom] from [baseline] to [target].",
]


class PortableFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wanted = gen.plan()

    def test_files_on_disk_are_what_the_script_builds(self):
        self.assertTrue(self.wanted)
        for path, data in self.wanted.items():
            self.assertTrue(gen.same(path, data), f"{path.name} is out of date: run python scripts/make_portable.py")

    def test_building_twice_gives_the_same_bytes(self):
        again = gen.plan()
        self.assertEqual({p.name: d for p, d in self.wanted.items()}, {p.name: d for p, d in again.items()})

    def test_no_unexpected_file_in_the_portable_folder(self):
        for name in gen.SKILLS:
            on_disk = {p.name for p in (ROOT / "portable" / name).iterdir()}
            self.assertEqual(on_disk, {p.name for p in self.wanted if p.parent.name == name})

    def _zips(self, name):
        out = ROOT / "portable" / name
        return gen.unpacked(self.wanted[out / f"{name}.zip"]), gen.unpacked(self.wanted[out / f"{name}-flat.zip"])

    def test_the_two_zip_layouts(self):
        for name in gen.SKILLS:
            nested, flat = self._zips(name)
            self.assertIn(f"{name}/SKILL.md", nested)
            self.assertTrue(all(k.startswith(name + "/") for k in nested), "one top folder, named like the skill")
            self.assertIn("SKILL.md", flat)
            self.assertEqual({k[len(name) + 1:]: v for k, v in nested.items()}, flat)

    def test_zip_leaves_out_tests_caches_and_maintainer_files(self):
        for name in gen.SKILLS:
            _, flat = self._zips(name)
            for entry in flat:
                self.assertFalse(entry.startswith("tests/") or "__pycache__" in entry or entry.endswith(".pyc"), entry)
                self.assertNotIn(entry, gen.SKIP_FILES)
                self.assertFalse(entry.startswith("/") or ".." in entry.split("/"), entry)

    def test_every_link_in_a_zip_stays_inside_it(self):
        for name in gen.SKILLS:
            _, flat = self._zips(name)
            gen.check_files(name, flat)  # raises on a link that leaves the folder or has no target
            for entry, data in flat.items():
                if entry.endswith(".md"):
                    self.assertNotIn("](../../", data.decode("utf-8"), entry)

    def test_only_known_folders_and_file_types_are_published(self):
        for name in gen.SKILLS:
            _, flat = self._zips(name)
            for entry in flat:
                if entry == "SKILL.md":
                    continue
                top, _, rest = entry.partition("/")
                self.assertIn(top, gen.KEEP_DIRS, entry)
                self.assertIn(Path(entry).suffix, gen.KEEP_SUFFIXES, entry)

    def test_published_text_passes_the_repository_hygiene_scan(self):
        checker = load("check_repo", ROOT / "scripts" / "check_repo.py")
        for name in gen.SKILLS:
            _, flat = self._zips(name)
            texts = {k: v.decode("utf-8") for k, v in flat.items() if k.endswith(".md")}
            for suffix in ("instructions.txt", "reference.txt"):
                texts[suffix] = self.wanted[ROOT / "portable" / name / f"{name}-{suffix}"].decode("utf-8")
            for where, text in texts.items():
                for kind, pattern in checker._HYGIENE_PATTERNS:
                    self.assertIsNone(pattern.search(text), f"{where}: {kind}")

    def test_instructions_number_the_qi_rules_like_the_skill(self):
        name = "cf-qi-team"
        text = self.wanted[ROOT / "portable" / name / f"{name}-instructions.txt"].decode("utf-8")
        skill = (ROOT / ".claude" / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        for number in range(1, 12):
            in_text = re.search(rf"^QI rule {number}\. ([A-Za-z' ]+?)[.:]", text, re.M)
            in_skill = re.search(rf"^{number}\. \*\*([^*]+?)\.\*\*", skill, re.M)
            self.assertTrue(in_text and in_skill, number)
            self.assertEqual(in_text.group(1).split()[0].lower(), in_skill.group(1).split()[0].lower(), number)

    def test_zip_fits_the_strictest_upload_limits_we_read(self):
        # Gemini Enterprise: at most 100 files and 10 folder levels; Gemini app: hidden files can fail an upload;
        # GitHub's catalogue: each file under 5 MB; Microsoft Agent Builder: folder depth 3.
        for name in gen.SKILLS:
            _, flat = self._zips(name)
            self.assertLessEqual(len(flat), 100)
            for entry, data in flat.items():
                self.assertLessEqual(len(entry.split("/")), 3, entry)
                self.assertFalse(any(part.startswith(".") for part in entry.split("/")), entry)
                self.assertLess(len(data), 5 * 1024 * 1024, entry)
                self.assertFalse(entry.endswith((".zip", ".pyc", ".xls", ".doc", ".ppt")), entry)

    def test_frontmatter_uses_only_the_keys_every_host_documents(self):
        for name in gen.SKILLS:
            text = (ROOT / ".claude" / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            head = text.split("---", 2)[1]
            keys = re.findall(r"^([A-Za-z-]+):", head, re.M)
            self.assertEqual(sorted(set(keys) - {"name", "description", "license", "compatibility", "metadata"}), [])
            self.assertRegex(re.search(r"^name:\s*(\S+)", head, re.M).group(1), r"^[a-z0-9]+(-[a-z0-9]+)*$")

    def test_check_refuses_a_link_that_leaves_the_folder(self):
        files = {"SKILL.md": b"---\nname: x\n---\n[a](../other/file.md)\n"}
        with self.assertRaises(gen.Problem):
            gen.check_files("x", files)
        files = {"SKILL.md": b"---\nname: x\n---\n[a](references/missing.md)\n"}
        with self.assertRaises(gen.Problem):
            gen.check_files("x", files)

    def test_skill_md_fits_the_strictest_host(self):
        for name in gen.SKILLS:
            text = (ROOT / ".claude" / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertLessEqual(len(text), gen.SKILL_MD_LIMIT)
            self.assertLessEqual(len(text.splitlines()), 500)

    def test_instructions_fit_and_are_plain_text(self):
        for name in gen.SKILLS:
            text = self.wanted[ROOT / "portable" / name / f"{name}-instructions.txt"].decode("utf-8")
            self.assertLessEqual(len(text), gen.LONG_LIMIT)
            self.assertIn("not medical advice", text)
            self.assertIn("care team", text)
            self.assertIsNone(re.search(r"https?://|\bwww\.", text))
            self.assertIsNone(re.search(r"\b(?:scripts|references|evals|tests|assets)/|\b[\w-]+\.(?:py|md|json|csv|xlsx)\b", text))
            self.assertIsNone(re.search(r"^#+ |^\s*\|.*\|\s*$|\*\*|```|[<>]", text, re.M))
            self.assertIsNone(re.search(r"(?:\+?\d[\s().-]*){7,}", text))

    def test_instructions_and_skill_use_the_same_fixed_sentences(self):
        name = "cf-qi-team"
        skill = (ROOT / ".claude" / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        templates = (ROOT / ".claude" / "skills" / name / "references" / "deliverables.md").read_text(encoding="utf-8")
        text = self.wanted[ROOT / "portable" / name / f"{name}-instructions.txt"].decode("utf-8")
        for sentence in FIXED:
            self.assertIn(sentence, text, sentence)
            self.assertIn(sentence, skill + templates, sentence)

    def test_instructions_hold_the_shared_core_word_for_word(self):
        core = gen.boxes.read_core(ROOT)
        for name in gen.SKILLS:
            text = self.wanted[ROOT / "portable" / name / f"{name}-instructions.txt"].decode("utf-8")
            self.assertIn(core["STANDARD"], text)
            self.assertTrue(text.rstrip("\n").endswith(core["CHECK"]))

    def test_reference_file_has_every_page_and_no_broken_link(self):
        for name in gen.SKILLS:
            text = self.wanted[ROOT / "portable" / name / f"{name}-reference.txt"].decode("utf-8")
            pages = [p.name for p in (ROOT / ".claude" / "skills" / name / "references").glob("*.md")
                     if p.name not in gen.REFERENCE_SKIP]
            for page in pages:
                self.assertIn(f"PART: {page}", text)
            for skipped in gen.REFERENCE_SKIP:
                self.assertNotIn(f"PART: {skipped}", text)
            self.assertIsNone(re.search(r"\]\((?!https?://)[^)]*\)", text), "a relative link is left in the one-file form")


if __name__ == "__main__":
    unittest.main()
