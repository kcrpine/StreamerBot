from __future__ import annotations

import unittest

from tests.deployment.bash_sandbox import (
    BashSandbox,
    ROOT,
    deployment_scripts_present,
    flock_available,
    find_bash,
)


@unittest.skipUnless(find_bash(), "bash is required")
@unittest.skipUnless(
    deployment_scripts_present("auto_updater.sh"),
    "auto_updater.sh is not present; host-only test skipped",
)
class AutoUpdaterRuntimeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.sandbox = BashSandbox()
        self._install_external_shims()

    def tearDown(self) -> None:
        self.sandbox.close()

    def _install_external_shims(self) -> None:
        self.sandbox.shim(
            "git",
            """
case "$*" in
  "config "*) exit 0 ;;
  "rev-parse --abbrev-ref HEAD") echo "${TEST_BRANCH:-stable}" ;;
  "rev-parse HEAD") echo "${TEST_LOCAL_HASH:-same}" ;;
  "ls-remote "*) echo "${TEST_REMOTE_HASH:-same} refs/heads/stable" ;;
  "merge-base --is-ancestor "*) exit "${TEST_IS_ANCESTOR:-1}" ;;
  "diff --name-only "*) echo bot/__init__.py ;;
esac
""",
        )
        self.sandbox.shim(
            "docker",
            """
if [ "${1:-}" = image ] || [ "${1:-}" = run ]; then exit 0; fi
if [ "${1:-}" = inspect ]; then echo "${TEST_RUNNING_HASH:-same}"; exit 0; fi
exit 0
""",
        )
        self.sandbox.shim(
            "curl",
            '[ "${TEST_HEALTH:-fail}" = "ok" ]',
        )
        self.sandbox.shim("sudo", 'exec "$@"')
        self.sandbox.shim("sleep", ":")

    def _one_cycle_script(self) -> str:
        source = (ROOT / "auto_updater.sh").read_text(encoding="utf-8")
        source = source.replace(
            "RECOVERY_FAILURES=0\nNEXT_RECOVERY_AT=0",
            'RECOVERY_FAILURES=${TEST_RECOVERY_FAILURES:-0}\n'
            'NEXT_RECOVERY_AT=${TEST_NEXT_RECOVERY_AT:-0}',
            1,
        )
        source = source.replace("while true; do", "for _test_cycle in 1; do", 1)
        source += '\necho "state=$RECOVERY_FAILURES:$NEXT_RECOVERY_AT"\n'
        script = self.sandbox.root / "auto-updater-one-cycle.sh"
        script.write_text(source, encoding="utf-8")
        script.chmod(0o755)
        update = self.sandbox.root / "update.sh"
        update.write_text(
            "#!/usr/bin/env bash\n"
            'echo "update AUTO_UPDATE=${AUTO_UPDATE:-}" >> "$TEST_TRACE"\n'
            'exit "${TEST_UPDATE_EXIT:-0}"\n',
            encoding="utf-8",
        )
        update.chmod(0o755)
        self.sandbox.copy("update_channel.sh")
        return script.name

    def _backoff_harness(self) -> str:
        source = (ROOT / "auto_updater.sh").read_text(encoding="utf-8")
        functions = source[source.index("reset_recovery_backoff() {") :]
        functions = functions[: functions.index("while true; do")]
        script = self.sandbox.root / "backoff-harness.sh"
        script.write_text(
            "#!/usr/bin/env bash\n"
            "RECOVERY_BACKOFFS=(20 40 80 160 300)\n"
            "RECOVERY_FAILURES=0\nNEXT_RECOVERY_AT=0\n"
            + functions
            + "\n"
            + "schedule_recovery_retry; echo first=$RECOVERY_FAILURES:$NEXT_RECOVERY_AT\n"
            + "schedule_recovery_retry; echo second=$RECOVERY_FAILURES:$NEXT_RECOVERY_AT\n"
            + "schedule_recovery_retry; echo third=$RECOVERY_FAILURES:$NEXT_RECOVERY_AT\n"
            + "schedule_recovery_retry; schedule_recovery_retry; schedule_recovery_retry\n"
            + "echo capped=$RECOVERY_FAILURES:$NEXT_RECOVERY_AT\n"
            + "reset_recovery_backoff; echo reset=$RECOVERY_FAILURES:$NEXT_RECOVERY_AT\n",
            encoding="utf-8",
        )
        script.chmod(0o755)
        return script.name

    def test_failed_recovery_uses_exponential_backoff_and_reset_clears_it(self) -> None:
        self.sandbox.shim(
            "date", '[ "${1:-}" = +%s ] && echo 1000 || echo test-date'
        )

        result = self.sandbox.run([self._backoff_harness()])

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("first=1:1020", result.stdout)
        self.assertIn("second=2:1040", result.stdout)
        self.assertIn("third=3:1080", result.stdout)
        self.assertIn("capped=6:1300", result.stdout)
        self.assertIn("reset=0:0", result.stdout)

    def test_healthy_bridge_resets_existing_backoff(self) -> None:
        result = self.sandbox.run(
            [self._one_cycle_script()],
            env={
                "TEST_HEALTH": "ok",
                "TEST_RECOVERY_FAILURES": "4",
                "TEST_NEXT_RECOVERY_AT": "9999999999",
            },
        )

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("state=0:0", result.stdout)
        self.assertFalse(self.sandbox.trace.exists())

    @unittest.skipUnless(
        flock_available(), "flock does not exclude a second holder on this host"
    )
    def test_git_update_runs_even_while_recovery_is_backed_off(self) -> None:
        result = self.sandbox.run(
            [self._one_cycle_script()],
            env={
                "TEST_HEALTH": "fail",
                "TEST_LOCAL_HASH": "old",
                "TEST_REMOTE_HASH": "new",
                "TEST_RUNNING_HASH": "old",
                "TEST_NEXT_RECOVERY_AT": "9999999999",
            },
        )

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(
            "update AUTO_UPDATE=true\n", self.sandbox.trace.read_text()
        )
        self.assertIn("New version detected", result.stdout)

    def test_busy_update_is_not_counted_as_recovery_failure(self) -> None:
        result = self.sandbox.run(
            [self._one_cycle_script()],
            env={"TEST_HEALTH": "fail", "TEST_UPDATE_EXIT": "75"},
        )

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(
            "update AUTO_UPDATE=true\n", self.sandbox.trace.read_text()
        )
        self.assertIn("owns the lock", result.stdout)
        self.assertNotIn("recovery failed", result.stdout.lower())
        self.assertIn("state=0:0", result.stdout)

    def test_an_unwritable_log_stops_the_watcher_instead_of_updating(self) -> None:
        """journald restarting leaves our stdout with no reader. update.sh
        inherits it, docker build cancels on its first write, and the update
        then failed every five minutes for days without a line in the log.
        /dev/full fails every write the same way a reader-less stream does."""
        script = self._one_cycle_script()
        result = self.sandbox.run(
            ["-c", f"bash ./{script} >/dev/full"],
            env={
                "TEST_HEALTH": "ok",
                "TEST_LOCAL_HASH": "new",
                "TEST_REMOTE_HASH": "new",
                "TEST_RUNNING_HASH": "old",
            },
        )

        self.assertEqual(1, result.returncode, result.stderr)
        self.assertFalse(self.sandbox.trace.exists())

    def test_a_channel_switch_never_moves_a_server_backwards(self) -> None:
        """Checked out on main, following stable, and stable's tip is an
        ancestor of what runs: that is a switch waiting for a release."""
        result = self.sandbox.run(
            [self._one_cycle_script()],
            env={
                "TEST_HEALTH": "ok",
                "TEST_BRANCH": "main",
                "TEST_LOCAL_HASH": "newer",
                "TEST_REMOTE_HASH": "release",
                "TEST_RUNNING_HASH": "newer",
                "TEST_IS_ANCESTOR": "0",
            },
        )

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertFalse(self.sandbox.trace.exists(), result.stdout)
        self.assertIn("older than the code running here", result.stdout)

    @unittest.skipUnless(
        flock_available(), "flock does not exclude a second holder on this host"
    )
    def test_a_channel_switch_forward_updates(self) -> None:
        result = self.sandbox.run(
            [self._one_cycle_script()],
            env={
                "TEST_HEALTH": "ok",
                "TEST_BRANCH": "main",
                "TEST_LOCAL_HASH": "old",
                "TEST_REMOTE_HASH": "release",
                "TEST_RUNNING_HASH": "old",
                "TEST_IS_ANCESTOR": "1",
            },
        )

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual("update AUTO_UPDATE=true\n", self.sandbox.trace.read_text())
        self.assertIn("branch stable", result.stdout)

    @unittest.skipUnless(
        flock_available(), "flock does not exclude a second holder on this host"
    )
    def test_the_latest_channel_follows_main(self) -> None:
        (self.sandbox.root / "update_channel.env").write_text(
            "STREAMERBOT_CHANNEL=latest\n", encoding="utf-8"
        )
        result = self.sandbox.run(
            [self._one_cycle_script()],
            env={
                "TEST_HEALTH": "ok",
                "TEST_BRANCH": "main",
                "TEST_LOCAL_HASH": "old",
                "TEST_REMOTE_HASH": "new",
                "TEST_RUNNING_HASH": "old",
            },
        )

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("branch main", result.stdout)


if __name__ == "__main__":
    unittest.main()
