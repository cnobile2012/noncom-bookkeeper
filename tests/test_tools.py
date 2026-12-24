# -*- coding: utf-8 -*-
#
# tests/test_tools.py
#
__docformat__ = "restructuredtext en"

#import copy
import wx
import unittest

from unittest.mock import call, patch, MagicMock, PropertyMock

from src.base_database import BaseDatabase
from src.tools import ShortCuts, FieldEdit
from src.utilities import WidgetEvent, EventStaticText

from . import LOGFILE_NAME, log, check_flag, patchers
from .fixtures import FakeMainFrame, FakeFrame
from .base_database_test import BaseAsyncTests


class TestShortCuts(BaseAsyncTests):
    EXPECTED = (
        "Tools:    ALT+T  Various tool to help with productivity.\n"
        "--------------\n"
        "\tShort Cuts:           CTRL+H Show the short cut screen.\n"
        "\tInspection:           CTRL+I Show the WX inspection tool.\n"
        "\tField Editor:         CTRL+D Edit fields on various screens.\n"
        "\tReset:                       Reset some default settings.\n"
        "\t--------------\n"
        "\t\tWindow Size:          ALT+W  Reset default window size.")

    def __init__(self, name, *args, **kwargs):
        super().__init__(name, *args, **kwargs)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        patchers(cls)

    def setUp(self):
        check_flag(self.__class__.__name__)
        self.frame = FakeFrame()
        self.sc = ShortCuts(self.frame)

    #@unittest.skip("Temporarily skipped")
    def test_close_frame(self):
        """
        Test that the close_frame method
        """
        self.assertTrue(self.sc.IsShown())

        with patch.object(self.sc, 'Destroy') as mock_destroy:
            self.sc.close_frame(None)

        mock_destroy.assert_called_once()

    #@unittest.skip("Temporarily skipped")
    def test_create_list(self):
        """
        Test that the create_list method
        """
        msg = "Expected '{}' found '{}'"
        result = self.sc.create_list(self.frame)

        for i, (c1, c2) in enumerate(zip(self.EXPECTED, result)):
            if c1 != c2:
                print(f"Mismatch at index {i}: {c1!r} != {c2!r}")
                break

        self.assertEqual(self.EXPECTED, result, msg.format(
            self.EXPECTED, result))

    #@unittest.skip("Temporarily skipped")
    def test_set_text(self):
        """
        Test that the set_text method
        """
        msg = "Expected '{}' found '{}'"
        self.sc.set_text(self.frame)
        result = self.sc.short_cut_text.GetLabel()
        self.assertEqual(self.EXPECTED, result, msg.format(
            self.EXPECTED, result))


