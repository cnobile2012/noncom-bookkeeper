# -*- coding: utf-8 -*-
#
# test/test_utilities.py
#
__docformat__ = "restructuredtext en"

import os
import unittest
import wx
import asyncio
import threading

from unittest.mock import call, patch, MagicMock

from . import log, check_flag, patchers
from src.utilities import (
    make_name, Borg, AsyncEventLoop, StoreObjects, GridBagSizer,
    ConfirmationDialog, _ClickPosition, WidgetEvent, EventStaticText,
    MutuallyExclusiveWidgets)
from src.custom_widgets import ColorCheckBoxEvent, ColorCheckBox

from .base_database_test import BaseAsyncTests


class TestFunctions(unittest.TestCase):

    def __init__(self, name):
        super().__init__(name)

    #@unittest.skip("Temporarily skipped")
    def test_make_name(self):
        """
        Test that the make_name function correctly converts a DB name
        from a label.
        """
        data = (
            ('Test Field:', 'test_field'),
            ('Total Outstanding Bills (Previous Year):',
             'total_outstanding_bills_previous_year'),
            ("National Bahá'í Fund:", "national_baháí_fund"),
            ("Ayyám-i-Há:", "ayyám_i_há"),
            ("'Aẓamat:", "aẓamat"),
            )

        for label, expected in data:
            result = make_name(label)
            self.assertEqual(expected, result)


