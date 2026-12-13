// The "queue commands behind a not-yet-loaded gate" logic (flyout embedding,
// handoff study_3d_flyout), pulled out of app.js so its settle-on-failure
// behavior (handoff annotate_load_gate_settles_on_failure) is testable
// without a DOM.
//
// A queued command must not `await` a gate that only ever resolves: if
// loadAll() fails partway through, every command already queued -- and any
// that arrives before a reload -- has to fail loudly naming the load error,
// the same way the deliberate loaded-but-empty case already does via
// markLoaded(). This file is the DOM-free half of that contract; app.js owns
// the two call sites that settle the gate and the postMessage reply shape.
(function (AA) {
  "use strict";

  function ExecQueue() {
    var resolveGate, rejectGate;
    this._gate = new Promise(function (resolve, reject) {
      resolveGate = resolve;
      rejectGate = reject;
    });
    // A gate rejected before anything is queued (nothing has attached a
    // handler yet) would otherwise be an unhandled rejection -- harmless here
    // since every queued command still sees the same rejection independently.
    this._gate.catch(function () {});
    this._resolveGate = resolveGate;
    this._rejectGate = rejectGate;
    this._chain = Promise.resolve();
    // Entries queued and not yet settled, and who waits for there to be
    // none (whenIdle).
    this._pending = 0;
    this._idle = [];
  }

  // The loaded-but-empty path's call: deliberate, never an error.
  ExecQueue.prototype.markLoaded = function () {
    this._resolveGate();
  };

  // Settle the gate WITH the load error, so every already-queued command (and
  // any that arrives before a reload) fails loudly naming it, instead of
  // hanging on `await` forever.
  ExecQueue.prototype.markLoadFailed = function (err) {
    this._rejectGate(err);
  };

  // Queue `run` behind the gate and behind every command queued before it, in
  // arrival order. Resolves to {ok: true, result} or {ok: false, error} --
  // never rejects, so a caller needs no try/catch of its own per command.
  ExecQueue.prototype.enqueue = function (run) {
    var gate = this._gate;
    var self = this;
    this._pending++;
    this._chain = this._chain.then(function () {
      return gate.then(
        function () {
          return Promise.resolve().then(run).then(
            function (result) { return { ok: true, result: result }; },
            function (err) { return { ok: false, error: err }; }
          );
        },
        function (err) { return { ok: false, error: err }; }
      );
    }).then(function (outcome) {
      self._pending--;
      if (!self._pending) self._idle.splice(0).forEach(function (wake) { wake(); });
      return outcome;
    });
    return this._chain;
  };

  // Resolves once nothing queued is waiting or running -- at once when the
  // queue is empty. Work done OUTSIDE the queue that gives way to what the
  // page posts awaits this between its own steps: the faint context parts
  // `isolate parts` loads after it has answered (app.js's loadScopeContext),
  // so a light posted meanwhile is drawn before the next part starts (handoff
  // the_pane_answers_a_hover_while_it_opens).
  ExecQueue.prototype.busy = function () {
    return this._pending > 0;
  };

  ExecQueue.prototype.whenIdle = function () {
    if (!this._pending) return Promise.resolve();
    var idle = this._idle;
    return new Promise(function (resolve) { idle.push(resolve); });
  };

  // Run `run` once the gate opens, NOT behind what was queued before it:
  // an identity write (AA.IDENTITY_WRITE_VERBS) waited behind the pane
  // opening its model -- `isolate` loads every part in one entry, 5-30 s --
  // and a write needs the record, not the scene (handoff a_bind_on_the_
  // pitch_plate_writes_in_seconds_and_says_so_while_it_waits). Same settled
  // shape as enqueue; writes stay one at a time by their own flag.
  ExecQueue.prototype.runAfterLoad = function (run) {
    return this._gate.then(
      function () {
        return Promise.resolve().then(run).then(
          function (result) { return { ok: true, result: result }; },
          function (err) { return { ok: false, error: err }; }
        );
      },
      function (err) { return { ok: false, error: err }; }
    );
  };

  AA.ExecQueue = ExecQueue;
  // The longest a context part waits for the frame's thread to be idle
  // before it loads anyway (requestIdleCallback's timeout): a page that is
  // never idle still gets its context, a part every quarter second at most.
  AA.CONTEXT_IDLE_TIMEOUT_MS = 250;
  // How many context parts load together between two turns of the page.
  AA.CONTEXT_BATCH = 4;
})(window.AnnotateApp = window.AnnotateApp || {});