class TestFieldEdit(unittest.TestCase):

    def __init__(self, name, *args, **kwargs):
        super().__init__(name, *args, **kwargs)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        patchers(cls)

        if not wx.GetApp():
            cls.app = wx.App(False)

    @classmethod
    def tearDownClass(cls):
        if wx.GetApp():
            wx.GetApp().Destroy()

    def setUp(self):
        check_flag(self.__class__.__name__)
        self.frame = FakeMainFrame()
        self.panel = wx.Panel(self.frame)
        self.fe = FieldEdit(self.panel)

    #@unittest.skip("Temporarily skipped")
    def test_on_size(self):
        """
        Test that the on_size method
        """
        event = wx.SizeEvent(wx.Size(1024, 768), self.frame.GetId())

        with patch.object(event, "Skip") as mock_skip:
            self.fe.on_size(event)
            self.assertTrue(getattr(self.fe, "_FieldEdit__resized"))
            mock_skip.assert_called_once()

    #@unittest.skip("Temporarily skipped")
    def test_on_idle_closure(self):
        """
        Test that the on_idle_closure method passes the actual event function
        to the return statement.
        """
        top_panel = wx.Panel(self.frame)
        top_panel.grid_sizer = wx.GridBagSizer(vgap=2, hgap=2)
        bot_panel = wx.Panel(self.frame)
        args = {'panel_top': top_panel,
                'panel_bot': bot_panel,
                'top_grid_sizer': top_panel.grid_sizer}

        data = (
            (False, None, (20, 20), None),
            (True, args, (120, 120), (120, 110)),
            )
        msg = "Expected '{}', found '{}'."

        for resize, arg_dict, p_size, expected in data:
            with patch.object(self.fe, '_FieldEdit__resized', resize):
                if resize:
                    self.fe.panel.SetSize(p_size)
                    self.fe.on_idle_closure(arg_dict)(None)
                    result = self.fe.panel.GetSize()
                    self.assertEqual(p_size, result, msg.format(
                        p_size, result))
                else:
                    self.fe.on_idle_closure(arg_dict)(None)
                    result = self.fe.GetSize()
                    self.assertEqual(p_size, result, msg.format(
                        p_size, result))

    #@unittest.skip("Temporarily skipped")
    def test_button_save_closure(self):
        """
        Test that the button_save_closure method processes the button_save
        event handler correctly.
        """
        event = wx.CommandEvent(wx.wxEVT_BUTTON)
        data = (('budget', 0),
                ('budget', 1),
                )

        with (patch("src.tools.ConfirmationDialog") as mock_dlg_cls,
              patch.object(event, "Skip") as mock_skip):
            for panel_name, count in data:
                if count:
                    self.fe._CHANGE_COUNT = count
                    self.fe.panel_name = panel_name
                    self.fe.button_save_closure(None)(event)
                    mock_dlg_cls.assert_called_once_with(
                        self.fe,
                        ("Apply all changes to the "
                         f"{panel_name.capitalize()} form?"),
                        "Apply Changes",
                        callback=self.fe.save_callback,
                        cb_args=(None,))
                    mock_skip.assert_called()
                else:
                    self.fe.button_save_closure(None)(event)
                    mock_skip.assert_called()

    #@unittest.skip("Temporarily skipped")
    def test_save_callback(self):
        """
        Test that the save_callback method calls the two methods it has.
        """
        with (patch('src.config.TomlCreatePanel.save_updated_panel'
                    ) as mock_save,
              patch.object(self.fe, "_reset_panel") as mock_reset):
            self.fe.panel_name = 'budget'
            self.fe.save_callback(None)
            mock_save.assert_called_once_with(self.fe.panel_name)
            mock_reset.assert_called_once_with(None)

    #@unittest.skip("Temporarily skipped")
    def test_button_cancel_closure(self):
        """
        Test that the button_cancel_closure method processes the button_cancel
        event handler correctly.
        """
        event = wx.CommandEvent(wx.wxEVT_BUTTON)
        data = (('budget', 0),
                ('budget', 1),
                )

        with (patch("src.tools.ConfirmationDialog") as mock_dlg_cls,
              patch.object(event, "Skip") as mock_skip):
            for panel_name, count in data:
                if count:
                    self.fe._CHANGE_COUNT = count
                    self.fe.panel_name = panel_name
                    self.fe.button_cancel_closure(None)(event)
                    mock_dlg_cls.assert_called_once_with(
                        self.fe,
                        ("Cancel all changes to the "
                         f"{panel_name.capitalize()} form?"),
                        "Cancel Changes",
                        callback=self.fe.cancel_callback,
                        cb_args=(None,))
                    mock_skip.assert_called()
                else:
                    self.fe.button_cancel_closure(None)(event)
                    mock_skip.assert_called()

    #@unittest.skip("Temporarily skipped")
    def test_cancel_callback(self):
        """
        Test that the cancel_callback method calls the two methods it has.
        """
        with (patch('src.config.TomlCreatePanel.cancel_updated_panel'
                    ) as mock_cncl,
              patch.object(self.fe, "_reset_panel") as mock_reset):
            self.fe.cancel_callback(None)
            mock_cncl.assert_called_once()
            mock_reset.assert_called_once_with(None)

    #@unittest.skip("Temporarily skipped")
    def test__reset_panel(self):
        """
        Test that the _reset_panel method resets the bottom panel.
        """
        combo_box = MagicMock()
        bot_panel = MagicMock()
        parent_sizer = MagicMock()
        arg_dict = {'combo_box': combo_box,
                    'panel_bot': bot_panel,
                    'parent_sizer': parent_sizer}

        with patch('src.tools.FieldEdit._destroy_panel') as mock_dst_panel:
            self.fe._CHANGE_COUNT = 1
            self.fe._reset_panel(arg_dict)
            combo_box.SetSelection.assert_called_once_with(0)
            mock_dst_panel.assert_called_once_with(bot_panel, parent_sizer)
            self.assertEqual(0, self.fe._CHANGE_COUNT)

    #@unittest.skip("Temporarily skipped")
    def test_bind_events(self):
        """
        Test that the bind_events method
        """
        w_bg_color = MagicMock()
        add_button = MagicMock()
        hide_button = MagicMock()
        update_button = MagicMock()
        undo_button = MagicMock()
        self.fe.Bind = MagicMock()
        arg_dict = {'w_bg_color': w_bg_color, 'add_button': add_button,
                    'update_button': update_button, 'hide_button': hide_button,
                    'undo_button': undo_button}

        with (patch('src.tools.FieldEdit.add_closure') as mock_add_close,
              patch('src.tools.FieldEdit.hide_closure') as mock_hide_close,
              patch('src.tools.FieldEdit.rename_closure') as mock_rename_close,
              patch('src.tools.FieldEdit.undo_closure') as mock_undo_close,
              patch('src.tools.FieldEdit.swap_rows_closure'
                    ) as mock_swap_rows_close):
            self.fe.bind_events(arg_dict)
            add_button.Bind.assert_called_once_with(wx.EVT_BUTTON,
                                                    mock_add_close(arg_dict))
            hide_button.Bind.assert_called_once_with(wx.EVT_BUTTON,
                                                     mock_hide_close(arg_dict))
            update_button.Bind.assert_called_once_with(
                wx.EVT_BUTTON, mock_rename_close(arg_dict))
            undo_button.Bind.assert_called_once_with(
                wx.EVT_BUTTON, mock_undo_close(arg_dict))
            self.fe.Bind.assert_called_once_with(
                wx.EVT_SPINCTRL, mock_swap_rows_close(arg_dict, w_bg_color))

    #@unittest.skip("Temporarily skipped")
    def test_selection_closure(self):
        """
        Test that the selection_closure method returns the get_selection()
        event method.
        """
        panel_bot = MagicMock()
        parent_sizer = MagicMock()
        arg_dict = {'panel_bot': panel_bot, 'parent_sizer': parent_sizer}
        event = wx.CommandEvent(wx.wxEVT_BUTTON)
        config = {'budget': {'widgets': {
            'widget_09': ['StaticText', 'w_fg_color_1', {
                'args': ['self', 'ID_ANY', 'New Fund'], 'min': [-1, -1],
                'add': [0, 'ALIGN_BOTTOM | LEFT | RIGHT | TOP', 6], 'pos': [0],
                'span': [1, 1]}],
            'widget_10': ['TextCtrl', 'w_bg_color_1', 'w_fg_color_1', {
                'args': ['self', 'ID_ANY', ''], 'style': 'TE_RIGHT',
                'min': [-1, -1],
                'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT | TOP', 6],
                'pos': [1], 'span': [1, 1]}]}}}

        data = (([('Budget', 'budget')], config, 'budget'),
                ([], {}, None),
                )

        for panels, panel_config, expected in data:
            with (patch('src.config.TomlMetaData.panels', panels
                        ) as mock_panels,
                  patch('src.config.TomlMetaData.panel_config', panel_config
                        ) as mock_panel_config,
                  patch('src.tools.FieldEdit._create_widgets'
                        ) as mock_create_widgets,
                  patch('src.tools.FieldEdit._destroy_panel'
                        ) as mock_destroy_panel):
                arg_dict.pop('widget_labels', None)

                if panels:
                    event.SetString(panels[0][0])
                    self.fe.selection_closure(arg_dict)(event)
                    self.assertEqual(expected, self.fe.panel_name)
                    self.assertIn('widget_labels', arg_dict)
                    self.assertTrue(arg_dict['widget_labels'])
                    mock_create_widgets.assert_called_once_with(arg_dict)
                else:
                    self.fe.selection_closure(arg_dict)(event)
                    self.assertEqual(expected, self.fe.panel_name)
                    self.assertNotIn('widget_labels', arg_dict)
                    mock_destroy_panel.assert_called_once_with(
                        panel_bot, parent_sizer)

    #@unittest.skip("Temporarily skipped")
    def test_event_click_closure(self):
        """
        Test that the event_click_closure method returns the event_click
        event method.
        """
        hide_button = MagicMock()
        bot_grid_sizer = MagicMock()
        spin_ctrl = MagicMock()
        field_name = MagicMock()
        arg_dict = {'hide_button': hide_button,
                    'bot_grid_sizer': bot_grid_sizer,
                    'spin_ctrl': spin_ctrl,
                    'new_field_name': field_name}
        event = WidgetEvent(wx.ID_ANY, 10000)
        widget = EventStaticText(self.panel, label="Test Widget")
        event.set_window(widget)
        event.set_value((10, 0))

        data = (
            ('red', 'lightblue', True, 9),
            ('blue', 'lightblue', False, 10),
            )

        for orig_color, color, hidden, prev_row in data:
            widget.hidable = hidden
            FieldEdit._FieldEdit__previous_row = prev_row
            self.fe.event_click_closure(arg_dict, orig_color, color)(event)
            field_name.SetValue.assert_called_with(widget.GetLabel())
            spin_ctrl.SetValue.assert_called_with(10)
            spin_ctrl.SetRange.assert_called_with(
                0, bot_grid_sizer.GetRows() - 1)
            calls = bot_grid_sizer.highlight_row.call_args_list

            if widget.hidable:
                hide_button.Show.assert_called_once()
                self.assertEqual(calls[0], call(prev_row, orig_color))
                self.assertEqual(calls[1], call(10, color))
            else:
                hide_button.Hide.assert_called_once()
                self.assertEqual(calls[2], call(prev_row, orig_color))
                self.assertEqual(calls[3], call(prev_row, color))

    #@unittest.skip("Temporarily skipped")
    def test_swap_rows_closure(self):
        """
        Test that the swap_rows_closure method returns the swap_rows
        event method.
        """
        bot_grid_sizer = MagicMock()
        arg_dict = {'bot_grid_sizer': bot_grid_sizer}
        event = WidgetEvent(wx.ID_ANY, 10000)
        widget = wx.SpinCtrl(self.panel, wx.ID_ANY, name="")
        event.SetEventObject(widget)
        tmp_panels = [('Budget', 'budget', True, 8)]

        data = (
            (tmp_panels, None, 0, 'red'),
            (tmp_panels, 9, 10, 'red'),
            (tmp_panels, 9, 0, 'red'),
            )

        for panels, prev_row0, next_row1, orig_color in data:
            FieldEdit._FieldEdit__previous_row = prev_row0
            self.fe.panel_name = panels[0][1]
            widget.SetValue(next_row1)

            with patch('src.config.TomlMetaData.panels', panels
                       ) as mock_panels:
                self.fe.swap_rows_closure(arg_dict, orig_color)(event)

                if prev_row0:
                    p_row = FieldEdit._FieldEdit__previous_row
                    self.assertEqual(prev_row0, p_row)

                    if next_row1 > 0:
                        bot_grid_sizer.swap_rows.assert_called_with(
                            p_row, next_row1)

    #@unittest.skip("Temporarily skipped")
    def test__create_widgets(self):
        """
        Test that the _create_widgets method destroys the bottom panel
        if it exists then creates a new panel.
        """
        top_grid_sizer = self.panel
        bot_panel = MagicMock()
        parent_sizer = MagicMock()
        arg_dict = {'top_grid_sizer': top_grid_sizer,
                    'panel_bot': bot_panel,
                    'parent_sizer': parent_sizer}

        with (patch('src.tools.FieldEdit._destroy_panel') as mock_dst_panel,
              patch('src.tools.FieldEdit._panel_bot') as mock_panel,
              patch('src.tools.FieldEdit._update_screen_size'
                    ) as mock_updt_scr):
            self.fe._create_widgets(arg_dict)
            mock_dst_panel.assert_called_once_with(bot_panel, parent_sizer)
            mock_panel.assert_called_once_with(arg_dict)
            mock_updt_scr.assert_called_once_with(arg_dict)

    #@unittest.skip("Temporarily skipped")
    def test__panel_bot(self):
        """
        Test that the _panel_bot method creates the bottom panel.
        """
        w_bg_color = MagicMock()
        spin_ctrl = MagicMock()
        widget_labels = [['Yearly Budget Worksheet', False, False],
                         ['Administration:', True, False],
                         ["Bahá'í Chair for World Peace - Reserved Fund:",
                          True, True]]

        data = ([], widget_labels)

        for wdgt_lbls in data:
            arg_dict = {'w_bg_color': w_bg_color,
                        'spin_ctrl': spin_ctrl,
                        'widget_labels': wdgt_lbls}

            with (patch.object(wx.Window, 'SetBackgroundColour') as mock_sbc,
                  patch('src.tools.FieldEdit._create_static_text') as mack_cst,
                  patch('src.tools.FieldEdit.bind_events'
                        ) as mock_bind_events):
                self.fe._panel_bot(arg_dict)

                if wdgt_lbls:
                    mock_sbc.assert_called_once_with(w_bg_color)
                    calls = mack_cst.call_args_list
                    self.assertEqual(calls[0],
                                     call(arg_dict, wdgt_lbls[0][0], 0, span=2,
                                          fs=12, wh=(448, -1), weight=700,
                                          hidable=False, hidden=False))
                    self.assertEqual(calls[1],
                                     call(arg_dict, wdgt_lbls[1][0], 1, span=1,
                                          fs=12, wh=(-1, -1), weight=400,
                                          hidable=True, hidden=False))
                    self.assertEqual(calls[2],
                                     call(arg_dict, wdgt_lbls[2][0], 2, span=1,
                                          fs=12, wh=(-1, -1), weight=400,
                                          hidable=True, hidden=True))

                mock_bind_events.assert_called_once_with(arg_dict)

    #@unittest.skip("Temporarily skipped")
    def test__destroy_panel(self):
        """
        Test that the _destroy_panel method destroys the bottom panel.
        """
        parent_sizer = MagicMock()

        data = (
            (None, None),
            (self.panel, parent_sizer),
            )

        with patch.object(wx.Panel, 'Destroy') as mock_destroy:
            for panel, sizer in data:
                self.fe._destroy_panel(panel, sizer)

                if panel and sizer:
                    parent_sizer.Remove.assert_called_once_with(1)
                    mock_destroy.assert_called_once()
                    parent_sizer.Layout.assert_called_once()

    #@unittest.skip("Temporarily skipped")
    def test_add_closure(self):
        """
        Test that the add_closure method returns the add_button event method.
        """
        err_msg0 = "Duplicate field name '{}' found."
        new_field_name = wx.TextCtrl(self.panel,  wx.ID_ANY, "",
                                     style=wx.TE_LEFT)
        bot_grid_sizer = MagicMock()
        arg_dict = {'new_field_name': new_field_name,
                    'bot_grid_sizer': bot_grid_sizer}
        names = ['Not New0:', 'Not New1:']

        data = (
            ('New Name', True, 5, None),
            ('Not New0:', False, 0, err_msg0.format('Not New0:')),
            )

        with (patch('src.config.TomlCreatePanel.all_field_names', names
                    ) as mock_all_fn,
              patch('src.tools.FieldEdit._create_static_text') as mock_cst,
              patch('src.config.TomlCreatePanel.add_widgets') as mock_add_wdgt,
              patch('src.tools.FieldEdit._update_screen_size') as mock_uss):
            for name, rows, valid, expected in data:
                new_field_name.SetValue(name)
                bot_grid_sizer.GetRows.return_value = rows
                self.fe.add_closure(arg_dict)(None)

                if valid:
                    new_name = name + ':'
                    mock_cst.assert_called_once_with(arg_dict, new_name, rows)
                    mock_add_wdgt.assert_called_once_with(name)
                    mock_uss.assert_called_once_with(arg_dict)
                else:
                    result = self.frame.statusbar_warning
                    self.assertEqual(expected, result)

    #@unittest.skip("Temporarily skipped")
    def test_hide_closure(self):
        """
        Test that the hide_closure method returns the hide_button
        event method.
        """
        err_msg0 = "Cannot hide title fields."
        widget_labels = [['Yearly Budget Worksheet', False, False],
                         ['Administration:', True, False],
                         ["Bahá'í Chair for World Peace - Reserved Fund:",
                          True, True]]
        new_field_name = wx.TextCtrl(self.panel,  wx.ID_ANY, "",
                                     style=wx.TE_LEFT)
        bot_panel = MagicMock()
        bot_grid_sizer = MagicMock()
        spin_ctrl = wx.SpinCtrl(self.panel, wx.ID_ANY, name="")
        w_fg_color_0 = MagicMock()
        w_fg_color_2 = MagicMock()
        arg_dict = {'panel_bot': bot_panel,
                    'new_field_name': new_field_name,
                    'bot_grid_sizer': bot_grid_sizer,
                    'spin_ctrl': spin_ctrl,
                    'widget_labels': widget_labels,
                    'w_fg_color_0': w_fg_color_0,
                    'w_fg_color_2': w_fg_color_2}
        mock_db = MagicMock()

        data = (
            ('Yearly Budget Worksheet', False, {}, err_msg0),
            ('Administration:', True, {'fake_data': 'JUNK'}, None),
            ('Administration:', True, {}, None),
            ("Bahá'í Chair for World Peace - Reserved Fund:", True, {}, None),
            )

        for label, valid, value, expected in data:
            with (patch.object(self.fe, '_db', mock_db),
                  patch('src.ledger_transaction.LedgerTransaction.'
                        'select_expenses',
                        return_value=value) as mock_se,
                  patch('src.tools.ConfirmationDialog') as mock_dlg_cls,
                  patch('src.config.TomlCreatePanel.hide_widget'
                        ) as mock_hide_widget):
                self.fe._CHANGE_COUNT = 0
                self.fe._LAST_MOVED = None
                new_field_name.SetValue(label)
                spin_ctrl.SetValue(1)
                year_prop = PropertyMock(return_value=183)
                type(mock_db.cache).year = year_prop
                self.fe.hide_closure(arg_dict)(None)

                if valid and value:
                    year_prop.assert_called()
                    mock_se.assert_called()
                    self.assertEqual(0, self.fe._CHANGE_COUNT)
                    self.assertIsNone(self.fe._LAST_MOVED)
                elif valid and not value:
                    mock_hide_widget.assert_called_with(label)
                    self.assertEqual(1, self.fe._CHANGE_COUNT)
                    self.assertEqual((label, 1, 'hide'), self.fe._LAST_MOVED)
                else:
                    result = self.frame.statusbar_warning
                    self.assertEqual(expected, result)

                result = arg_dict['new_field_name'].GetValue()
                self.assertEqual('', result)

    #@unittest.skip("Temporarily skipped")
    def test_rename_closure(self):
        """
        Test that the rename_closure method returns the rename_button
        event method.
        """
        err_msg0 = "Duplicate field name '{}' found."
        new_field_name = wx.TextCtrl(self.panel,  wx.ID_ANY, "",
                                     style=wx.TE_LEFT)
        current_widget = wx.StaticText(self.panel, wx.ID_ANY, '')
        arg_dict = {'new_field_name': new_field_name,
                    'current_widget': current_widget}
        fields = ('Yearly Budget Worksheet', 'Administration:')

        data = (
            ('Non Title Field:', 1, True, None),
            ('Administration:', 1, False, err_msg0.format('Administration:')),
            ('Title Field', 0, True, None),
            )

        with (patch('src.config.TomlCreatePanel.field_names', fields),
              patch('src.config.TomlCreatePanel.rename_label'
                    ) as mock_rename_label):
            for label, index, valid, expected in data:
                self.fe._CHANGE_COUNT = 0
                current_widget.SetLabel(fields[index])
                new_field_name.SetValue(label)
                self.fe.rename_closure(arg_dict)(None)

                if label.endswith(':'):
                    if valid:
                        result = current_widget.GetLabel()
                        self.assertEqual(label, result)
                        mock_rename_label.assert_called_with(fields[index],
                                                             label)
                    else:
                        result = self.frame.statusbar_warning
                        self.assertEqual(expected, result)
                else:
                    result = current_widget.GetLabel()
                    self.assertEqual(label, result)

    #@unittest.skip("Temporarily skipped")
    def test_undo_closure(self):
        """
        Test that the undo_closure method the undo_button event method.

        _LAST_MOVED can be (new_name, None, 'add'), (label, row, 'hide'), and
        (old_label, label, 'rename')
        """
        err_msg0 = "Invalid undo type '{}'."
        current_widget = wx.StaticText(self.panel, wx.ID_ANY, '')
        bot_grid_sizer = MagicMock()
        w_fg_color_0 = MagicMock()
        w_fg_color_2 = MagicMock()
        widget_labels = [['Yearly Budget Worksheet', False, False],
                         ['Administration:', True, False],
                         ["Bahá'í Chair for World Peace - Reserved Fund:",
                          True, True]]
        arg_dict = {'current_widget': current_widget,
                    'bot_grid_sizer': bot_grid_sizer,
                    'w_fg_color_0': w_fg_color_0,
                    'w_fg_color_2': w_fg_color_2,
                    'widget_labels': widget_labels}
        self.fe._db = MagicMock()
        lc0 = ('New Field:', 1, 'add')
        lm0 = ('New Field:', None, 'add')
        lc1 = ("Bahá'í Chair for World Peace - Reserved Fund:", 'hide')
        lm1 = ("Bahá'í Chair for World Peace - Reserved Fund:", 3, 'hide')
        lc2 = lm2 = ('Administration:', 'Admin:', 'rename')
        lc3 = lm3 = (None, None, 'invalid')

        data = (
            (lc0, 1, lm0, None, None, None),
            (lc1, 3, lm1, True, w_fg_color_0, None),
            (lc1, 3, lm1, False, w_fg_color_2, None),
            (lc2, 2, lm2, None, None, None),
            (lc3, 0, lm3, None, None, err_msg0.format('invalid')),
            )

        for last_changed, row, last_moved, hidden, color, expected in data:
            with (patch('src.config.TomlCreatePanel.last_changed',
                        last_changed),
                  patch('src.tools.FieldEdit._find_widget_row',
                        return_value=row) as mock_find_row,
                  patch('src.config.TomlCreatePanel.undo_change'
                        ) as mock_undo_change,
                  patch('src.tools.FieldEdit._remove_by_position'
                        ) as mock_remove_pos,
                  patch.object(wx.Window, 'SetForegroundColour'
                               ) as mock_set_color):
                if last_changed[-1] == 'add':
                    bot_grid_sizer.GetRows.return_value = 3
                elif last_changed[-1] == 'hide':
                    current_widget.hidden = hidden

                self.fe._LAST_MOVED = last_moved

                if last_changed and last_changed[-1] != 'invalid':
                    self.fe.undo_closure(arg_dict)(None)
                    mock_undo_change.assert_called()
                else:
                    pass

                if last_changed[-1] == 'add':
                    mock_find_row.assert_called_with(arg_dict, last_changed[0])
                    bot_grid_sizer.swap_rows.assert_called()
                    mock_remove_pos.assert_called_with(arg_dict, 0, 0)
                elif last_changed[-1] == 'hide':
                    mock_set_color.assert_called_with(color)
                elif last_changed[-1] == 'rename':
                    result = current_widget.GetLabel()
                    self.assertEqual(last_moved[0], result)
                else:
                    with self.assertRaises(AssertionError) as cm:
                        self.fe.undo_closure(arg_dict)(None)

                    self.fe._db._log.error.assert_called_once_with(expected)

    #@unittest.skip("Temporarily skipped")
    def test__create_static_text(self):
        """
        Test that the _create_static_text method creates an EventStaticText
        widget.
        """
        bot_grid_sizer = MagicMock()
        w_bg_color = MagicMock()
        w_fg_color_0 = MagicMock()
        w_fg_color_2 = MagicMock()
        arg_dict = {'panel_bot': self.panel, 'bot_grid_sizer': bot_grid_sizer,
                    'w_bg_color': w_bg_color, 'w_fg_color_0': w_fg_color_0,
                    'w_fg_color_2': w_fg_color_2}

        data = (
            (True, True, w_fg_color_2),
            (True, False, w_fg_color_0),
            (False, True, w_fg_color_0)
            )

        with (patch.object(wx.Window, 'SetForegroundColour') as mock_set_color,
              patch('src.tools.FieldEdit.event_click_closure'
                    ) as mock_event_clisk):
            for hidable, hidden, color in data:
                self.fe._create_static_text(arg_dict, 'Test Label', 1,
                                            hidable=hidable, hidden=hidden)
                mock_set_color.assert_called_with(color)
                mock_event_clisk.assert_called_with(
                    arg_dict, orig_color=w_bg_color)

    def make_sizer_item(self, window=None, row=None, col=None):
        item = MagicMock()
        item.GetWindow.return_value = window

        if row is not None:
            pos = MagicMock()
            pos.GetRow.return_value = row
            pos.GetCol.return_value = col
            item.GetPos.return_value = pos

        return item

    #@unittest.skip("Temporarily skipped")
    def test__find_widget_row(self):
        """
        Test that the _find_widget_row method returns the widget's row in
        the sizer.
        """
        bot_grid_sizer = MagicMock()
        arg_dict = {'bot_grid_sizer': bot_grid_sizer}

        spacer_item = self.make_sizer_item(window=None, row=0)
        # hasattr(no_label_win, "GetLabel") is False
        no_label_win = MagicMock(spec=[])
        no_label_item = self.make_sizer_item(window=no_label_win, row=1)

        other_win = MagicMock()
        other_win.GetLabel.return_value = "Cancel:"
        other_item = self.make_sizer_item(window=other_win, row=2)

        first_match_win = MagicMock()
        first_match_win.GetLabel.return_value = "Save:"
        first_match_item = self.make_sizer_item(window=first_match_win, row=3)

        second_match_win = MagicMock()
        second_match_win.GetLabel.return_value = "Save:"
        second_match_item = self.make_sizer_item(window=second_match_win,
                                                 row=7)

        non_exist_win = MagicMock()
        non_exist_win.GetLabel.return_value = "Apply:"
        non_exist_item = self.make_sizer_item(window=non_exist_win, row=1)

        children0 = [spacer_item, no_label_item, other_item, first_match_item,
                     second_match_item]
        children1 = [non_exist_item]

        data = (
            (children0, 'Save:', 3),
            (children1, 'Missing:', None)
            )

        for children, label, expected in data:
            bot_grid_sizer.GetChildren.return_value = children
            result = self.fe._find_widget_row(arg_dict, label)
            self.assertEqual(result, expected)
            second_match_win.GetLabel.assert_not_called()

    #@unittest.skip("Temporarily skipped")
    def test__remove_by_position(self):
        """
        Test that the _remove_by_position method returns a True or False
        if a window was removed from the GidBagSizer.
        """
        bot_panel = MagicMock()
        bot_grid_sizer = MagicMock()
        arg_dict = {'panel_bot': bot_panel, 'bot_grid_sizer': bot_grid_sizer}

        first_match_win = MagicMock()
        first_match_win.GetLabel.return_value = "Save:"
        first_match_item = self.make_sizer_item(window=first_match_win,
                                                row=3, col=0)

        second_match_win = MagicMock()
        second_match_win.GetLabel.return_value = "Save:"
        second_match_item = self.make_sizer_item(window=second_match_win,
                                                 row=7, col=0)
        children0 = [first_match_item, second_match_item]

        data = (
            (children0, 7, 0, second_match_item, True),
            (children0, 6, 0, None, False),
            )

        for children, row, col, item, expected in data:
            bot_grid_sizer.GetChildren.return_value = children
            result = self.fe._remove_by_position(arg_dict, row, col)
            self.assertEqual(expected, result)

            if expected:
                window = item.GetWindow.return_value
                bot_grid_sizer.Detach.assert_called_once_with(window)
                window.Destroy.assert_called_once()
                bot_panel.Layout.assert_called_once()
                bot_panel.Refresh.assert_called_once()

    #@unittest.skip("Temporarily skipped")
    def test__turn_off_highlight(self):
        """
        Test that the _turn_off_highlight method turns off the highlighting.
        """
        bot_grid_sizer = MagicMock()
        spin_ctrl = MagicMock()
        new_field_name = MagicMock()
        arg_dict = {'bot_grid_sizer': bot_grid_sizer,
                    'spin_ctrl': spin_ctrl,
                    'new_field_name': new_field_name}
        orig_color = MagicMock()
        bot_grid_sizer.GetRows.return_value = 3
        self.fe._turn_off_highlight(arg_dict, orig_color)
        spin_ctrl.SetValue.assert_called_once_with("")
        new_field_name.SetValue.assert_called_once_with("")
        self.assertIsNone(FieldEdit._FieldEdit__previous_row)
        calls = bot_grid_sizer.highlight_row.call_args_list
        self.assertEqual(calls[0], call(0, orig_color))
        self.assertEqual(calls[1], call(1, orig_color))
        self.assertEqual(calls[2], call(2, orig_color))

    #@unittest.skip("Temporarily skipped")
    def test__stop_call_later(self):
        """
        Test that the _stop_call_later method stops the call later.
        """
        data = (True, False)

        for cl in data:
            if cl:
                FieldEdit._FieldEdit__cl = MagicMock()
                FieldEdit._FieldEdit__cl.IsRunning.return_value = True

            self.fe._stop_call_later()

            if cl:
                FieldEdit._FieldEdit__cl.Stop.assert_called_once()
                self.assertIsNone(self.fe._FieldEdit__cl)
            else:
                self.assertIsNone(FieldEdit._FieldEdit__cl)

            FieldEdit._FieldEdit__cl = None

    #@unittest.skip("Temporarily skipped")
    def test__update_screen_size(self):
        """
        Test that the _update_screen_size method updates the bottom
        panel's size.
        """
        bot_panel = MagicMock()
        arg_dict = {'panel_bot': bot_panel}
        bot_panel.SetupScrolling = MagicMock()

        with patch.object(wx, 'CallLater') as mock_call_later:
            self.fe._update_screen_size(arg_dict)
            wx.CallLater.assert_called_once_with(100, bot_panel.SetupScrolling,
                                                 rate_x=20, rate_y=40)

    #@unittest.skip("Temporarily skipped")
    def test__description(self):
        """
        Test that the _description method returns a description string.
        """
        result = self.fe._description
        self.assertIn('This page allows you ', result)
