# -*- coding: utf-8 -*-
from __future__ import print_function
import os, sys, types, tempfile, shutil, zipfile, tarfile, importlib.util

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PLUGIN_PATH = os.path.join(ROOT, 'usr', 'lib', 'enigma2', 'python', 'Plugins', 'Extensions', 'PPChannelSync', 'plugin.py')

# Minimal Enigma2 stubs needed only to import the module outside a receiver.
def install_stubs():
    modules = {
        'Plugins': types.ModuleType('Plugins'),
        'Plugins.Plugin': types.ModuleType('Plugins.Plugin'),
        'Screens': types.ModuleType('Screens'),
        'Screens.Screen': types.ModuleType('Screens.Screen'),
        'Screens.MessageBox': types.ModuleType('Screens.MessageBox'),
        'Components': types.ModuleType('Components'),
        'Components.ActionMap': types.ModuleType('Components.ActionMap'),
        'Components.Label': types.ModuleType('Components.Label'),
        'Components.MenuList': types.ModuleType('Components.MenuList'),
    }
    class PluginDescriptor(object):
        WHERE_PLUGINMENU = 1
        WHERE_SESSIONSTART = 2
        def __init__(self, *args, **kwargs): pass
    class Screen(object):
        def __init__(self, *args, **kwargs): pass
    class MessageBox(object):
        TYPE_INFO = 0
        TYPE_ERROR = 1
        TYPE_YESNO = 2
    class Dummy(object):
        def __init__(self, *args, **kwargs): pass
    modules['Plugins.Plugin'].PluginDescriptor = PluginDescriptor
    modules['Screens.Screen'].Screen = Screen
    modules['Screens.MessageBox'].MessageBox = MessageBox
    modules['Components.ActionMap'].ActionMap = Dummy
    modules['Components.Label'].Label = Dummy
    modules['Components.MenuList'].MenuList = Dummy
    sys.modules.update(modules)


def lamedb4(service_count=6):
    lines = ['eDVB services /4/', 'transponders', '00820000:1000:0001', '\ts 12345000:27500000:0:3:130:2:0', '/', 'services']
    for i in range(1, service_count + 1):
        lines += ['%x:00820000:1000:0001:1:0:0' % i, 'Channel %d' % i, 'p:Provider']
    lines += ['/', 'end', '']
    return '\n'.join(lines)


def lamedb5(service_count=105):
    lines = ['eDVB services /5/', 't:00820000:1001:0001,s:11100000:27500000:0:3:130:2:0']
    for i in range(1, service_count + 1):
        lines.append('s:%04x:00820000:1001:0001:25:0:0,"Channel %d",p:Test' % (i, i))
    return '\n'.join(lines + [''])


def write(path, data):
    parent = os.path.dirname(path)
    if parent and not os.path.isdir(parent): os.makedirs(parent)
    with open(path, 'wb') as f:
        f.write(data.encode('utf-8') if isinstance(data, str) else data)


def read(path):
    with open(path, 'rb') as f: return f.read()


def check(cond, msg):
    if not cond: raise AssertionError(msg)

install_stubs()
spec = importlib.util.spec_from_file_location('ppchannelsync_plugin', PLUGIN_PATH)
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
import json
manifest = json.loads(read(os.path.join(ROOT, 'update.json')))
check(p.PLUGIN_VERSION == manifest['version'] == manifest['latest_version'], 'wrong plugin version')