class TestBorg(unittest.TestCase):

    def __init__(self, name):
        super().__init__(name)

    def setUp(self):
        class A(Borg):
            foo = False

            def __init__(self, value='', *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.value = value

            def do_domething(self):
                self.foo = True
                self.bar = True

            def get_state(self):
                return self.__dict__

        class B(A):
            pass

        self.A = A
        self.B = B

    #@unittest.skip("Temporarily skipped")
    def test_normal_borg_pattern(self):
        """
        Test that the normal Borg pattern works. This is when two instances
        of the same class have the same data in them.
        """
        a0 = self.A()
        a1 = self.A()
        b = self.B()
        data = (
            (a0, None, a1, 'foo', False),
            (a0, None, b, 'foo', False),
            (a0, 'do_domething', a1, 'foo', True),
            (a0, None, a1, 'bar', True),
            (a0, None, b, 'foo', True),
            (a0, None, b, 'bar', True),
            )
        msg = "Expected {}, found {}."

        for a0, method, a1, var, expected in data:
            if method:
                getattr(a0, method)()

            result0 = getattr(a0, var)
            result1 = getattr(a1, var)
            self.assertEqual(expected, result0, msg.format(expected, result0))
            self.assertEqual(expected, result1, msg.format(expected, result1))

    #@unittest.skip("Temporarily skipped")
    def test_normal_borg_pattern_with_arg(self):
        """
        Test that the normal Borg pattern with args works.
        """
        a = self.A()
        b = self.B()
        c = self.A('Something')
        data = (
            (a, b, c, 'value', 'Something'),
            )
        msg = "Expected '{}', found '{}'."

        for a, b, c, var, expected in data:
            result0 = getattr(a, var)
            result1 = getattr(b, var)
            result2 = getattr(c, var)
            self.assertEqual(expected, result0, msg.format(expected, result0))
            self.assertEqual(expected, result1, msg.format(expected, result1))
            self.assertEqual(expected, result2, msg.format(expected, result2))

    #@unittest.skip("Temporarily skipped")
    def test_setattr_protected_attributes(self):
        """
        Test that the __setattr__ assign protected attributes cannot
        be reassigned.
        """
        a = self.A()

        for name in ('_state', '_instances', '_lock'):
            with self.subTest(name=name):
                with self.assertRaises(AttributeError):
                    setattr(a, name, None)

    #@unittest.skip("Temporarily skipped")
    def test_clear_state(self):
        """
        Test that the clear_state clears the entire Borg state.
        This method is used in testing only.
        """
        a = self.A()
        self.assertTrue(a._state)
        self.assertTrue(a._instances)
        a.clear_state()
        self.assertFalse(a._state)
        self.assertFalse(a._instances)


class TestAsyncEventLoop(unittest.TestCase):

    def __init__(self, name):
        super().__init__(name)

    def setUp(self):
        self.ael = AsyncEventLoop()

    def tearDown(self):
        self.ael = None

    #@unittest.skip("Temporarily skipped")
    def test_run_async(self):
        """
        Test that the run_async method runs an async method without the need
        for using the await keyword.
        """
        test = {'test_var': False}

        async def test_function(test):
            test['test_var'] = True
            return test

        self.assertFalse(test['test_var'])
        result = self.ael.run_async(test_function(test))
        self.assertTrue(result['test_var'])

    #@unittest.skip("Temporarily skipped")
    def test_stop(self):
        """
        Test that the stop method stops all threads and event loops.
        """
        self.addCleanup(self.ael.stop)

        task_started = threading.Event()
        task_cancelled = threading.Event()

        async def background_task():
            task_started.set()
            try:
                await asyncio.Event().wait()
            finally:
                task_cancelled.set()

        async def start_task():
            asyncio.create_task(background_task())
            await asyncio.sleep(0)

        # Start the background task.
        self.ael.run_async(start_task())

        self.assertTrue(task_started.wait(timeout=2))

        # Stop the event loop.
        self.ael.stop()

        self.assertTrue(task_cancelled.is_set())
        self.assertFalse(self.ael._AsyncEventLoop__thread.is_alive())
        self.assertTrue(self.ael._AsyncEventLoop__loop.is_closed())


class TestStoreObjects(unittest.TestCase):

    def __init__(self, name):
        super().__init__(name)

    #@unittest.skip("Temporarily skipped")
    def test_shared_state(self):
        a = StoreObjects()
        b = StoreObjects()
        expected = 'bar'
        a.set_object('foo', expected)
        value = b.get_object('foo')
        msg = f"Expected {expected}, found {value}"
        self.assertEqual(expected, value, msg)  # Shared state

    #@unittest.skip("Temporarily skipped")
    def test_get_nonexistent_key(self):
        value = StoreObjects().get_object('missing')
        msg = f"Expected 'None', found {value}"
        self.assertIsNone(value)

    #@unittest.skip("Temporarily skipped")
    def test_set_and_get_object(self):
        """
        Test that the set_object and get_object methods correctly sets
        and gets an object.
        """
        key = 'NS'
        expect = 'Nothing special'
        StoreObjects().set_object(key, expect)
        found = StoreObjects().get_object(key)
        msg = f"Expected {expect}, found {found}."
        self.assertEqual(expect, found, msg)


class BaseTests(BaseAsyncTests):

    def __init__(self, name):
        super().__init__(name)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.create_objects(cls)

    def create_objects(self):
        self.gbs = GridBagSizer()
        self.frame.SetSizer(self.gbs)
        widget = EventStaticText(self.frame, wx.ID_ANY,
                                 label="Two column wide text (move me).",
                                 style=0)
        self.gbs.Add(widget, (0, 0), (1, 2), wx.ALL, 6)
        num_widgets = 13
        num = 0

        for idx in range(num_widgets):
            dec = idx % 3
            if not dec: num += 1
            label = f"Widget {num}.{dec}"
            widget = EventStaticText(self.frame, -1, label, style=0)
            pos, span = (num, dec), (1, 1)
            self.gbs.Add(widget, pos, span, wx.ALIGN_CENTER | wx.ALL, 6)


class TestGridBagSizer(BaseTests):
    """
    Test if GridBagSizer gets swapped correctly.
    The GBS items use the following grid.

    Row Column 1    Column 2    Column 3
    --------------------------------------
    1   Two column wide text (move me).
    2   Widget 1.0  Widget 1.1  Widget 1.2
    3   Widget 2.0  Widget 2.1  Widget 2.2
    4   Widget 3.0  Widget 3.1  Widget 3.2
    5   Widget 4.0  Widget 4.1  Widget 4.2
    6   Widget 5.0
    """

    def __init__(self, name):
        super().__init__(name)

    def setUp(self):
        check_flag(self.__class__.__name__)

    def check_rows(self, row, test_row):
        """
        """
        msg = "Expected 'Widget {}' found '{}'"
        values = list(test_row)
        cols = self.gbs.GetCols()

        for span, txt in test_row:
            if span > len(test_row):
                values.append((span, txt))

        num = len(values)

        for col in range(cols):
            if col < num:
                item = self.gbs.FindItemAtPosition((row, col))
                window = item.GetWindow()
                label = window.GetLabel()
                span, txt = values[col]
                self.assertIn(str(txt), label, msg.format(num, label))
            else:
                break

    #@unittest.skip("Temporarily skipped")
    def test_gbs_swap_rows_3_items_in_row(self):
        """
        Test that two rows are swapped correctly.
        """
        row0 = 1
        row1 = 2
        # Test that row0 is in its starting position.
        test_row = [(1, 1.0), (1, 1.1), (1, 1.2)]
        self.check_rows(row0, test_row)
        # Test that row1 is in its starting position.
        test_row = [(1, 2.0), (1, 2.1), (1, 2.2)]
        self.check_rows(row1, test_row)

        # Do the swap.
        self.gbs.swap_rows(row0, row1)

        # Test that row0 is in its ending position.
        test_row = [(1, 1.0), (1, 1.1), (1, 1.2)]
        self.check_rows(row1, test_row)
        # Test that row1 is in its ending position.
        test_row = [(1, 2.0), (1, 2.1), (1, 2.2)]
        self.check_rows(row0, test_row)

    #@unittest.skip("Temporarily skipped")
    def test_gbs_swap_rows_1_item_in_row(self):
        """
        Test that two rows are swapped correctly. row0 has a span of 2 and
        row1 has a span of 1.
        """
        row0 = 0
        row1 = 5
        # Test that row0 is in its starting position.
        test_row = [(2, 'Two column')]
        self.check_rows(row0, test_row)
        # Test that row1 is in its starting position.
        test_row = [(1, 5.0)]
        self.check_rows(row1, test_row)

        # Do the swap.
        self.gbs.swap_rows(row0, row1)

        # Test that row0 is in its ending position.
        test_row = [(1, 'Two column')]
        self.check_rows(row1, test_row)
        # Test that row1 is in its ending position.
        test_row = [(1, 5.0)]
        self.check_rows(row0, test_row)

    #@unittest.skip("Temporarily skipped")
    def test_highlight_row(self):
        """
        Test that a widget has it's background color changed.
        """
        def find_widget(row):
            windows = []

            for item in self.gbs.GetChildren():
                if item.GetPos()[0] == row:
                    windows.append(item.GetWindow())

            return windows

        row = 0
        # Test that the current color is the default.
        windows = find_widget(row)
        expected_color = (32, 35, 38, 255)

        for w in windows:
            found_color = w.GetBackgroundColour()
            msg = f"Expected {expected_color} found {found_color}."
            self.assertEqual(expected_color, found_color, msg)

        # Test that the color changed.
        expected_color = (29, 0, 255, 255)
        new_color = wx.Colour(*expected_color)
        self.gbs.highlight_row(row, new_color)
        windows = find_widget(row)

        for w in windows:
            found_color = w.GetBackgroundColour()
            msg = f"Expected {expected_color} found {found_color}."
            self.assertEqual(expected_color, found_color, msg)


class TestConfirmationDialog(BaseAsyncTests):

    def __init__(self, name):
        super().__init__(name)
        self.frame = None

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        patchers(cls)

    def setUp(self):
        check_flag(self.__class__.__name__)

    def tearDown(self):
        if self.frame: self.frame.Destroy()

    def setup_config_dialog(self, msg, cap, *, bg_color=None, fg_color=None):
        self.frame = wx.Frame(None)
        cd = ConfirmationDialog(self.frame, msg, cap, bg_color=bg_color,
                                fg_color=fg_color)

    def check_widgets(self, bg_color, fg_color, msg):
        # Test that the widgets have the proper properties.
        dialog = self.frame.GetChildren()[0]
        buttom_labels = ('Cancel', 'OK')
        color_msg = f"Color expected {bg_color} found {{}}."
        message_msg = f"Message wxpected '{msg}' found '{{}}'."

        for child in dialog.GetChildren():
            name = child.__class__.__name__

            if name == "StaticText":
                found_color = child.GetBackgroundColour()
                self.assertEqual(bg_color, found_color,
                                 color_msg.format(found_color))
                found_color = child.GetForegroundColour()
                self.assertEqual(fg_color, found_color,
                                 color_msg.format(found_color))
                found_msg = child.GetLabel()
                self.assertEqual(msg, found_msg,
                                 message_msg.format(found_msg))
            elif name == "Button":
                text = child.GetLabelText()
                msg = (f"Button text expected one of '{buttom_labels}' "
                       f"found '{text}'")
                self.assertIn(text, buttom_labels, msg)
            else:
                expected = 'StaticLine'
                msg = f"Expected '{expected}' found {name}"
                self.assertEqual(expected, name, msg)

    #@unittest.skip("Temporarily skipped")
    def test_creating_a_confirmation_dialog_with_defaults(self):
        """
        Test that a confirmation dialog is properly created with
        default values.
        """
        dlg_msg = "Test Default Message"
        caption = "Test Default Caption"
        self.setup_config_dialog(dlg_msg, caption)
        dialog = self.frame.GetChildren()[0]
        # Test that the dialog has the proper properties.
        default_bg_color = (255, 255, 127, 255)
        default_fg_color = (255, 0, 0, 255)
        found_color = dialog.GetBackgroundColour()
        msg = (f"Background color expected '{default_bg_color}' "
               f"found '{found_color}'.")
        self.assertEqual(default_bg_color, found_color, msg)
        found_cap = dialog.GetTitle()
        msg = f"Caption expected '{caption}' found '{found_cap}'."
        self.assertEqual(caption, found_cap, msg)
        self.check_widgets(default_bg_color, default_fg_color, dlg_msg)

    #@unittest.skip("Temporarily skipped")
    def test_creating_a_confirmation_dialog_with_updated_values(self):
        """
        Test that a confirmation dialog is properly created with
        updated values.
        """
        dlg_msg = "Test Updated Message"
        caption = "Test Updated Caption"
        new_bg_color = (255, 247, 236, 255)  # Oyster
        new_fg_color = (0, 0, 127, 255)      # Dark Gray
        self.setup_config_dialog(dlg_msg, caption, bg_color=new_bg_color,
                                 fg_color=new_fg_color)
        dialog = self.frame.GetChildren()[0]
        # Test that the dialog has the proper properties.
        found_color = dialog.GetBackgroundColour()
        msg = (f"Background color expected '{new_bg_color}' "
               f"found '{found_color}'.")
        self.assertEqual(new_bg_color, found_color, msg)
        found_cap = dialog.GetTitle()
        msg = f"Caption expected '{caption}' found '{found_cap}'."
        self.assertEqual(caption, found_cap, msg)
        self.check_widgets(new_bg_color, new_fg_color, dlg_msg)

    #@unittest.skip("Temporarily skipped")
    def test_okay(self):
        """
        Test that the okay method processes the callback.
        """
        def callback(arg0, arg1):
            pass

        args = ('', '')
        cd = ConfirmationDialog(self.frame, '', '', callback=callback,
                                cb_args=args)
        event = wx.CommandEvent(wx.wxEVT_BUTTON)

        with (patch.object(cd, 'callback') as mock_callback,
              patch.object(event, 'Skip') as mock_skip):
            cd.okay(event)
            mock_callback.assert_called_once_with(*args)
            mock_skip.assert_called_once()

    #@unittest.skip("Temporarily skipped")
    def test_cancel(self):
        """
        Test that the cancel method destroys the dialog box.
        """
        cd = ConfirmationDialog(self.frame, '', '')

        with patch.object(cd, 'Destroy') as mock_destroy:
            cd.cancel(None)
            mock_destroy.assert_called_once()


class Test_ClickPosition(unittest.TestCase):
    """
    The _ClickPosition() class uses the Borg pattern.
    """

    def __init__(self, name):
        super().__init__(name)

    def setUp(self):
        check_flag(self.__class__.__name__)
        self.widget_name = "NewWidget"
        # Get rid of any previous data, since we are dealing with a
        # borg class.
        self.cp = _ClickPosition()
        self.cp._new_types.clear()

    #@unittest.skip("Temporarily skipped")
    def test_get_new_event_type(self):
        """
        Test that a new even type is returned from wxPython.
        """
        event_type = self.cp.get_new_event_type(self.widget_name)
        msg = f"Event type expected an integer found {event_type}."
        self.assertTrue(isinstance(event_type, int), msg)

    #@unittest.skip("Temporarily skipped")
    def test_get_click_position_event_type_not_set(self):
        """
        Test that get_click_position() rases an AssertionError.
        """
        err_msg = "get_new_event_type"

        with self.assertRaises(AssertionError) as cm:
            self.cp.get_click_position(self.widget_name)

        message = str(cm.exception)
        msg = f"Error message expected {err_msg} found {message}"
        self.assertIn(err_msg, message, msg)

    #@unittest.skip("Temporarily skipped")
    def test_get_click_position_event_type(self):
        """
        Test that get_click_position() returns the new event.
        """
        event_type = self.cp.get_new_event_type(self.widget_name)
        event = self.cp.get_click_position(self.widget_name)
        expected = 'wx.core.PyEventBinder'
        msg = f"Event expected '{expected}' found {event}."
        self.assertIn(expected, str(event), msg)


class TestWidgetEvent(BaseTests):
    """
    Test the WidgetEvent class. This class stores values of the widget and
    puts them on the event object that is passed to event handlers.
    """

    def __init__(self, name):
        super().__init__(name)

    def setUp(self):
        self.we = WidgetEvent(1000, wx.ID_ANY)

    #@unittest.skip("Temporarily skipped")
    def test_get_value_and_set_value(self):
        """
        Test that the get_value and set_value work correctly.
        """
        result = self.we.get_value()
        self.assertIsNone(result)
        value = "Anything"
        self.we.set_value(value)
        result = self.we.get_value()
        self.assertEqual(value, result)

    #@unittest.skip("Temporarily skipped")
    def test_get_window_and_set_window(self):
        """
        Test that the get_window and set_window work correctly.
        """
        result = self.we.get_window()
        self.assertIsNone(result)
        value = "Anything"
        self.we.set_window(value)
        result = self.we.get_window()
        self.assertEqual(value, result)


class TestEventStaticText(BaseTests):

    def __init__(self, name):
        super().__init__(name)

    def setUp(self):
        check_flag(self.__class__.__name__)
        # Shrink footprint to near-nothing
        self.frame.SetSize((1, 1))
        # Fully transparent — still "shown" for ClientToScreen
        transparent_ok = self.frame.SetTransparent(0)
        self.frame.Show()

        if not transparent_ok:
            log.warning("No compositor active — window will be a small but "
                        "visible dot.")

    def get_widget(self, index=0):
        return self.frame.GetChildren()[index]

    def simulate_left_click(self, widget):
        """
        Thanks to OpenAI for this method.
        """
        simulator = wx.UIActionSimulator()
        rect = widget.GetScreenRect()
        center = rect.GetPosition() + rect.GetSize() / 2
        simulator.MouseMove(center)
        simulator.MouseClick()

    #@unittest.skip("Temporarily skipped")
    def test_new_event_type(self):
        """
        Test that a new event type is returned.
        """
        widget = self.get_widget()
        event_type = widget.new_event_type
        msg = f"Event type expected an integer found {event_type}."
        self.assertTrue(isinstance(event_type, int), msg)

    #@unittest.skip("Temporarily skipped")
    def test_EVT_CLICK_POSITION(self):
        """
        Test that a new event is returned.
        """
        widget = self.get_widget()
        event = widget.EVT_CLICK_POSITION
        expected = 'wx.core.PyEventBinder'
        msg = f"Event expected '{expected}' found {event}."
        self.assertIn(expected, str(event), msg)

    #@unittest.skip("Temporarily skipped")
    def test_WidgetEvent_data(self):
        """
        Test that the WidgetEvent data returns properly.
        """
        widget = self.get_widget(1)
        expected_label = widget.GetLabel()

        def event_click(event):
            # Test the position.
            expected = (1, 0)
            value = event.get_value()
            msg = f"Value expected '{expected}' found '{value}'."
            self.assertEqual(expected, value, msg)
            # Test the window.
            window = event.get_window()
            label = window.GetLabel()
            msg = f"Label expected '{expected_label}' found '{label}'."
            self.assertEqual(expected_label, label, msg)
            self.app.ExitMainLoop()

        self.frame.Bind(widget.EVT_CLICK_POSITION, event_click,
                        id=widget.GetId())
        self.simulate_left_click(widget)
        wx.CallLater(250, self.app.ExitMainLoop)
        self.app.MainLoop()


class FakeParent(wx.Frame, MutuallyExclusiveWidgets):

    def __init__(self):
        wx.Frame.__init__(self, None)
        self._tcp = MagicMock()
        self.w_fg_color = wx.Colour(50, 50, 204, 255)     # Dark Blue
        self.w_bg_color = wx.Colour(255, 253, 208, 255)   # Cream
        self.w1_bg_color = wx.Colour(222, 237, 230, 255)  # Gray
        self.default = wx.Colour(20, 22, 24, 255)
        self.tc_width = 130
        self.initializing = False
        self.dirty = False
        self.gbs = MagicMock()

    def set_dirty_flag(self, event):
        pass


class TestMutuallyExclusiveWidgets(unittest.TestCase):

    def __init__(self, name):
        super().__init__(name)

    def setUp(self):
        check_flag(self.__class__.__name__)

        if not wx.GetApp():
            self.app = wx.App(False)

        self.mew = FakeParent()

    def tearDown(self):
        self.mew = None

        if wx.GetApp():
            wx.GetApp().Destroy()

    #@unittest.skip("Temporarily skipped")
    def test_checkboxes_setter_getter_reset_checkboxes(self):
        """
        Test that the checkboxes setter, getter, and reset_checkboxes
        properties and method.
        """
        self.mew.reset_checkboxes()
        result = self.mew.checkboxes
        self.assertEqual([], result)
        value = 'Some String'
        self.mew.checkboxes = value
        result = self.mew.checkboxes
        self.assertEqual([value], result)
        self.mew.reset_checkboxes()
        result = self.mew.checkboxes
        self.assertEqual([], result)

    #@unittest.skip("Temporarily skipped")
    def test_textctrls_setter_getter_reset_textctrls(self):
        """
        Test that the textctrls setter, getter, and reset_textctrls
        properties and method.
        """
        self.mew.reset_textctrls()
        result = self.mew.textctrls
        self.assertEqual([], result)
        value = 'Some String'
        self.mew.textctrls = value
        result = self.mew.textctrls
        self.assertEqual([value], result)
        self.mew.reset_textctrls()
        result = self.mew.textctrls
        self.assertEqual([], result)

    #@unittest.skip("Temporarily skipped")
    def test_expenses_ctrls_setter_getter_reset_expense_ctrls(self):
        """
        Test that the expenses_ctrls setter, getter, and reset_expense_ctrls
        properties and method.
        """
        self.mew.reset_expenses_ctrls()
        result = self.mew.expenses_ctrls
        self.assertEqual([], result)
        value = 'Some String'
        self.mew.expenses_ctrls = value
        result = self.mew.expenses_ctrls
        self.assertEqual([value], result)
        self.mew.reset_expenses_ctrls()
        result = self.mew.expenses_ctrls
        self.assertEqual([], result)

    #@unittest.skip("Temporarily skipped")
    def test_create_widgets(self):
        exp_titles = ['local_baháí_expenses', 'national_baháí_funds',
                      'continental_and_international_funds', 'regional_funds',
                      'area_funds']
        labels0 = ['expenses', 'Rent:', 'Utilities:', 'Other:', 'Stuff:']
        labels1 = ['&local_baháí_expenses', '@Administration:', '@Education:']
        labels2 = ['transaction', 'Contribution:', 'Distribution:', 'Expense:',
                   'Other:']

        data = (
            (labels0, 2, 2, 'top', 2, 4, False, 4),
            (labels1, 0, 2, 'bottom', 0, 2, False, 2),
            (labels2, 4, 0, 'top', 4, 0, True, 4),
            )

        for (labels, num_cb, num_txt, cb_pos, ccbs_pos_idx, ctrl_pos_idx,
             search, expected) in data:
            with (patch.object(self.mew, '_create_ccbs',
                               return_value=ccbs_pos_idx) as mock_ccbs,
                  patch.object(self.mew, '_create_ctrls',
                               return_value=ctrl_pos_idx) as mock_ctrls,
                  patch.object(self.mew._tcp, 'category_titles',
                               return_value=exp_titles) as mock_cat_titles):
                result = self.mew.create_widgets(num_cb, num_txt, cb_pos,
                                                 labels, 0, search=search)
                self.assertEqual(expected, result)

            category = labels[0]

            if category.endswith('expenses'):
                tmp_lbls = [f"{category[0]}expenses"] + labels[1:]
            else:
                if search:
                    tmp_lbls = [lbl for lbl in labels
                                if lbl not in ('@Amount:', '%Balance:')]
                    num_txt -= len(labels) - len(tmp_lbls)
                else:
                    tmp_lbls = labels

            if cb_pos == 'top':
                mock_ccbs.assert_called_once_with(num_cb, labels, 0)
                lbls = [labels[0]] + labels[num_cb+1:]
                mock_ctrls.assert_called_once_with(num_txt, lbls, ccbs_pos_idx)
            else:
                mock_ctrls.assert_called_with(num_txt, tmp_lbls, 0)
                lbls = [labels[0]] + labels[num_txt+1:]
                mock_ccbs.assert_called_with(num_cb, lbls, ctrl_pos_idx)

    #@unittest.skip("Temporarily skipped")
    def test_create_widgets_bindings(self):
        exp_titles = ['local_baháí_expenses', 'national_baháí_funds',
                      'continental_and_international_funds', 'regional_funds',
                      'area_funds']
        checkbox = MagicMock()
        textctrl = MagicMock()
        labels0 = ['transaction', 'Contribution:', 'Distribution:', 'Expense:',
                   'Other:']
        labels1 = ['$reference', 'OCS:', 'Check:', 'Receipt:', 'Deposit:',
                   'Number:']
        labels2 = ['bank', '@Deposit Amount:', '@Check Amount:',
                   '@Dedit Amount:', '@OCS Amount:', '%Balance:']
        labels3 = ['!bank', '@Deposit Amount:', '@Check Amount:',
                   '@Dedit Amount:', '@OCS Amount:', '%Balance:']

        data = (
            (labels0, 4, 0, 'top'),
            (labels1, 4, 1, 'top'),
            (labels2, 3, 2, 'top'),
            (labels3, 3, 2, 'top'),
            )

        for labels, num_cb, num_txt, cb_pos in data:
            with (patch.object(self.mew, '_create_ccbs',
                               side_effect=lambda *args: 0),
                  patch.object(self.mew, '_create_ctrls',
                               side_effect=lambda *args: 0),
                  patch.object(self.mew, 'reset_checkboxes',
                               side_effect=lambda: setattr(
                                   self.mew, 'checkboxes', checkbox)),
                  patch.object(self.mew, 'reset_textctrls',
                               side_effect=lambda: setattr(
                                    self.mew, 'textctrls', textctrl)),
                  patch.object(self.mew._tcp, 'category_titles',
                               return_value=exp_titles) as mock_cat_titles):
                self.mew.create_widgets(num_cb, num_txt, cb_pos, labels)

            checkbox.Bind.assert_called()
            textctrl.Bind.assert_called()

    #@unittest.skip("Temporarily skipped")
    def test__create_ccbs(self):
        """
        Test that the _create_ccbs method properly creates the
        ColorCheckBox objects.
        """
        st = MagicMock()
        cb = MagicMock()
        labels0 = ['bank', '@Deposit Amount:', '@Check Amount:',
                   '@Dedit Amount:', '@OCS Amount:', '%Balance:']
        labels1 = ['coh', '@Deposit:', '*Check:']
        data = (
            (4, labels0, 0, False, 4),
            (2, labels1, 2, True, 4),  # read_only = True
            )
        num_cb_count = 0

        for num_cb, labels, pos_idx, read_only, expected in data:
            with (patch('wx.StaticText', return_value=st) as mock_st,
                  patch('src.utilities.ColorCheckBox', return_value=cb
                        ) as mock_cb):
                num_cb_count += num_cb
                result = self.mew._create_ccbs(num_cb, labels, pos_idx)
                self.assertEqual(expected, result)

                # StaticText
                mock_st.assert_called()
                st.SetForegroundColour.assert_called_with(self.mew.w_fg_color)

                # ColorCheckBox
                cb.SetForegroundColour.assert_called_with(self.mew.w_fg_color)
                cb.SetMinSize.assert_called_with((16, 16))
                cb.category == labels[0]
                mock_cb.assert_called()
                self.assertEqual(mock_cb.call_count, num_cb)
                self.assertEqual(self.mew.gbs.Add.call_count, num_cb_count * 2)

                if read_only:
                    cb.SetReadOnly.assert_called()
                else:
                    cb.SetReadOnly.assert_not_called()

    #@unittest.skip("Temporarily skipped")
    def test__create_ctrls(self):
        """
        Test that the _create_ctrls method properly creates the StaticText
        and TextCtrl objects.
        """
        st = MagicMock()
        tc = MagicMock()
        labels0 = ['bank', '*Date:', '@Deposit Amount:', '@Check Amount:',
                   '@Dedit Amount:', '%Balance:', 'Stuff:']
        labels1 = ['expenses', '@Local Fund:']

        data = (
            (6, labels0, 0, 6),
            (1, labels1, 7, 8),
            )
        num_txt_count = 0

        for num_txt, labels, pos_idx, expected in data:
            with (patch('wx.StaticText', return_value=st) as mock_st,
                  patch('wx.TextCtrl', return_value=tc) as mock_tc):
                num_txt_count += num_txt
                self.mew.reset_expenses_ctrls()
                result = self.mew._create_ctrls(num_txt, labels, pos_idx)
                self.assertEqual(expected, result)

                # StaticText
                mock_st.assert_called()
                st.SetForegroundColour.assert_called_with(self.mew.w_fg_color)

                # TextCtrl
                mock_tc.assert_called()
                tc.Enable.assert_called_with(False)
                calls = tc.SetBackgroundColour.call_args_list
                self.assertEqual(calls[0], call(wx.Colour(222, 237, 230, 255)))
                self.assertEqual(calls[1], call(wx.Colour(255, 253, 208, 255)))
                self.assertEqual(calls[2], call(wx.Colour(255, 253, 208, 255)))
                self.assertEqual(calls[3], call(wx.Colour(255, 253, 208, 255)))
                self.assertEqual(calls[4], call(wx.Colour(222, 237, 230, 255)))
                self.assertEqual(calls[5], call(wx.Colour(255, 253, 208, 255)))

                if len(calls) == 7:
                    self.assertEqual(calls[6],
                                     call(wx.Colour(255, 253, 208, 255)))

                tc.SetForegroundColour.assert_called_with(self.mew.w_fg_color)
                tc.SetMinSize.assert_called_with((self.mew.tc_width, 26))
                tc.financial = False if labels[1][0] == '*' else True
                tc.category == labels[0]

                if tc.financial:
                    if labels[0] == 'expenses':
                        tc.Bind.assert_called_with(wx.EVT_TEXT,
                                                   self.mew.on_expense_changed)
                        self.assertEqual(self.mew.expenses_ctrls, [tc])
                    else:
                        tc.Bind.assert_called_with(wx.EVT_TEXT,
                                                   self.mew.set_dirty_flag)

                self.assertEqual(self.mew.gbs.Add.call_count, num_txt_count*2)

    #@unittest.skip("Temporarily skipped")
    def test_on_expense_changed(self):
        """
        Test that the on_expense_changed method sets the TextCtrl with
        a decimal value.
        """
        event = wx.CommandEvent(wx.wxEVT_TEXT)
        tc0 = MagicMock()
        tc1 = MagicMock()
        ctrls0 = [tc0, tc1]

        data = (
            (False, ctrls0, '1000', '', '1000.00'),
            (True, ctrls0, '', '1000', '1000.00'),
            )

        with patch.object(event, 'Skip') as mock_skip:
            for init, ctrls, val0, val1, expected in data:
                tc0.GetValue.return_value = val0
                tc1.GetValue.return_value = val1
                self.mew.reset_expenses_ctrls()

                for ctrl in ctrls:
                    self.mew.expenses_ctrls = ctrl

                if init:
                    self.assertTrue(self.mew.dirty)
                else:
                    self.assertFalse(self.mew.dirty)

                self.mew.balance_ctrl = MagicMock()
                self.mew.on_expense_changed(event)
                calls = self.mew.balance_ctrl.SetValue.call_args_list
                self.assertEqual(calls[0], call(expected))
                mock_skip.assert_called()

    #@unittest.skip("Temporarily skipped")
    def test_on_checkbox_selected_wrapper(self):
        """
        Test that the on_checkbox_selected_wrapper returns the
        on_checkbox_selected handler.
        """
        event = ColorCheckBoxEvent()
        cb0 = ColorCheckBox(self.mew, wx.ID_ANY, name="")
        cb1 = ColorCheckBox(self.mew, wx.ID_ANY, name="")
        ccb0 = [cb0, cb1]
        tc0 = wx.TextCtrl(self.mew, wx.ID_ANY, name="")
        tc1 = wx.TextCtrl(self.mew, wx.ID_ANY, name="")
        ctrls0 = [tc0, tc1]

        data = (
            (True, '', ccb0, []),
            (False, '', ccb0, []),
            (True, '$bank', [], ctrls0),
            (False, '$bank', [], ctrls0),
            (True, 'bank', [], ctrls0),
            (False, 'bank', [], ctrls0),
            )

        for read_only, cat, ccb, ctrls in data:
            if ccb:
                self.mew.reset_checkboxes()
                self.mew.reset_textctrls()
                event.SetEventObject(ccb[0])
                ccb[0].SetReadOnly(read_only)
                ccb[1].SetReadOnly(not read_only)

            if ctrls:
                self.mew.reset_textctrls()
                ctrls[0].SetValue('Junk')

                if read_only or cat[0] == '$':
                    ctrls[0].SetEditable(False)
                    ctrls[0].Enable(True)
                else:
                    ctrls[0].SetEditable(True)
                    ctrls[0].Enable(False)

            for cb in ccb:
                self.mew.checkboxes = cb

            for tc in ctrls:
                self.mew.textctrls = tc

            self.mew.on_checkbox_selected_wrapper(cat)(event)

            if ccb:  # ColorCheckBox
                if read_only:
                    self.assertFalse(ccb[0].IsEnabled())
                    self.assertFalse(ccb[0].GetValue())
                    self.assertFalse(ccb[1].IsEnabled())
                    self.assertFalse(ccb[1].GetValue())
                else:
                    self.assertTrue(ccb[0].IsEnabled())
                    self.assertTrue(ccb[0].GetValue())
                    self.assertFalse(ccb[1].IsEnabled())
                    self.assertFalse(ccb[1].GetValue())
                    ccb[0].Enable(False)
                    ccb[0].SetValue(False)

            if ctrls:  # TextCtrl
                if cat[0] != '$' and not read_only:
                    self.assertFalse(ctrls[0].IsEnabled())
                    self.assertEqual('', ctrls[0].GetValue())
                    self.assertEqual(self.mew.w1_bg_color,
                                     ctrls[0].GetBackgroundColour())
                else:
                    self.assertTrue(ctrls[0].IsEnabled())
                    self.assertEqual('Junk', ctrls[0].GetValue())
                    self.assertEqual(self.mew.default,
                                     ctrls[0].GetBackgroundColour())

    #@unittest.skip("Temporarily skipped")
    def test_on_text_focus_wrapper(self):
        """
        Test that the on_text_focus_wrapper returns the on_text_focus.
        """
        event = ColorCheckBoxEvent()
        cb0 = ColorCheckBox(self.mew, wx.ID_ANY, name="")
        cb1 = ColorCheckBox(self.mew, wx.ID_ANY, name="")
        ccb0 = [cb0, cb1]
        tc0 = wx.TextCtrl(self.mew, wx.ID_ANY, name="")
        tc1 = wx.TextCtrl(self.mew, wx.ID_ANY, name="")
        ctrls0 = [tc0, tc1]

        data = (
            (False, 'bank', ccb0, []),
            (True, 'bank', ccb0, []),
            (False, '!bank', ccb0, []),
            (True, '!bank', ccb0, []),
            (False, '', [], ctrls0),
            (True, '', [], ctrls0),
            )

        for read_only, cat, ccb, ctrls in data:
            if ccb:
                self.mew.reset_checkboxes()
                self.mew.reset_textctrls()

                if read_only or cat[0] == '!':
                    ccb[0].SetValue(True)
                    ccb[0].SetReadOnly(read_only)
                    ccb[0].Enable(True)

            if ctrls:
                self.mew.reset_checkboxes()
                self.mew.reset_textctrls()
                event.SetEventObject(ctrls[0])

                if read_only:
                    ctrls[0].SetEditable(not read_only)
                    ctrls[0].Enable(False)
                else:
                    ctrls[0].Enable(True)

            for cb in ccb:
                self.mew.checkboxes = cb

            for tc in ctrls:
                self.mew.textctrls = tc

            self.mew.on_text_focus_wrapper(cat)(event)

            if ccb:  # ColorCheckBox
                if cat[0] != '!' and not read_only:
                    self.assertFalse(ccb[0].IsEnabled())
                    self.assertFalse(ccb[0].GetValue())
                else:
                    self.assertTrue(ccb[0].IsEnabled())
                    self.assertTrue(ccb[0].GetValue())

            if ctrls:  # TextCtrl
                if read_only:
                    self.assertFalse(ctrls[0].IsEnabled())
                    self.assertEqual('', ctrls[0].GetValue())
                    self.assertEqual(self.mew.w_bg_color,
                                     ctrls[0].GetBackgroundColour())
                else:
                    self.assertTrue(ctrls[0].IsEnabled())
                    self.assertEqual('', ctrls[0].GetValue())
                    self.assertEqual(self.mew.w_bg_color,
                                     ctrls[0].GetBackgroundColour())

    #@unittest.skip("Temporarily skipped")
    def test_reset_inputs_wrapper(self):
        """
        Test that the reset_inputs_wrapper returns the reset_inputs
        event handler.
        """
        event = ColorCheckBoxEvent()
        cb0 = ColorCheckBox(self.mew, wx.ID_ANY, name="")
        cb1 = ColorCheckBox(self.mew, wx.ID_ANY, name="")
        ccb0 = [cb0, cb1]
        tc0 = wx.TextCtrl(self.mew, wx.ID_ANY, name="")
        tc1 = wx.TextCtrl(self.mew, wx.ID_ANY, name="")
        ctrls0 = [tc0, tc1]

        data = (
            (False, ccb0, []),
            (True, ccb0, []),
            (False, [], ctrls0),
            (True, [], ctrls0),
            )

        for read_only, ccb, ctrls in data:
            if ccb:
                self.mew.reset_checkboxes()
                self.mew.reset_textctrls()
                ccb[0].Enable(False)
                ccb[0].SetValue(True)

                if read_only:
                    ccb[0].SetReadOnly(read_only)

            if ctrls:
                self.mew.reset_checkboxes()
                self.mew.reset_textctrls()
                ctrls[0].Enable(False)
                ctrls[0].SetValue('Junk')

                if read_only:
                    ctrls[0].SetEditable(not read_only)

            for cb in ccb:
                self.mew.checkboxes = cb

            for tc in ctrls:
                self.mew.textctrls = tc

            self.mew.reset_inputs_wrapper()(event)

            if ccb:  # ColorCheckBox
                if read_only:
                    self.assertFalse(ccb[0].IsEnabled())
                    self.assertTrue(ccb[0].GetValue())
                else:
                    self.assertTrue(ccb[0].IsEnabled())
                    self.assertFalse(ccb[0].GetValue())

            if ctrls:
                if read_only:
                    self.assertFalse(ctrls[0].IsEnabled())
                    self.assertEqual('Junk', ctrls[0].GetValue())
                else:
                    self.assertTrue(ctrls[0].IsEnabled())
                    self.assertEqual('', ctrls[0].GetValue())
                    self.assertEqual(self.mew.w_bg_color,
                                     ctrls[0].GetBackgroundColour())

    #@unittest.skip("Temporarily skipped")
    def test_is_valid_label(self):
        """
        Test that the is_valid_label returns True for valid lables
        and False if invalid.
        """
        cat_1st = self.mew._CAT_LABEL_1ST
        cat_alow = self.mew._CAT_LABEL_ALOW
        wdgt_1st = self.mew._WGT_LABEL_1ST
        wdgt_alow = self.mew._WGT_LABEL_ALOW
        data = (
            ("test", cat_1st, cat_alow, True),
            ("!testáí'", cat_1st, cat_alow, True),
            ("$test_", cat_1st, cat_alow, True),
            ("&test", cat_1st, cat_alow, True),
            ("&Test", cat_1st, cat_alow, False),
            ("&test ", cat_1st, cat_alow, False),
            ("Test", wdgt_1st, wdgt_alow, True),
            ("*Testáí'az-", wdgt_1st, wdgt_alow, True),
            ("@TestáíZ-:/", wdgt_1st, wdgt_alow, True),
            ("%Testáí() ", wdgt_1st, wdgt_alow, True),
            ("Test[]", wdgt_1st, wdgt_alow, False),
            ("%Test\\", wdgt_1st, wdgt_alow, False),
            )

        for label, first, alow, expected in data:
            result = self.mew.is_valid_label(label, first, alow)
            self.assertEqual(expected, result)
