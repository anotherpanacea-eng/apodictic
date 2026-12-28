"""Behavior of the local validator failure log. All text here is invented and non-literary."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/apodictic/scripts"
sys.path.insert(0, str(SCRIPTS))
import validate  # noqa: E402
import validator_log  # noqa: E402

EXPORT_SOURCE = (SCRIPTS.parent / "skills/core-editor/references/example-argument-aif-state.md")
SECRET = "Zyxxy Qwertson"
RUN = "2026-01-02_zyxxytag_core-de"


class LogCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.workspace = Path(temporary.name).resolve()
        (self.workspace / ".apodictic").mkdir()
        self.log = self.workspace / ".apodictic/validator-failures.jsonl"
        self.project = self.workspace / "Zyxxy_Project"
        self.run_folder = self.project / "runs" / RUN
        self.run_folder.mkdir(parents=True)
        (self.project / "Diagnostic_State.meta.json").write_text("{}", encoding="utf-8")
        self.artifact = self.run_folder / "Zyxxy_Contract_x.md"
        self.artifact.write_text("widget count 7\n", encoding="utf-8")
        environment = mock.patch.dict(os.environ)
        environment.start()
        self.addCleanup(environment.stop)
        os.environ.pop("APODICTIC_VALIDATOR_LOG", None)
        validator_log._reported = False

    def write(self, output="", validator="contract-check", args=None):
        error = io.StringIO()
        with contextlib.redirect_stderr(error):
            written = validator_log.log_failure(
                validator, [str(self.artifact)] if args is None else args, output)
        self.stderr = error.getvalue()
        return written

    def entries(self):
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]

    def cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = validator_log.main([*args, "--log", str(self.log)])
        return code, out.getvalue()


class NoTextTests(LogCase):
    def test_entry_has_fixed_wording_and_no_names(self):
        self.assertTrue(self.write("WARNING: Contract does not match the recorded contract_hash.\n"))
        self.assertEqual(self.stderr, "")
        entry, = self.entries()
        self.assertEqual(entry["reason"], "Contract does not match the recorded contract_hash.")
        self.assertEqual((entry["validator"], entry["result"], entry["action"]),
                         ("contract-check", "fail", ""))
        self.assertTrue(entry["run"].startswith("2026-01-02_core-de_"))
        # Workspace, project, model-tag slot and file name are all free text.
        self.assertNotIn("zyxxy", self.log.read_text(encoding="utf-8").lower())

    def test_runtime_values_never_reach_the_log(self):
        # Real message shapes, quoted, unquoted and multi-line.
        for value in (SECRET, '"%s"' % SECRET, "'%s'" % SECRET, "“%s”" % SECRET,
                      "%s\nERROR: %s" % (SECRET, SECRET), SECRET * 40):
            for output in ("Error: File not found: %s" % value,
                           "Error: Cannot read file: %s: denied" % value,
                           "ERROR: %s" % value, value):
                with self.subTest(output=output[:60]):
                    self.write(output)
                    text = self.log.read_text(encoding="utf-8")
                    self.assertNotIn("Zyxxy", text)
                    self.assertNotIn("Qwertson", text)

    def test_filled_in_value_is_shown_as_a_slot(self):
        self.write("Error: Cannot read file: %s: denied" % SECRET)
        self.assertEqual(self.entries()[0]["reason"], "Cannot read file: [...]: [...]")

    def test_unrecognised_message_is_withheld(self):
        # The second is a recognised message on an over-long line.
        for output in ("ERROR: the %s row is wrong" % SECRET,
                       "Error: File not found: " + "x" * 3000):
            self.write(output)
            self.assertEqual(self.entries()[-1]["reason"], validator_log.WITHHELD)

    def test_value_equal_to_a_source_string_is_withheld(self):
        # The filled-in value happens to be wording that exists in the script.
        literal = "Contract does not match the recorded contract_hash."
        for output in ("ERROR: odd %s: %s" % (SECRET, literal), "ERROR: odd\n%s" % literal,
                       # A table entry, a call argument that is not a message, and a docstring.
                       "ERROR: <editorial_letter_file> | --self-test", "ERROR: controlling idea",
                       "ERROR: Keep the existing pure-utility self-test output and observable assertions."):
            with self.subTest(output=output):
                self.write(output)
                self.assertEqual(self.entries()[-1]["reason"], validator_log.WITHHELD)

    def test_second_guard_strips_quotes_and_length(self):
        for text in ('row "alpha beta" bad', "row 'alpha beta' bad", "row “alpha beta” bad",
                     "row `alpha beta` bad", 'row "alpha beta', "row 'alpha beta"):
            with self.subTest(text=text):
                self.assertNotIn("alpha", validator_log._clean(text))
        self.assertLessEqual(len(validator_log._clean("word " * 100)), 160)

    def test_unknown_validator_name_is_refused(self):
        self.assertFalse(self.write(validator=SECRET))
        self.assertFalse(self.log.exists())
        self.assertNotIn("Zyxxy", self.stderr)


class CommandTests(LogCase):
    def run_and_log(self, command, *args):
        """Run the real command, then log a failure the way the documented hook does."""
        result = subprocess.run([sys.executable, str(SCRIPTS / "validate.py"), command, *args],
                                capture_output=True, encoding="utf-8")
        written = result.returncode == 1 and self.write(
            result.stdout + "\n" + result.stderr, command, list(args))
        return result.returncode, written

    def test_strict_replacement_prose_failure_is_logged(self):
        # Not in the aggregate self-test list, but a real validator.
        letter = self.run_folder / "Zyxxy_Editorial_Letter.md"
        letter.write_text("## Must-Fix\n\nReplace the line with \"%s went to the shop and "
                          "bought seven blue widgets for the office.\"\n" % SECRET, encoding="utf-8")
        self.assertEqual(self.run_and_log("replacement-prose", str(letter)), (0, False))
        self.assertEqual(self.run_and_log("replacement-prose", str(letter), "--strict"), (1, True))
        entry, = self.entries()
        self.assertEqual(entry["validator"], "replacement-prose")
        self.assertNotEqual(entry["reason"], validator_log.WITHHELD)
        self.assertNotIn("Zyxxy", self.log.read_text(encoding="utf-8"))

    def test_commands_that_check_nothing_are_left_out(self):
        def check():
            for command in ("contract-hash", "state-lines"):
                self.assertFalse(self.write("Error: File not found: x", command))
                self.assertEqual(self.stderr, "")
        check()
        self.assertFalse(self.log.exists())
        (self.workspace / ".apodictic").rmdir()
        check()

    def test_strict_export_failure_is_logged(self):
        state = self.run_folder / "Zyxxy_Argument_State.md"
        shutil.copy(EXPORT_SOURCE, state)
        args = ("argument-aif-export", str(state), "--state-schema", "0.4.0")
        self.assertEqual(self.run_and_log(*args), (0, False))
        self.assertEqual(self.run_and_log(*args, "--strict"), (1, True))
        self.assertEqual(self.entries()[0]["validator"], "argument-aif-export")
        self.assertNotIn("Zyxxy", self.log.read_text(encoding="utf-8"))

    def other_workspace(self):
        other = self.workspace.parent / (self.workspace.name + "-other")
        self.addCleanup(shutil.rmtree, other)
        (other / ".apodictic").mkdir(parents=True)
        (other / "book").mkdir()
        (other / "book/Diagnostic_State.md").write_text("x\n", encoding="utf-8")
        return other

    def test_run_is_found_when_the_destination_is_named_last(self):
        state = self.run_folder / "Zyxxy_Argument_State.md"
        shutil.copy(EXPORT_SOURCE, state)
        out = self.project / "Argument_AIF.json"
        out.write_text("{}\n", encoding="utf-8")
        self.assertEqual(self.run_and_log("argument-aif-export", str(state), "--state-schema", "0.4.0",
                                          "--strict", "--out", str(out)), (1, True))
        self.assertTrue(self.entries()[0]["run"])

    def test_two_runs_in_one_command_leave_the_run_empty(self):
        state = self.run_folder / "Zyxxy_Argument_State.md"
        shutil.copy(EXPORT_SOURCE, state)
        out = self.project / "runs/2026-02-03_zyxxytag_audit/Argument_AIF.json"
        out.parent.mkdir()
        out.write_text("{}\n", encoding="utf-8")
        options = ("--state-schema", "0.4.0", "--strict")
        for order in ((str(state), "--out", str(out)), ("--out", str(out), str(state))):
            self.assertEqual(self.run_and_log("argument-aif-export", *order, *options), (1, True))
        self.assertEqual([entry["run"] for entry in self.entries()], ["", ""])

    def test_two_projects_in_one_command_are_not_logged(self):
        source = self.run_folder / "Zyxxy_Argument_State.md"
        shutil.copy(EXPORT_SOURCE, source)
        other = self.other_workspace()
        artifact = other / "book/Argument_AIF.json"
        artifact.write_text("{}\n", encoding="utf-8")
        self.assertEqual(self.run_and_log("argument-aif-check", str(artifact), "--source", str(source)),
                         (1, False))
        self.assertFalse(self.log.exists())
        self.assertEqual(list((other / ".apodictic").iterdir()), [])

    def test_an_input_from_an_opted_out_workspace_stops_the_log(self):
        """However the option is spelled, and though the input is in no project."""
        other = self.other_workspace()
        judgment = other / "j.json"
        judgment.write_text("not json\n", encoding="utf-8")
        options = ("--record-gate", "--expected-count", "0", "--expected-hash", "0" * 64)
        spellings = [["--judgment", str(judgment)], ["--judgment=" + str(judgment)],
                     ["--ju", str(judgment)], ["--ju=" + str(judgment)]]
        for spelling in spellings:
            call = ("argument-reconstruction-draft", str(self.project), *options, *spelling)
            self.assertEqual(self.run_and_log(*call), (1, True), spelling)
        (other / ".apodictic/validator-log-off").touch()
        for spelling in spellings:
            call = ("argument-reconstruction-draft", str(self.project), *options, *spelling)
            self.assertEqual(self.run_and_log(*call), (1, False), spelling)
        self.assertEqual(len(self.entries()), len(spellings))

    def test_a_file_name_after_the_end_of_options_is_found(self):
        (self.run_folder / "--draft.json").write_text("not json\n", encoding="utf-8")
        before = os.getcwd()
        os.chdir(self.run_folder)
        try:
            self.assertEqual(self.run_and_log("argument-aif-check", "--", "--draft.json"), (1, True))
        finally:
            os.chdir(before)


class NeverFailTests(LogCase):
    def test_write_error_is_swallowed_and_reported_once(self):
        self.log.mkdir()  # opening a folder for append fails on every platform
        self.assertFalse(self.write())
        self.assertEqual(len(self.stderr.splitlines()), 1)
        self.assertNotIn("Zyxxy", self.stderr)
        self.assertFalse(self.write())
        self.assertEqual(self.stderr, "")

    def test_odd_arguments_do_not_raise(self):
        for args in ([], None, ["\0"], [None], ["--strict"], 7):
            with self.subTest(args=args), contextlib.redirect_stderr(io.StringIO()):
                self.assertFalse(validator_log.log_failure("gate", args, None))

    def test_outside_a_project_nothing_is_logged(self):
        loose = self.workspace / "loose.md"
        loose.write_text("widget\n", encoding="utf-8")
        self.assertFalse(self.write(args=[str(loose)]))
        self.assertEqual(self.stderr, "")

    def test_log_is_never_kept_inside_the_project(self):
        (self.workspace / ".apodictic").rename(self.project / ".apodictic")
        if validator_log._find_workspace(self.workspace) is not None:
            self.skipTest("a real workspace exists above the temporary folder")
        nested = self.project / "notes/runs" / RUN
        nested.mkdir(parents=True)
        self.assertFalse(self.write())
        self.assertFalse(self.write(args=[str(nested)]))
        self.assertEqual(list((self.project / ".apodictic").iterdir()), [])


class OptOutTests(LogCase):
    def test_environment_variable(self):
        os.environ["APODICTIC_VALIDATOR_LOG"] = "off"
        # Looking a path up could reach for a network share.
        with mock.patch.object(Path, "resolve") as resolve, mock.patch.object(Path, "exists") as exists:
            self.assertFalse(self.write())
        resolve.assert_not_called()
        exists.assert_not_called()
        self.assertFalse(self.log.exists())

    def test_file(self):
        (self.workspace / ".apodictic/validator-log-off").touch()
        self.assertFalse(self.write())
        self.assertFalse(self.log.exists())


class CliTests(LogCase):
    def test_mark_then_summary(self):
        for validator in ("contract-check", "contract-check", "gate"):
            self.write(validator=validator)
        self.assertEqual(self.cli("mark", "1", "fixed")[0], 0)
        self.assertEqual(self.cli("mark", "3", "false alarm")[0], 0)
        self.assertEqual([(e["result"], e["action"]) for e in self.entries()],
                         [("fail", "fixed"), ("fail", ""), ("false alarm", "false alarm")])
        with open(self.log, "a", encoding="utf-8") as log:
            log.write("not json\n")
        code, out = self.cli("summary")
        self.assertEqual(code, 0)
        rows = {line.split()[0]: line.split()[1:] for line in out.splitlines()}
        # total, fixed, false alarm, ignored, unmarked
        self.assertEqual(rows["contract-check"], ["2", "1", "0", "0", "1"])
        self.assertEqual(rows["gate"], ["1", "0", "1", "0", "0"])
        self.assertEqual(rows["all"], ["3", "1", "1", "0", "1"])
        self.assertIn("Unmarked lines: 2\n", out)
        self.assertIn("skipped: 1", out)

    def test_cut_off_last_line_does_not_swallow_the_next_entry(self):
        self.log.write_bytes(b'{"validator": "gate", "act')
        self.write()
        lines = self.log.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 2)
        self.assertEqual(json.loads(lines[1])["validator"], "contract-check")

    def test_bad_mark_changes_nothing(self):
        self.write()
        before = self.log.read_bytes()
        for args, code in ((("mark", "9", "fixed"), 1), (("mark", "0", "fixed"), 1),
                           (("mark", "1", SECRET), 2), (("mark", "x", "fixed"), 2),
                           (("mark", "1", "--"), 2)):
            with self.subTest(args=args):
                self.assertEqual(self.cli(*args)[0], code)
        self.assertEqual(self.log.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
