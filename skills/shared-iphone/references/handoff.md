# Handoff details

## Messages and waiting

Discover `list_threads`, `read_thread`, `send_message_to_thread`, and `wait_threads` when provided by the host. Use the real chat IDs and host IDs. Listing a chat is not reading its user instructions.

The initiating user must authorize messages to the identified peer. Include the protocol path, device key, shared helper, source chat ID, and a narrow request to join. A newcomer registers its own chat identity before requesting the phone. Preserve prior pauses and task boundaries: joining does not create or restart unrelated tests.

The coordinator checks the actual shared record and acknowledgment before reporting that coordination is active. When an idle peer has queued, an authorized handoff message can wake it. Prefer a compact `wait_threads` snapshot for task completion/attention; the shared file is authoritative for ownership. If messaging is unavailable or unauthorized, participants can use the record and explicit user-mediated notification. Do not promise unattended wakeups or arbitration the environment does not provide.

A handoff notice states: phone released, app/page/level left visible, pending dialogs, recording stopped and files verified, and who is next. A notice is not a lease. A recipient must claim successfully. Completion of a peer's Codex turn does not prove its captures stopped or its phone lease was released.

## Recording

Record only while holding the device lease. Stop recording before another task changes apps or before authentication/human takeover; otherwise unrelated apps or private screens can enter the recording.

Register long-lived or on-device recording work with `capture-begin`, then stop it through its owning tool. Verify the expected artifact exists, is readable, and contains the intended scene before `capture-end --verified`. With a registered local PID, the helper refuses capture-end while that process exists; handle PID reuse by checking the owning process rather than killing an unrelated process.

Use bounded segments when the recorder discards files on interruption. In the observed macOS `screencapture` workflow, natural `-V` completion saved the MOV while interrupting a long recording discarded it. Check the current recorder's actual behavior before relying on a stop signal. Do not generalize a single recorder's behavior to every recording tool.

A PID is optional for a system/on-device recorder, but stopping and verifying remain required. Registering captures is cooperative, so a zero-length captures list is not proof that an unregistered recorder is off. Check your own background jobs before release. Do not terminate another participant's recorder by name or port.

If the recorder has stopped but failed to save valid output, finalize honestly with `capture-end --owner OWNER --lease LEASE --capture-id ID --failed --evidence EVIDENCE`. First confirm that its recording process and background capture jobs have stopped; record the exit status, log or artifact findings, and the checks establishing stopped recording in `EVIDENCE`. A registered live PID still blocks this path. For a recorder without a registered PID, the caller must establish stopped recording through its owning tool/process evidence. The helper requires nonempty evidence and logs the capture details with `outcome: failed`; it does not require an artifact or manufacture one. Preserve existing files and logs, and report the missing or invalid output at handoff. `--failed` and `--verified` are mutually exclusive. Neither completion path replaces stopping the recorder.

## Runtime state and commands

Default runtime: `~/.codex/shared-resources/DEVICE_KEY/` (independent of `CODEX_HOME`). `state.json` contains participants, the current owner and lease ID, FIFO queue, captures, and last release. `events.jsonl` is a local coordination log. State files stay outside game repositories and are not skill-memory updates.

Run the helper by its installed absolute path. Append `--device KEY` consistently for a non-default device. `--directory` is for an existing agreed runtime location or an isolated test directory; changing it creates a separate lock and must not bypass the real phone's record.

```text
phone_lock.py status
phone_lock.py register --owner THREAD_ID --thread-id THREAD_ID --title TITLE --host local
phone_lock.py request --owner THREAD_ID
phone_lock.py claim --owner THREAD_ID --note TASK_SLICE
phone_lock.py check --owner THREAD_ID --lease RETURNED_LEASE_ID
phone_lock.py capture-begin --owner THREAD_ID --lease RETURNED_LEASE_ID --capture-id ID --pid PID --artifact FILE
phone_lock.py capture-end --owner THREAD_ID --lease RETURNED_LEASE_ID --capture-id ID --verified
phone_lock.py release --owner THREAD_ID --lease RETURNED_LEASE_ID --note CHECKPOINT
phone_lock.py request --owner THREAD_ID
```

Use `python3` to run the script. A rejected operation exits 2 and returns `ok: false`; stop the dependent phone operation. Cancel removes only the caller's waiting entry. Check, release and capture operations require the expected lease ID; a missing or stale ID is rejected. Only the owner with that matching lease can release or edit capture records. Registration neither grants the phone nor changes queue order.

## Abandoned owner

Keep the lease until there is evidence of stopped input/capture and a checkpoint, or the human explicitly settles the handoff. Contact the owner through authorized tools, inspect its task state and its known recorder state, and ask the user when unresolved. Record the evidence and agreed recovery before a narrowly scoped state repair under `guard.lock`. Silence or a time budget is insufficient. The script intentionally omits an automatic force-release path.

## Clients

OpenAI documents standalone skills for Codex App, CLI and IDE extension, including Codex inside VS Code/Cursor. Current documented user-scope discovery is `~/.agents/skills/`, with symlinked skill directories supported. Older/local clients can also expose other global roots; verify discovery rather than assuming one path works everywhere. Use one maintained source instead of copying skills into diverging trees.

Cross-client exclusion depends on every participant running the same helper against the same physical-device record. Missing phone tools, filesystem write permissions or inter-chat tools must be reported separately. A skill file does not supply those capabilities.

Observed validation for this installation: local Codex CLI 0.169.0 `skills/list` discovered the two skills; local multi-process tests covered three-way exclusion, FIFO handoff, stale leases and recording guards. Two desktop chats completed an actual phone handoff. VS Code/Cursor phone-control integration and remote/container coordination were not end-to-end tested. These are installation observations, not universal client guarantees.

Primary documentation: https://learn.chatgpt.com/docs/build-skills#where-to-save-skills and https://learn.chatgpt.com/docs/ide . Recheck when client behavior or discovery paths change.
