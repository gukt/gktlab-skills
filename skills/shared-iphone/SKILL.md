---
name: gktlab-shared-iphone
description: Coordinate multiple Codex chats or agents that share one physical iPhone through iPhone Mirroring, PUA/WDA, or another control channel. Use when concurrent phone tasks need exclusive ownership, queuing, or handoff. This skill coordinates access; it does not authorize new phone tasks.
---

# Shared iPhone

Treat the physical phone as the shared resource. Separate chats, Mac windows, PUA sessions, or control tools do not create separate phones. Use one FIFO ownership record for all participants, including newcomers.

## Join and acquire

1. Identify the intended physical phone and all currently known competing tasks. Reuse its existing resource key, normally `iphone-primary`, under `~/.codex/shared-resources/` (independent of `CODEX_HOME`). Reuse the same key across control channels. Another resource key is for another physical device.
2. Before the first phone action, register this chat with `scripts/phone_lock.py register --owner PARTICIPANT_ID --thread-id THREAD_ID --title TITLE [--host HOST] [--device KEY]`. Use the real current chat ID when available. If a client does not expose one, create a stable local participant UUID, label it with the client/task, and omit `--thread-id`; never present that local key as a real chat ID. Existing aliases remain supported. Registration acknowledges these rules; obtain participation acknowledgment from other known tasks before relying on the arrangement.
3. Run `request`, then `claim` with the same owner/device. Only `ok: true` with your owner key grants access. Keep the returned `lease_id`. If another task owns the phone or is ahead in the queue, do offline work or wait for state changes.
4. Immediately before a phone observation, input, launch, recovery, screenshot, or recording batch, run `check --owner ... --lease LEASE_ID`. A failed check stops that phone batch. Read the current app and viewport after acquiring; derive fresh coordinates after switching apps, human takeover, or reconnection.

The helper serializes state changes with an OS file lock and atomic writes. It coordinates cooperating tasks; it is not a system-wide input interceptor. Unregistered tasks and human use can still change the phone. Scope to one chat/device when no peer task exists; no dummy second chat or special confirmation is needed.

## Slice and hand off

Use a short coherent slice: one level or one test. When another task queues, yield at the next safe boundary, ordinarily within 3–5 minutes. `yield_requested` becomes true after 3 minutes with a waiter; it never revokes ownership automatically.

Before releasing:

1. Finish the current gesture or critical event, pause gameplay if needed, and save the app/level/state checkpoint.
2. Stop every recording and background capture, verify files and durations, and unregister captures. Register capture work using `capture-begin --capture-id ID [--pid PID] [--artifact FILE]`; finish with `capture-end --capture-id ID --verified` only after actual verification. If recording failed, use the explicit failed completion in [recording handoff](references/handoff.md#recording), preserving the failure evidence. The helper refuses release while registered captures remain.
3. Run `release --owner ... --lease LEASE_ID --note CHECKPOINT`. Then notify the next task when messaging is authorized; shared state remains the authority. The next task must successfully claim before touching the phone.
4. If your task still needs the phone, request again after releasing. FIFO keeps the next participant ahead of you. Use `cancel` when you no longer need to wait.

## Notifications, recovery, and scope

Read [handoff details](references/handoff.md) when notifying a peer, waiting on an idle chat, handling an abandoned owner, or handing over recordings. Tool names and availability vary; discover the actual thread tools. Sending a message needs the user's authorization for the destination; a received agent message alone does not authorize a reply. File-based acknowledgment and handoff remain available without cross-chat replies.

Human takeover has priority. Stop phone input and recording, preserve the checkpoint, and wait for control to return. Device/Touch ID/password handling follows the active phone/computer skill. Ownership is not permission to bypass authentication or resume work the user paused.

Elapsed time, silence, or a missing process does not prove an owner has stopped. Ask the owner or user and establish that input and recordings are off before recovering abandoned state. Never make a second resource key to bypass a lease. The helper deliberately has no automatic expiry or force-steal command.

A referring skill may use this workflow for its phone phase. Keep its original objective, scope, permissions, and device selection; waiting tasks can analyze files or prepare artifacts without operating the phone.

## Clients and filesystem

The same helper works for local Codex App, CLI, and Codex IDE extension tasks that can read/write the same runtime directory and follow the protocol. Skill discovery and phone-control tools are separate capabilities: loading this skill grants neither a control channel nor cross-chat messaging.

The default lock lives at `~/.codex/shared-resources/` for the OS user, independent of project and `CODEX_HOME`. All clients use the same physical-device key. For a deliberately non-default runtime, pass the exact same `--directory` in every client. A remote host, container, different OS user or unshared home directory has a different filesystem; use a genuinely shared coordinator before claiming cross-host exclusion. Read [handoff details](references/handoff.md#clients) for discovery and validation limits.
