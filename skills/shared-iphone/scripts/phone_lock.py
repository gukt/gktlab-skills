#!/usr/bin/env python3
"""Cooperative FIFO phone leases shared by local Codex chats. No device input is sent."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import time
import uuid
from datetime import datetime


def now():
    return datetime.now().astimezone().isoformat()


def run():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['status', 'register', 'join', 'request', 'claim', 'check', 'release', 'cancel', 'capture-begin', 'capture-end'])
    p.add_argument('--owner', help='This chat thread ID; existing registered aliases also work')
    p.add_argument('--thread-id')
    p.add_argument('--host', default='local')
    p.add_argument('--title', default='')
    p.add_argument('--device', default='iphone-primary')
    p.add_argument('--directory', type=Path, help='Explicit existing runtime directory, or isolated test directory')
    p.add_argument('--lease', help='Expected lease ID for action/check/release/capture calls')
    p.add_argument('--note', default='')
    p.add_argument('--capture-id')
    p.add_argument('--pid', type=int)
    p.add_argument('--artifact')
    completion = p.add_mutually_exclusive_group()
    completion.add_argument('--verified', action='store_true', help='Caller has verified capture finalized and saved')
    completion.add_argument('--failed', action='store_true', help='Caller has confirmed recording stopped but output failed; requires --evidence')
    p.add_argument('--evidence', help='Failure evidence: stopped recorder status and output/log findings')
    a = p.parse_args()
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.-]{0,63}', a.device):
        p.error('device must be a stable safe resource key')
    if a.pid is not None and a.pid <= 0:
        p.error('pid must be a positive process ID')
    if a.action != 'status' and not a.owner:
        p.error('--owner is required')
    base = Path.home() / '.codex' / 'shared-resources'
    root = a.directory or base / a.device
    root.mkdir(parents=True, exist_ok=True)
    with (root / 'guard.lock').open('a+') as guard:
        fcntl.flock(guard, fcntl.LOCK_EX)
        file = root / 'state.json'
        state = json.loads(file.read_text()) if file.exists() else {
            'schema': 2, 'device': a.device, 'participants': {}, 'owner': None, 'queue': [], 'captures': [], 'updated_at': now()
        }
        participants = state['participants']
        actor = a.owner
        if actor is not None and actor not in participants:
            actor = next((k for k, v in participants.items() if v.get('thread_id') == a.owner and v.get('host', 'local') == a.host), a.owner)
        held = state.get('owner')
        own = bool(held and held['key'] == actor)
        lease_matches = not a.lease or bool(held and held.get('lease_id') == a.lease)
        ok, reason, changed = True, '', False
        capture_completion = None
        action = a.action

        def reject(message):
            nonlocal ok, reason
            ok, reason = False, message

        if action in ('register', 'join'):
            if actor not in participants:
                thread_id = a.thread_id
                duplicate = next((k for k, v in participants.items() if thread_id and v.get('thread_id') == thread_id and v.get('host', 'local') == a.host), None)
                if duplicate:
                    reject('thread_already_registered_as:' + duplicate)
                else:
                    participants[actor] = {'thread_id': thread_id, 'host': a.host, 'title': a.title or thread_id, 'joined': True, 'joined_at': now()}
                    changed = True
            else:
                participants[actor]['joined'] = True
                participants[actor]['joined_at'] = now()
                if a.title:
                    participants[actor]['title'] = a.title
                changed = True
        elif action != 'status' and (actor not in participants or not participants[actor].get('joined')):
            reject('register_after_reading_protocol_first')
        elif action == 'request':
            if own:
                reason = 'already_owner'
            elif actor not in state['queue']:
                state['queue'].append(actor)
                changed = True
        elif action == 'claim':
            if held:
                if own and lease_matches:
                    reason = 'already_owner'
                else:
                    reject('owned_by_other_chat_or_stale_lease')
            elif state['queue'] and state['queue'][0] != actor:
                reject('another_chat_is_next')
            else:
                if actor in state['queue']:
                    state['queue'].remove(actor)
                state['owner'] = {'key': actor, **participants[actor], 'lease_id': uuid.uuid4().hex, 'claimed_at': now(), 'claimed_unix': time.time(), 'note': a.note}
                changed = True
        elif action in ('check', 'release', 'capture-begin', 'capture-end'):
            if not a.lease:
                reject('expected_lease_required')
            elif not own or not lease_matches:
                reject('not_owner_or_stale_lease')
            elif action == 'check':
                reason = 'owner_verified'
            elif action == 'release':
                if state.get('captures'):
                    reject('finish_and_verify_registered_captures_first')
                else:
                    state['last_release'] = {'owner': actor, 'at': now(), 'note': a.note}
                    state['owner'] = None
                    changed = True
            elif action == 'capture-begin':
                if not a.capture_id:
                    reject('capture_id_required')
                elif any(c['id'] == a.capture_id for c in state.get('captures', [])):
                    reject('capture_id_already_registered')
                else:
                    state.setdefault('captures', []).append({'id': a.capture_id, 'owner': actor, 'pid': a.pid, 'artifact': str(Path(a.artifact).expanduser().resolve()) if a.artifact else None, 'at': now()})
                    changed = True
            elif action == 'capture-end':
                capture = next((c for c in state.get('captures', []) if c['id'] == a.capture_id and c['owner'] == actor), None)
                if not capture or not (a.verified or a.failed):
                    reject('known_capture_and_verified_finalization_required')
                elif a.failed and not (a.evidence and a.evidence.strip()):
                    reject('capture_failure_evidence_required')
                else:
                    active = False
                    if capture.get('pid'):
                        try:
                            os.kill(capture['pid'], 0)
                            active = True
                        except ProcessLookupError:
                            pass
                        except PermissionError:
                            active = True
                    if active:
                        reject('capture_process_still_exists')
                    elif a.verified and capture.get('artifact') and not Path(capture['artifact']).is_file():
                        reject('capture_artifact_missing')
                    else:
                        capture_completion = {**capture, 'outcome': 'failed' if a.failed else 'verified', 'ended_at': now()}
                        if a.failed:
                            capture_completion['evidence'] = a.evidence.strip()
                        state['captures'].remove(capture)
                        changed = True
        elif action == 'cancel':
            if actor in state['queue']:
                state['queue'].remove(actor)
                changed = True
        if changed:
            state['schema'] = 2
            state.setdefault('device', a.device)
            state.setdefault('captures', [])
            state['updated_at'] = now()
            temp = file.with_name('state.' + str(os.getpid()) + '.tmp')
            temp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + '\n')
            os.replace(temp, file)
            with (root / 'events.jsonl').open('a') as events:
                event = {'at': now(), 'action': action, 'by': actor, 'note': a.note, 'owner': state['owner'], 'queue': state['queue']}
                if capture_completion:
                    event['capture_completion'] = capture_completion
                events.write(json.dumps(event, ensure_ascii=False) + '\n')
        held = state.get('owner')
        elapsed = round(time.time() - held['claimed_unix'], 1) if held else 0
        result = {'ok': ok, 'reason': reason, 'device': state.get('device', a.device), 'actor': actor, 'owner': held, 'queue': state['queue'], 'participants': participants, 'captures': state.get('captures', []), 'held_seconds': elapsed, 'yield_requested': bool(held and state['queue'] and elapsed >= 180), 'last_release': state.get('last_release')}
        print(json.dumps(result, ensure_ascii=False))
        return 0 if ok else 2


if __name__ == '__main__':
    raise SystemExit(run())
