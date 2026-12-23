# -*- coding: utf-8 -*-
from __future__ import print_function
import os
import sys
import types
import importlib.util

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PLUGIN = os.path.join(ROOT, 'usr/lib/enigma2/python/Plugins/Extensions/PPChannelSync/plugin.py')

modules = {}
for name in ['Plugins','Plugins.Plugin','Screens','Screens.Screen','Screens.MessageBox','Components','Components.ActionMap','Components.Label','Components.MenuList']:
    modules[name] = types.ModuleType(name)

class PD(object):
    WHERE_PLUGINMENU = 1
    def __init__(self, **kwargs): self.__dict__.update(kwargs)

class Screen(dict):
    def __init__(self, session=None, *a, **k):
        dict.__init__(self)
        self.session = session
        self.closed_with = None
    def close(self, *args):
        self.closed_with = args
    def setTitle(self, *args):
        pass

class MB(object):
    TYPE_INFO=0; TYPE_ERROR=1; TYPE_YESNO=2

class DummyL(object):
    # OpenPLi eListboxPythonStringContent exposes no setFont.
    def setItemHeight(self, height): self.height = height

class Label(object):
    def __init__(self, text=''):
        self.text=text
    def setText(self,text):
        self.text=text

class MenuList(object):
    def __init__(self, values):
        self.list=list(values)
        self.index=0
        self.l=DummyL()
        self.onSelectionChanged=[]
    def setList(self, values):
        self.list=list(values)
        self.index=0
    def getSelectionIndex(self):
        return self.index
    def moveToIndex(self,index):
        self.index=index
    def up(self):
        self.index=max(0,self.index-1)
    def down(self):
        self.index=min(max(0,len(self.list)-1),self.index+1)

class ActionMap(object):
    def __init__(self,contexts,actions,prio):
        self.actions=actions

modules['Plugins.Plugin'].PluginDescriptor=PD
modules['Screens.Screen'].Screen=Screen
modules['Screens.MessageBox'].MessageBox=MB
modules['Components.ActionMap'].ActionMap=ActionMap
modules['Components.Label'].Label=Label
modules['Components.MenuList'].MenuList=MenuList
sys.modules.update(modules)

spec=importlib.util.spec_from_file_location('ppcs211_ui',PLUGIN)
p=importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)

class Session(object):
    def open(self,screen,*args,**kwargs):
        self.opened = screen(self, *args, **kwargs)
    def openWithCallback(self,*a,**k): pass

session = Session()
p.load_settings = lambda: {"mode": p.MODE_SYNC, "positions": [130]}
p.detect_positions = lambda: [130, 192, 235]
saved = []
p.save_settings = lambda mode, positions: saved.append((mode, list(positions)))
descriptor, = p.Plugins(path=os.path.dirname(PLUGIN))
assert descriptor.where == PD.WHERE_PLUGINMENU and p.PLUGIN_VERSION in descriptor.description
descriptor.fnc(session=session)
main = session.opened
assert isinstance(main, p.PPChannelSyncScreen)
assert not saved
menu = main["menu"]
assert menu.l.height == 38 and menu.onSelectionChanged == [main.update_info]
keys = main["actions"].actions
keys["down"]()
assert main.current()[0] == "mode" and main["side_info"].text == main.current()[2]
keys["ok"]()
assert saved == [(p.MODE_REPORT, [130])] and main.current()[0] == "mode"
keys["down"]()
calls = []
main.run_report = lambda: calls.append("report")
main.select_satellites = lambda: calls.append("satellites")
keys["ok"]()
assert calls == ["report"]
menu.moveToIndex(-1)
keys["ok"]()
assert calls == ["report"]
assert p.menu_index(types.SimpleNamespace(getCurrentIndex=lambda: 4)) == 4
assert p.menu_index(types.SimpleNamespace(getSelectedIndex=lambda: 5)) == 5
assert p.menu_index(types.SimpleNamespace(l=types.SimpleNamespace(getCurrentSelectionIndex=lambda: 6))) == 6
assert p.menu_index(object()) == -1

selector=p.SatelliteSelectScreen(Session(),[130,192,235],[130])
assert selector["menu"].l.height == 43
keys = selector["actions"].actions
keys["down"]()
keys["down"]()
keys["ok"]()
assert selector.selected == {130,235} and selector.current_index() == 2
keys["up"]()
keys["ok"]()
assert selector.selected == {130,192,235}
selector.cancel()
assert selector.closed_with == (None,), selector.closed_with
selector=p.SatelliteSelectScreen(Session(),[130,192],[130])
selector.toggle()
assert 130 not in selector.selected
selector.toggle()
assert 130 in selector.selected
selector.save()
assert selector.closed_with == ([130],), selector.closed_with

class FakeMain(object):
    def __init__(self):
        self.positions=[130]
        self.refreshed=False
    def refresh(self): self.refreshed=True

fake=FakeMain()
p.PPChannelSyncScreen.satellites_selected(fake)
assert fake.positions == [130] and not fake.refreshed
p.PPChannelSyncScreen.satellites_selected(fake,[130,192])
assert fake.positions == [130,192] and fake.refreshed

for name in ('key_red','key_green','key_yellow','key_blue'):
    assert 'name="%s"' % name in p.PPChannelSyncScreen.skin
    segment=p.PPChannelSyncScreen.skin.split('name="%s"' % name,1)[1].split('/>',1)[0]
    assert 'zPosition="5"' in segment, (name,segment)

print('UI CALLBACK TESTS PASSED')
