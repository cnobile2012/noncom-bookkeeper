# -*- coding: utf-8 -*-
#
# test/fixtures.py
#
__docformat__ = "restructuredtext en"

import os
import wx

from collections import OrderedDict

from src.bases import BaseGenerated
from src.custom_widgits import (
    ColorCheckBox, EVT_COLOR_CHECKBOX)
from src.config import Settings, TomlPanelConfig, TomlAppConfig
from src.bahai_database import Database
from src.panel_factory import PanelFactory
from src.utilities import StoreObjects
from src.ledger_entry import LedgerDataEntry

__all__ = ('FakeFrame', 'FakeMainFrame', 'Options', 'FakeWidget', 'FakeEvent',
           'FakePanel')


class Options:
    file_dump = True
    debug = True


class FakeMainFrame(wx.Frame):
    __panel_classes = {}

    def __init__(self, parent=None, id=wx.ID_ANY,
                 style=wx.DEFAULT_FRAME_STYLE | wx.TAB_TRAVERSAL,
                 options=None, *args, **kwargs):
        self.options = options
        self.args = args
        self.kwargs = kwargs
        settings = Settings()
        settings.testing = True
        settings.create_dirs()
        # Setup panel config
        tpc = TomlPanelConfig()
        tpc.initializing_config()
        tpc.is_valid
        # Setup app config
        self.tac = TomlAppConfig()
        display = wx.Display()
        rect = display.GetClientArea()
        self.tac.initializing_config(rect.width, rect.height)
        self.tac.is_valid
        self.scale_factor = self.tac.scale_factor
        super().__init__(parent, id=id, style=style, *args, **kwargs)
        StoreObjects().set_object('MainFrame', self)
        self._warning = None
        self._error = None
        self._message = None

    def create_panels(self):
        if not self.panels:
            sf = PanelFactory()
            sf.parse()

            for panel in sf.class_name_keys:
                code = sf.get_panel_code(panel)

                if code:
                    # Only used for debugging.
                    # Write the code files to the cache.
                    if self.options.file_dump:
                        filename = f"{panel}.py"
                        dir = self.tac.cached_factory_dir
                        pathname = os.path.join(dir, filename)

                        with open(pathname, 'w') as f:
                            f.write(code)

                    # Create the panels.
                    exec(code, globals())
                    class_name = sf.get_class_name(panel)
                    self.__panel_classes[panel] = globals(
                        )[class_name](self, *self.args, **self.kwargs)

            self.__panel_classes['ledger'] = LedgerDataEntry(self, *self.args,
                                                             **self.kwargs)

    def get_size(self, size):
        return [int(round(v * self.scale_factor)) for v in size]

    def get_font_size(self, ps):
        return round(ps * self.scale_factor)

    @property
    def panels(self):
        return self.__panel_classes

    @panels.setter
    def panels(self, values):
        assert isinstance(values, tuple), ("The 'values' argument must be "
                                           f"a tuple, found {type(values)}.")
        #                    panel name   panel object
        self.__panel_classes[values[0]] = values[1]

    @property
    def statusbar_warning(self):
        return self._warning

    @statusbar_warning.setter
    def statusbar_warning(self, value):
        self._warning = value

    @property
    def statusbar_error(self):
        return self._error

    @statusbar_error.setter
    def statusbar_error(self, value):
        self._error = value

    @property
    def statusbar_message(self):
        return self._message

    @statusbar_message.setter
    def statusbar_message(self, value):
        self._message = value


class FakeFrame(wx.Frame):

    def __init__(self, parent=None, id=wx.ID_ANY, pos=wx.DefaultPosition,
                 style=wx.DEFAULT_FRAME_STYLE | wx.TAB_TRAVERSAL, *args,
                 **kwargs):
        super().__init__(parent, id=id, pos=pos, style=style, *args, **kwargs)
        self.menu_items = OrderedDict([
           ('tools', [None, '&Tools\tALT+T',
                      "Various tool to help with productivity.",
                      None, True, OrderedDict([
                          ('short', [400, "&Short Cuts\tCTRL+H",
                                     "Show the short cut screen.",
                                     'tool_short_cuts', True, None]),
                          ('inspection', [401, "&Inspection\tCTRL+I",
                                          "Show the WX inspection tool.",
                                          'tool_inspection', True, None]),
                          ('fields', [402, "&Field Editor\tCTRL+D",
                                      "Edit fields on various screens.",
                                      'tool_fields', True, None]),
                          ('separator_1', []),
                          ('reset', [403, "Reset",
                                     "Reset some default settings.",
                                     None, True, OrderedDict([
                                         ('window_size', [
                                             4031, "&Window Size\tALT+W",
                                             "Reset default window size.",
                                             'tool_reset_window',
                                             True, None]),
                                         ])]),
                          ])])])


class FakeWidget:

    def __init__(self, selection='', *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._selection = selection
        self._value = ""

    @property
    def value(self):
        return self._value

    def SetValue(self, value):
        self._value = value

    def GetStringSelection(self):
        return self._selection


class FakeEvent:
    direction = None  # Will be either 'left' or 'right'.

    def __init__(self, event_object=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.event_object = event_object

    def GetEventObject(self):
        return self.event_object

    def GetDirection(self):
        return self.direction

    def Skip(self):
        pass


class FakePanel(BaseGenerated):

    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.sizer = wx.BoxSizer(wx.VERTICAL)
        widget_00 = ColorCheckBox(self, wx.ID_ANY, label='', name='current')
        widget_00.Bind(EVT_COLOR_CHECKBOX, self.set_dirty_flag)
        widget_00.Enable(False)
        self.sizer.Add(widget_00, 0, wx.CENTER | wx.ALL, 10)

    def _on_popup_date_selected(self, new_bdate):
        self.SetValue(new_bdate)
        wx.PostEvent(self, BadiDateChangedEvent(new_bdate))
