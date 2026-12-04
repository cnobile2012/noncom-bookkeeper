# -*- coding: utf-8 -*-
#
# tests/test_tools.py
#
__docformat__ = "restructuredtext en"

#import copy
import wx
import unittest

from unittest.mock import patch

from src.tools import ShortCuts, FieldEdit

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

        mock_destroy.assert_called_once_with()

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
        #self._set = Settings()
        #self._set.testing = True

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

    @unittest.skip("Temporarily skipped")
    def test_on_idle_closure(self):
        """
        Test that the on_idle_closure method
        """

    @unittest.skip("Temporarily skipped")
    def test__panel_top(self):
        """
        Test that the _panel_top method
        """

    @unittest.skip("Temporarily skipped")
    def test_button_save_closure(self):
        """
        Test that the button_save_closure method
        """

    @unittest.skip("Temporarily skipped")
    def test_save_callback(self):
        """
        Test that the save_callback method
        """

    @unittest.skip("Temporarily skipped")
    def test_button_cancel_closure(self):
        """
        Test that the button_cancel_closure method
        """

    @unittest.skip("Temporarily skipped")
    def test_cancel_callback(self):
        """
        Test that the cancel_callback method
        """

    @unittest.skip("Temporarily skipped")
    def test__reset_panel(self):
        """
        Test that the _reset_panel method
        """

    @unittest.skip("Temporarily skipped")
    def test__panel_bot(self):
        """
        Test that the _panel_bot method
        """

    @unittest.skip("Temporarily skipped")
    def test_bind_events(self):
        """
        Test that the bind_events method
        """

    @unittest.skip("Temporarily skipped")
    def test_selection_closure(self):
        """
        Test that the selection_closure method
        """

    @unittest.skip("Temporarily skipped")
    def test_event_click_closure(self):
        """
        Test that the event_click_closure method
        """

    @unittest.skip("Temporarily skipped")
    def test_swap_rows_closure(self):
        """
        Test that the swap_rows_closure method
        """

    @unittest.skip("Temporarily skipped")
    def test__create_widgets(self):
        """
        Test that the _create_widgets method
        """

    @unittest.skip("Temporarily skipped")
    def test__destroy_panel(self):
        """
        Test that the _destroy_panel method
        """

    @unittest.skip("Temporarily skipped")
    def test_add_closuer(self):
        """
        Test that the add_closuer method
        """

    @unittest.skip("Temporarily skipped")
    def test_hide_closuer(self):
        """
        Test that the hide_closuer method
        """

    @unittest.skip("Temporarily skipped")
    def test_rename_closuer(self):
        """
        Test that the rename_closuer method
        """

    @unittest.skip("Temporarily skipped")
    def test_undo_closuer(self):
        """
        Test that the undo_closuer method
        """

    @unittest.skip("Temporarily skipped")
    def test__create_static_text(self):
        """
        Test that the _create_static_text method
        """

    @unittest.skip("Temporarily skipped")
    def test__find_widget_row(self):
        """
        Test that the _find_widget_row method
        """

    @unittest.skip("Temporarily skipped")
    def test__remove_by_position(self):
        """
        Test that the _remove_by_position method
        """

    @unittest.skip("Temporarily skipped")
    def test__turn_off_highlight(self):
        """
        Test that the _turn_off_highlight method
        """

    @unittest.skip("Temporarily skipped")
    def test__stop_call_later(self):
        """
        Test that the _stop_call_later method
        """

    @unittest.skip("Temporarily skipped")
    def test__update_screen_size(self):
        """
        Test that the _update_screen_size method
        """

    @unittest.skip("Temporarily skipped")
    def test__description(self):
        """
        Test that the _description method
        """
