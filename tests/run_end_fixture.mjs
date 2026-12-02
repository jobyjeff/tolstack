// The smallest run there is, for tests/test_browser_runner.py to end in each way a
// runner ends and then read what it said and what it wrote. No Chrome, no slot.
//
//   node tests/run_end_fixture.mjs <how>
//
// It begins a run of three suites (A, B, C), finishes A, enters B, and then:
//
//   throw    throws, uncaught
//   reject   rejects a promise nobody awaits
//   exit     process.exit(3) from inside the suite
//   noted    notes why and ends with the exit code set, as a runner's own catch does
//   signal   prints READY and waits to be sent Ctrl-Break
//   kill     kills itself outright (TerminateProcess: no handler can run)
//   finish   finishes B and C and ends normally: nothing to say, no `partial` row
//   moved    commits in FIXTURE_ROOT mid-run, then writes a whole-run row
//
// DISPATCH_SUITE_TIMES names the ledger, FIXTURE_ROOT the git checkout whose tree
// the row names.
import { execFileSync } from "node:child_process";
import { beginRun, appendLedgerRow, noteEndReason } from "../scripts/browser_runner.mjs";

const HOW = process.argv[2];
const ROOT = process.env.FIXTURE_ROOT;
const run = beginRun({
  command: "node run_end_fixture.mjs", planned: ["A", "B", "C"], slotWaitS: 7, root: ROOT,
  extra: { scope: "fixture" } });

run.enter("A");
run.leave({ suite: "A", checks: 2, seconds: 0.1 });
run.enter("B");

if (HOW === "throw") {
  // From a timer: a throw at module top level surfaces as a rejection, not this.
  setTimeout(() => { throw new Error("boom in B"); }, 0);
  await new Promise((resolve) => setTimeout(resolve, 5000));
} else if (HOW === "reject") {
  Promise.reject(new Error("nobody awaited this"));
  await new Promise((resolve) => setTimeout(resolve, 5000));
} else if (HOW === "exit") {
  process.exit(3);
} else if (HOW === "noted") {
  noteEndReason("an error outside any suite's own catch: the page closed");
  process.exitCode = 1;
} else if (HOW === "signal") {
  console.log("READY");
  setInterval(() => {}, 1000);
} else if (HOW === "kill") {
  process.kill(process.pid, "SIGKILL");
  await new Promise((resolve) => setTimeout(resolve, 5000));
} else if (HOW === "finish") {
  run.leave({ suite: "B", checks: 1, seconds: 0.1 });
  run.enter("C");
  run.leave({ suite: "C", checks: 1, seconds: 0.1 });
  run.finish();
} else if (HOW === "moved") {
  execFileSync("git", ["-C", ROOT, "-c", "user.name=t", "-c", "user.email=t@t",
    "commit", "--allow-empty", "-m", "a commit made while the suites ran"]);
  run.leave({ suite: "B", checks: 1, seconds: 0.1 });
  run.finish();
  appendLedgerRow({ tier: "merge", seconds: 1, command: "node run_end_fixture.mjs",
    identity: run.identity, root: ROOT });
} else {
  console.error(`usage: node tests/run_end_fixture.mjs <throw|reject|exit|noted|signal|kill|finish|moved>`);
  process.exit(2);
}