root = tempfile.mkdtemp(prefix='ppcs_test_')
try:
    # 1. Regression: package with only lamedb5 must be accepted.
    pkg = os.path.join(root, 'only_lamedb5')
    os.makedirs(pkg)
    write(os.path.join(pkg, 'lamedb5'), lamedb5())
    db = p.choose_remote_database(pkg)
    db_path = db["path"]
    check(os.path.basename(db_path) == 'lamedb5', 'lamedb5 was not selected')
    check(len(db['services']) == 105 and len(db['transponders']) == 1, 'lamedb5 parsing failed')

    # 2. Invalid lamedb must fall back to valid lamedb5.
    pkg2 = os.path.join(root, 'mixed')
    os.makedirs(pkg2)
    write(os.path.join(pkg2, 'lamedb'), 'broken')
    write(os.path.join(pkg2, 'lamedb5'), lamedb5())
    db = p.choose_remote_database(pkg2)
    db_path = db["path"]
    check(os.path.basename(db_path) == 'lamedb5', 'valid lamedb5 fallback failed')
    check(not p.parse_lamedb(os.path.join(pkg2, 'lamedb'))['valid'], 'invalid lamedb was not reported')

    # 3. Nested archive support.
    nested_root = os.path.join(root, 'nested')
    os.makedirs(nested_root)
    nested_zip = os.path.join(nested_root, 'settings-inner.zip')
    with zipfile.ZipFile(nested_zip, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('deep/path/lamedb5', lamedb5())
        z.writestr('deep/path/userbouquet.test.tv', '#NAME Test\n')
    p.extract_archive(nested_zip, os.path.join(nested_root, 'unpacked'))
    extracted = os.path.isfile(os.path.join(nested_root, 'unpacked', 'deep', 'path', 'lamedb5'))
    check(extracted, 'nested archive was not extracted')
    db = p.choose_remote_database(nested_root)
    db_path = db["path"]
    check(db_path and os.path.basename(db_path) == 'lamedb5', 'nested lamedb5 not discovered')

    # 4. Archive traversal protection.
    evil = os.path.join(root, 'evil.zip')
    with zipfile.ZipFile(evil, 'w') as z:
        z.writestr('../escape.txt', 'bad')
    blocked = False
    try:
        p.extract_archive(evil, os.path.join(root, 'evil_out'))
    except Exception:
        blocked = True
    check(blocked, 'unsafe archive path was not blocked')
    check(not os.path.exists(os.path.join(root, 'escape.txt')), 'unsafe archive escaped destination')

    # 5. Verified backup and restore (TV + radio + lamedb/lamedb5).
    e2 = os.path.join(root, 'e2')
    backups = os.path.join(root, 'backups')
    os.makedirs(e2)
    original_l4 = lamedb4()
    original_l5 = lamedb5()
    write(os.path.join(e2, 'lamedb'), original_l4)
    write(os.path.join(e2, 'lamedb5'), original_l5)
    write(os.path.join(e2, 'bouquets.tv'), '#NAME TV\n')
    write(os.path.join(e2, 'bouquets.radio'), '#NAME RADIO\n')
    write(os.path.join(e2, 'userbouquet.test.tv'), '#NAME Test\n')
    write(os.path.join(e2, 'userbouquet.radio.radio'), '#NAME Radio\n')
    p.E2_PATH, p.BACKUP_DIR = e2, backups
    backup = p.make_backup()
    check(os.path.isfile(backup), 'backup not created')
    with tarfile.open(backup, 'r:gz') as t:
        names = set(t.getnames())
    check('lamedb' in names and 'lamedb5' in names and 'bouquets.radio' in names, 'backup is incomplete')
    write(os.path.join(e2, 'lamedb'), 'changed')
    write(os.path.join(e2, 'userbouquet.test.tv'), 'changed')
    p.restore_backup(backup)
    check(read(os.path.join(e2, 'lamedb')).decode('utf-8') == original_l4, 'lamedb restore failed')
    check(read(os.path.join(e2, 'userbouquet.test.tv')).decode('utf-8') == '#NAME Test\n', 'bouquet restore failed')

    # 6. Never copy lamedb /4/ blindly into lamedb5 /5/.
    local = p.parse_lamedb(os.path.join(e2, 'lamedb'))
    before_l5 = read(os.path.join(e2, 'lamedb5'))
    p.append_records_to_database(local, {}, {})
    check(read(os.path.join(e2, 'lamedb5')) == before_l5, 'lamedb5 was overwritten by lamedb4')

    # 7. Transaction rollback when bouquet writing fails after lamedb stage.
    original_lamedb = read(os.path.join(e2, 'lamedb'))
    load_remote = p.load_remote_motor
    p.load_remote_motor = lambda: {}
    p.build_plan = lambda *_: {"databases": []}
    def fail_write(_plan):
        write(os.path.join(e2, 'lamedb'), 'changed')
        write(os.path.join(e2, 'userbouquet.test.tv'), 'changed')
        raise IOError('simulated write failure')
    p.write_bouquet_changes = fail_write
    try:
        p.execute_sync([130], p.MODE_SYNC)
    except Exception as exc:
        check('cofnięta' in str(exc) and 'simulated write failure' in str(exc), str(exc))
    else:
        raise AssertionError('missing rollback')
    check(read(os.path.join(e2, 'lamedb')) == original_lamedb, 'lamedb rollback failed')
    check(read(os.path.join(e2, 'userbouquet.test.tv')) == b'#NAME Test\n', 'bouquet rollback failed')

    # 8. Both diagnostic reasons must survive a failed fallback.
    p.cleanup_workdir = lambda: None
    def first():
        raise IOError('primary failure')
    def second():
        raise IOError('secondary failure')
    p.load_gioppygio_motor, p.load_ciefp_motor = first, second
    try:
        load_remote()
    except Exception as exc:
        check('primary failure' in str(exc) and 'secondary failure' in str(exc), str(exc))
    else:
        raise AssertionError('missing source diagnostics')

    # 9. Offline package selection and integrity checks.
    try:
        p.download_bytes("http://example.invalid/")
    except ValueError:
        pass
    else:
        raise AssertionError('HTTP accepted')
    for ext, key in [('ipk', 'sha256'), ('deb', 'deb_sha256')]:
        p.update_format = lambda: ext
        data = read(os.path.join(ROOT, 'packages', os.path.basename(manifest[ext + '_url'])))
        p.download_bytes = lambda url, **kwargs: data if url == manifest[ext + '_url'] else b''
        path = p.download_update(manifest)
        check(path.endswith('.' + ext) and read(path) == data, 'wrong package')
        from unittest.mock import patch
        p.UPDATE_INFO_PATH = os.path.join(root, "installer-log")
        for status, version, success in [
            ("install ok installed", manifest["version"], True),
            ("install user installed", manifest["version"], True),
            ("install ok unpacked", manifest["version"], False),
            ("install ok installed", "0.1.0", False),
        ]:
            with patch.object(p.subprocess, "Popen") as process:
                process.return_value.returncode = 0
                process.return_value.communicate.side_effect = [
                    (b"installation", b""),
                    (("Status: %s\nVersion: %s\n" % (status, version)).encode(), b""),
                ]
                try:
                    p.install_ipk(path, manifest["version"])
                except Exception as exc:
                    assert not success and "Nie potwierdzono" in str(exc), str(exc)
                else:
                    assert success
                command = process.call_args_list[-1][0][0]
                assert command == (["opkg", "status"] if ext == "ipk" else ["dpkg", "-s"]) + [p.PACKAGE_NAME]
        os.unlink(path)
        for bad in [None, 'xyz', '0' * 64]:
            trial = manifest.copy()
            trial[key] = bad
            try:
                p.download_update(trial)
            except ValueError as exc:
                check('SHA256' in str(exc), str(exc))
            else:
                raise AssertionError('checksum not enforced')
    print('ALL TESTS PASSED')
finally:
    shutil.rmtree(root, ignore_errors=True)
