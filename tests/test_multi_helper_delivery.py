"""E07: deterministic two-helper/two-provider delivery, entirely in temporary folders."""
import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
from unittest.mock import patch

import simcore
from simcore import Client, clients, tick, check
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'epu-discord'))
import epu_core as core
import shared_bridge as bridge

GUILD = 'E Pluribus Unum'
simcore.ROSTER += [('Ana Stone', 'Officer', 1), ('Ben Stone', 'Officer', 1)]
actors = {key: Client(name) for key, name in [('ana', 'Ana Stone'), ('ben', 'Ben Stone')]}
clients.update({c.name: c for c in actors.values()})
tick(30)
NOW = int(actors['ana'].ev('__now'))


def rejected(call):
    try:
        call()
    except (ValueError, OSError):
        return True
    return False


with tempfile.TemporaryDirectory(prefix='epu-e07-') as directory, \
        patch.object(bridge.time, 'time', return_value=NOW), \
        patch.object(bridge.time, 'time_ns', return_value=NOW * 1000000000):
    root = Path(directory)
    state = core.State(str(root / 'state.json'))
    cfg = {'guild_key': GUILD, 'sync_helpers': {}}
    pcs = {}
    for key, actor in actors.items():
        home = root / key
        wow = home / 'wow'
        addon = wow / 'Interface' / 'AddOns' / 'EPUGuild'
        addon.mkdir(parents=True)
        (addon / 'EPUGuild.toc').write_text('InviteRequests.lua\nEventBridge.lua\nEventCreateBridge.lua\n')
        sv = wow / 'WTF' / 'Account' / 'TEST' / 'SavedVariables' / 'EPUGuild.lua'
        sv.parent.mkdir(parents=True)
        folders = [home / provider for provider in ('provider-a', 'provider-b')]
        remote = home / 'remote'
        for folder in folders + [remote]:
            folder.mkdir()
        secret = key * 24
        cfg['sync_helpers'][key] = dict(enabled=True, officer=True, secret=secret,
                                       characters=[actor.name], folders=list(map(str, folders)))
        config = dict(helper=key, guild=GUILD, secret=secret, characters=[actor.name],
                      folder=str(remote), wow_path=str(wow))
        pcs[key] = dict(addon=addon, sv=sv, folders=folders, remote=remote, config=config, local={})
        actor.ex('__ns.G().bank.Bank={v=__now,money=0,items={[2589]=20},seen={[2589]=true}}')

    def save(key):
        actors[key].ex('__dumpSV(' + json.dumps(pcs[key]['sv'].as_posix()) + ')')

    def deliver(key, provider=0):
        p = pcs[key]
        shutil.copyfile(p['folders'][provider] / 'to-game.json', p['remote'] / 'to-game.json')
        return bridge.helper_cycle(p['config'], p['local'])

    def upload(key, provider=0):
        p = pcs[key]
        shutil.copyfile(p['remote'] / 'to-bot.json', p['folders'][provider] / 'to-bot.json')

    def apply(key):
        actors[key].ex((pcs[key]['addon'] / 'Inbox.lua').read_text())
        actors[key].ex('__ns.ProcessInbox()')

    # Capability handshake is made through actual SavedVariables and signed uploads.
    bridge.publish(cfg, state)
    for key in pcs:
        save(key)
        deliver(key)
        upload(key)
    req = state.queue_request('Pip Baker', 2589, 'Linen Cloth', 3, 'Fixture', 'Pip')
    rid = 'd-' + req['id']
    state.queue_status(rid, 'approved', 'Fixture officer')
    state.queue_guild_invite('m7001', 'Fresh Applicant', 'Applicant', '42', NOW)
    event = dict(id='D:7001', kind='event_create', who='Pip Baker', t=NOW,
                 starts=NOW+3600, minutes=60, slots=10, activity='fishing',
                 title='Fixture fishing', note='', zone='Stormwind')
    state.data['inbox'].append(event)
    state.save()
    bridge.publish(cfg, state)
    feeds = {}
    for key, p in pcs.items():
        feeds[key] = (p['folders'][0] / 'to-game.json').read_bytes()
        check(key + ' providers publish identical signed bytes',
              feeds[key] == (p['folders'][1] / 'to-game.json').read_bytes())
        actors[key].rt.globals()['rid'] = rid

    # Both helpers receive the same work before either returns receipts. No network
    # routing between Lua clients here: each independently processes its own inbox.
    for key, provider in [('ben', 1), ('ana', 0)]:
        deliver(key, provider)
        apply(key)
        actor = actors[key]
        check(key + ' independently applies approval and event',
              actor.ev('__ns.G().requests[rid].status') == 'approved'
              and len(list(actor.ev('__ns.CasualStore().guildEvents').keys())) == 1)
        # A real addon callback records the invite outcome, with no live game.
        actor.ex("CanGuildInvite=function() return true end; ERR_GUILD_INVITE_S='%s invited'; __fire('CHAT_MSG_SYSTEM','Fresh Applicant invited')")
        before = actor.ev('__ns.G().requests[rid].u')
        apply(key)
        apply(key)
        check(key + ' duplicate feed preserves one approval event and outcome',
              actor.ev('__ns.G().requests[rid].u') == before
              and len(list(actor.ev('__ns.G().requests').keys())) == 1
              and len(list(actor.ev('__ns.CasualStore().guildEvents').keys())) == 1
              and len(list(actor.ev('__ns.CasualStore().inviteOutcomes').keys())) == 1)
        save(key)
        deliver(key, provider)
        upload(key, provider)

    base = core.GuildData({'guilds': {actors['ana'].ev('__ns.GuildKey()'): {'requests': {}, 'needs': {'v': 0, 'list': {}}}}}, GUILD)
    merged, _ = bridge.merge_public(base, cfg)
    check('independent uploads converge to one request and activity',
          len(merged.requests) == 1 and len(merged.g['guildEvents']) == 1)
    # Outcomes are keyed by reporter: preserve both witnesses, never invent extras.
    check('two officer witnesses retain exactly two outcome records', len(merged.g['inviteOutcomes']) == 2)
    for _ in range(3):
        merged, _ = bridge.merge_public(merged, cfg)
        bridge.reconcile_helper_acks(cfg, state)
    check('replayed receipts empty queue without duplicate public records',
          state.data['inbox'] == [] and len(merged.requests) == 1
          and len(merged.g['guildEvents']) == 1 and len(merged.g['inviteOutcomes']) == 2)

    # Provider order cannot select an older upload when a newer copy is available.
    p = pcs['ana']
    original = json.loads((p['remote'] / 'to-bot.json').read_text())
    newer_payload = copy.deepcopy(original['payload'])
    newer_payload['snapshot']['game']['requests'][rid].update(status='filled', u=merged.requests[rid]['u']+10)
    newer = bridge.envelope('ana', GUILD, 'upload', newer_payload, p['config']['secret'], original['sequence']+1)
    bridge.atomic(p['folders'][0] / 'to-bot.json', newer)
    bridge.atomic(p['folders'][1] / 'to-bot.json', original)
    for order in (p['folders'], list(reversed(p['folders']))):
        cfg['sync_helpers']['ana']['folders'] = list(map(str, order))
        selected = dict(bridge.read_helper_uploads(cfg))['ana']
        check('newest signed upload wins independent of provider enumeration', selected['sequence'] == newer['sequence'])
    latest, _ = bridge.merge_public(merged, cfg)
    bridge.atomic(p['folders'][0] / 'to-bot.json', original)
    check('delayed uploads cannot roll back already merged approval revision',
          bridge.merge_public(latest, cfg)[0].requests[rid]['status'] == 'filled')

    bridge.publish(cfg, state)
    deliver('ana')
    inbox = (p['addon'] / 'Inbox.lua').read_bytes()
    local = copy.deepcopy(p['local'])
    (p['remote'] / 'to-game.json').write_bytes(feeds['ana'])
    check('delayed old signed feed rejected without changing staged state',
          rejected(lambda: bridge.helper_cycle(p['config'], p['local']))
          and inbox == (p['addon'] / 'Inbox.lua').read_bytes() and local == p['local'])
    (p['remote'] / 'to-game.json').write_bytes(feeds['ben'])
    check('another helper signature cannot cross connection boundary',
          rejected(lambda: bridge.helper_cycle(p['config'], p['local'])) and local == p['local'])
    (p['remote'] / 'to-game.json').write_text('{"schema":')
    check('partial provider file rejected without advancing sequence',
          rejected(lambda: bridge.helper_cycle(p['config'], p['local'])) and local == p['local'])
    deliver('ana')
    check('complete provider redelivery recovers deterministically', p['local']['feed_sequence'] == local['feed_sequence'])

    target = p['folders'][0] / 'to-bot.json'
    before = target.read_bytes()
    with patch.object(bridge.os, 'replace', side_effect=OSError('fixture interrupted replace')):
        check('interrupted atomic replacement is observable', rejected(lambda: bridge.atomic(target, newer)))
    check('interrupted write preserves last complete signed upload', target.read_bytes() == before)
    check('orphan temporary upload is ignored', dict(bridge.read_helper_uploads(cfg))['ana']['sequence'] == original['sequence'])
    bridge.atomic(target, newer)
    check('retry replaces complete upload and consumes temporary file',
          dict(bridge.read_helper_uploads(cfg))['ana']['sequence'] == newer['sequence']
          and not target.with_name(target.name+'.tmp').exists())

    cfg['sync_helpers']['ana']['enabled'] = False
    state.queue_status(rid, 'filled', 'Fixture officer')
    bridge.publish(cfg, state)
    check('revoked helper receives signed disable and clears owned inbox',
          'disabled' in deliver('ana') and core.read_legacy_inbox(p['config']['wow_path']) == [])
    check('revocation excludes only that helper upload', set(dict(bridge.read_helper_uploads(cfg))) == {'ben'})
    deliver('ben')
    apply('ben')
    check('independent helper continues applying work after peer revocation', actors['ben'].ev('__ns.G().requests[rid].status') == 'filled')
    (p['remote'] / 'to-game.json').write_bytes(feeds['ana'])
    check('old enabled feed cannot undo received revocation', rejected(lambda: bridge.helper_cycle(p['config'], p['local'])))
    check('all simulated Lua clients remain free of runtime errors', all((c.ev('__errors') or 0) == 0 for c in actors.values()))

print('Multi-helper delivery:', check.failed, 'failed')
sys.exit(bool(check.failed))



