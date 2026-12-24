# -*- coding: utf-8 -*-
#
# src/utilities.py
#
__docformat__ = "restructuredtext en"

import re
import wx
import asyncio
import threading

from decimal import Decimal
from collections import OrderedDict

from .custom_widgets import (ColorCheckBox, EVT_COLOR_CHECKBOX,
                             BadiDatePickerCtrl, EVT_BADI_DATE_CHANGED)


def make_name(name: str) -> str:
    name = re.sub(r"[!$&*@%\(\):\"'\\]+", '', name)
    name = re.sub(r"[- \s/]+", '_', name).strip('_')
    return re.sub(r"_+", "_", name).lower()


class Borg:
    """
    We have Central state + synchronized instance views + class fallback. This
    allows the updating of future instances with the data from the previous
    instances. Without this, new instances would not have all the data.
    _state        → source of truth
    __dict__      → cached mirror for each instance
    class attrs   → defaults
    """
    _state = {}
    _instances = []
    _lock = threading.RLock()

    @classmethod
    def _root(cls):
        # Find the class that actually defines _state
        ret = cls

        for base in cls.__mro__:
            if '_state' in base.__dict__:
                ret = base

        return ret

    def __new__(cls, *args, **kwargs):
        instance = super().__new__(cls)
        root = cls._root()

        with root._lock:
            root._instances.append(instance)

            # ALWAYS hydrate from state
            for k, v in root._state.items():
                instance.__dict__[k] = v

        return instance

    def __getattribute__(self, name):
        if name.startswith('_'):
            return object.__getattribute__(self, name)

        cls = type(self)
        root = cls._root()

        with root._lock:
            if name in root._state:
                return root._state[name]

        return object.__getattribute__(self, name)

    def __setattr__(self, name, value):
        cls = type(self)
        root = cls._root()

        # Protect real internals only
        if name in {'_state', '_instances', '_lock'}:
            raise AttributeError(f"Cannot assign protected attribute: {name}")

        # Let descriptors (properties) handle themselves FIRST
        attr = getattr(cls, name, None)

        if hasattr(attr, '__set__'):
            attr.__set__(self, value)
            return

        with root._lock:
            root._state[name] = value

            for inst in root._instances:
                inst.__dict__[name] = value

    def clear_state(self):
        cls = type(self)
        root = cls._root()

        with root._lock:
            root._state.clear()

            for inst in root._instances:
                keys = [k for k in inst.__dict__ if not k.startswith('_')]

                for k in keys:
                    del inst.__dict__[k]

            root._instances.clear()


class AsyncEventLoop:

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Panels cannot work with async directly, so we put all async
        # code in a separate thread.
        self.__loop = asyncio.new_event_loop()
        self.__thread = threading.Thread(target=self.__start_event_loop,
                                         daemon=True)
        self.__thread.start()

    def __start_event_loop(self):
        asyncio.set_event_loop(self.__loop)
        self.__loop.run_forever()
        asyncio.set_event_loop(None)

    def run_async(self, coro):
        return asyncio.run_coroutine_threadsafe(coro, self.__loop).result()

    def stop(self):
        async def cancel_tasks():
            current = asyncio.current_task()
            tasks = [task for task in asyncio.all_tasks()
                     if task is not current]

            for task in tasks:
                task.cancel()

            await asyncio.gather(*tasks, return_exceptions=True)

        if self.__loop.is_running():
            future = asyncio.run_coroutine_threadsafe(
                cancel_tasks(), self.__loop)
            future.result()
            self.__loop.call_soon_threadsafe(self.__loop.stop)
            self.__thread.join()
            self.__loop.close()


class StoreObjects(Borg):
    _object_store = {}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def set_object(self, key, value):
        self._object_store[key.upper()] = value

    def get_object(self, key):
        return self._object_store.get(key.upper())


class GridBagSizer(wx.GridBagSizer):

    def swap_rows(self, row0, row1):
        """
        Swap any two rows in a GridBagSizer keeping most parameters.

        Some code here contributed by:
          Georg Klingenberg @ https://discuss.wxpython.org/u/da-dada
        """
        rows = self.GetRows()
        cols = self.GetCols()
        assert row0 != row1, (f"row0 ({row0}) and row1 ({row1}) cannot "
                              "be the same.")
        assert -1 < row0 < rows, ("The row0 value is invalid can only be "
                                  f"between 0 and {rows-1}, found {row0}")
        assert -1 < row1 < rows, ("The row1 value is invalid can only be "
                                  f"between 0 and {rows-1}, found {row1}")
        assert -1 < cols, f"The number of columns must be >= 0, found {cols}."
        w0 = []
        w1 = []

        # Save all widgets in row0 to w0 and all widgets in row1 to w1.
        # The row0 widgets also have a few attributes saved.
        for idx, item in enumerate(self.GetChildren()):
            if (y := item.GetPos()[0]) == row0:
                w = item.GetWindow()
                w0.append((w, item.GetPos(), item.GetSpan(),
                           item.GetFlag(), item.GetBorder(), idx))
            elif y == row1:
                w1.append(item.GetWindow())

        # Remove only row0 widgets from the GridBagSizer.
        [self.Remove(w_list[5]) for w_list in reversed(w0)]

        # Reposition all row1 widgets in the row0 positions.
        for w in w1:
            pos = self.GetItemPosition(w)
            pos.SetRow(row0)
            self.SetItemPosition(w, pos)

        # Re-add all the original row0 widgets in the row1 positions.
        for w_list in w0:
            w_list[1].SetRow(row1)
            self.Add(w_list[0], w_list[1], w_list[2],
                     flag=w_list[3], border=w_list[4])

    def highlight_row(self, row, color):
        if row is not None:
            for item in self.GetChildren():
                if item.GetPos()[0] == row:
                    w = item.GetWindow()
                    w.SetBackgroundColour(color)
                    w.Refresh()


class ConfirmationDialog(wx.Dialog):
    """
    Create a generic dialog box.
    """

    def __init__(self, parent, msg, cap, *, wrap=500, enable=True,
                 bg_color=None, fg_color=None, callback=None, cb_args=None):
        super().__init__(parent, wx.ID_ANY, title=cap,
                         style=wx.DEFAULT_DIALOG_STYLE | wx.STAY_ON_TOP)
        self.enable = enable
        self.callback = callback
        self.cb_args = cb_args
        self.SetFont(wx.Font(12, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL,
                             wx.FONTWEIGHT_BOLD, 0, ''))
        # Yellow-ish
        _bg_color = bg_color if bg_color else wx.Colour(255, 255, 127)
        # Red-ish
        _fg_color = fg_color if fg_color else wx.Colour(255, 0, 0)
        self.SetBackgroundColour(_bg_color)

        sizer = wx.BoxSizer(wx.VERTICAL)
        message = wx.StaticText(self, wx.ID_ANY, msg)
        message.SetBackgroundColour(wx.Colour(*_bg_color))
        message.SetForegroundColour(wx.Colour(*_fg_color))
        message.Wrap(wrap)
        sizer.Add(message, 0, wx.ALL | wx.ALIGN_CENTER_HORIZONTAL, 10)

        line = wx.StaticLine(self, -1, size=(20, -1), style=wx.LI_HORIZONTAL)
        sizer.Add(line, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 6)

        button_sizer = wx.StdDialogButtonSizer()
        sizer.Add(button_sizer, 0, wx.CENTER | wx.ALL, 6)

        if enable:
            ok_button = wx.Button(self, wx.ID_OK)
            button_sizer.AddButton(ok_button)
            ok_button.Bind(wx.EVT_BUTTON, self.okay)

        cancel_button = wx.Button(self, wx.ID_CANCEL)
        cancel_button.SetDefault()
        cancel_button.Bind(wx.EVT_BUTTON, self.cancel)
        button_sizer.AddButton(cancel_button)
        button_sizer.Realize()
        self.SetSizer(sizer)
        self.SetSizerAndFit(sizer)

    def show(self):  # pragma: no cover
        self.CenterOnParent()
        ret = False

        if self.enable:
            value = self.ShowModal()

            if value == wx.ID_OK:
                ret = True
            else:
                ret = False

            self.Destroy()
        else:
            value = self.Show()

        return ret

    def okay(self, event):
        self.callback(*self.cb_args)
        event.Skip()

    def cancel(self, event):
        self.Destroy()


class _ClickPosition(Borg):
    """
    A borg pattern to hold new widget type IDs.
    """

    def __init__(self, *args, **kwargs):
        self._new_types = {}

    def get_new_event_type(self, w_name):
        return self._new_types.setdefault(w_name, wx.NewEventType())

    def get_click_position(self, w_name):
        assert w_name in self._new_types, (
            "The 'get_new_event_type' method must be called first.")
        return wx.PyEventBinder(self._new_types[w_name], 1)


class WidgetEvent(wx.PyCommandEvent):
    """
    For some reason wx.PyCommandEvent screws up the use of properties,
    bummer so I needed to use actual getter and setter methods.
    """

    def __init__(self, evt_type, id):
        super().__init__(evt_type, id)
        self.__value = None
        self.__window = None

    def get_value(self):
        return self.__value

    def set_value(self, value):
        self.__value = value

    def get_window(self):
        return self.__window

    def set_window(self, win):
        self.__window = win


class EventStaticText(wx.StaticText):
    __type_name = 'event_static_text'

    def __init__(self, parent=None, id=wx.ID_ANY, label="",
                 pos=wx.DefaultPosition, size=wx.DefaultSize,
                 style=0, name=wx.StaticTextNameStr):
        super().__init__(parent=parent, id=id, label=label, pos=pos,
                         size=size, style=style, name=name)
        self._cp = _ClickPosition()
        self._type_id = self._cp.get_new_event_type(self.__type_name)
        self.Bind(wx.EVT_LEFT_DOWN, self.on_left_down)
        self.hidable = False

    @property
    def new_event_type(self):
        return self._cp.get_new_event_type(self.__type_name)

    @property
    def EVT_CLICK_POSITION(self):
        """
        Returns the new event type.

        :returns: New event Type.
        :rtype: wx.core.PyEventBinder
        """
        return self._cp.get_click_position(self.__type_name)

    def on_left_down(self, event):  # pragma: no cover
        obj = event.GetEventObject()
        sizer = obj.GetContainingSizer()
        pos = None

        if isinstance(sizer, wx.GridBagSizer):
            item = sizer.FindItem(obj)
            pos = item.GetPos()
        elif isinstance(sizer, wx.BoxSizer):
            item = sizer.GetItem(obj)
            pos = item.GetPosition()

        evt = WidgetEvent(self._type_id, self.GetId())
        evt.set_value(pos)
        evt.set_window(obj)
        self.GetEventHandler().ProcessEvent(evt)
        event.Skip()


class MutuallyExclusiveWidgets:
    """
    Implements mutually exclusive widgets, but can also be non-mutually
    exclusive.

    Requires colors to have been globally accessible from a parent class.

       1. self.w_bg_color = Widget background enabled color
       2. self.w_fg_color = Widget foreground enabled color
       3. self.w1_bg_color = Widget background disable color
    """
    _CAT_LABEL_1ST = '!$&'
    _CAT_LABEL_ALOW = "áí'a-z_"
    _WGT_LABEL_1ST = '*@%'
    _WGT_LABEL_ALOW = "áí'a-zA-Z-:/() "
    __CHECKBOXES = []
    __TEXTCTRLS = []
    __EXPENSES_CTRLS = []

    @property
    def checkboxes(self) -> list:
        return self.__CHECKBOXES

    @checkboxes.setter
    def checkboxes(self, value: str) -> None:
        self.__CHECKBOXES.append(value)

    def reset_checkboxes(self) -> None:
        self.__CHECKBOXES = []

    @property
    def textctrls(self) -> list:
        return self.__TEXTCTRLS

    @textctrls.setter
    def textctrls(self, value: str) -> None:
        self.__TEXTCTRLS.append(value)

    def reset_textctrls(self) -> None:
        self.__TEXTCTRLS = []

    @property
    def expenses_ctrls(self):
        return self.__EXPENSES_CTRLS

    @expenses_ctrls.setter
    def expenses_ctrls(self, value):
        self.__EXPENSES_CTRLS.append(value)

    def reset_expenses_ctrls(self) -> None:
        self.__EXPENSES_CTRLS = []

    def create_widgets(self, num_cb: int=0, num_txt: int=0, cb_pos: str='top',
                       labels: tuple=(), pos_idx: int=0, *, search: bool=False
                       ) -> int:
        """
        Create ColorCheckBox and TextCtrl widgets that can be mutually
        exclusive or part of the mutually exclusive group.

        .. note::

           1. The fist label is the category indicator and must be lowercase.
              The first character can be (!, $, &) not MEG (Mutually Exclusive
              Group) indicators, see 2 below.

              a. If the first character of the category (the first label in
                 the labels list) is an exclamation point (!) then all the
                 ColorCheckBoxes are not in the MEG.
              b. If the first character is a dollar sign ($) then all the
                 TextCtrls are not in the MEG.
              c. If the first character is an ampersand (&) then all the
                 ColorCheckBoxes and TextCtrls are not in the MEG.

           2. Labels 2 - n are the labels of the StaticText widgets. The
              first character can be (*, @, %).

              a. If the fist character of a label is an asterisk (*) this
                 indicates that the ColorCheckBoxes or TextCtrls are not part
                 of the MEG and the TextCtrl is read only.
              b. If the first character is an at-sign (@) then the text in
                 TextCtrl is right aligned.
              c. If the fist character is a percent sign (%) then the
                 TextCtrl is not part of the MEG, and the text is right
                 aligned and not editable.

        :param int, num_cb: The number of ColorCheckBoxes.
        :param int num_txt: The number of TextCtrls.
        :param str cb_pos: If `top` the ColorCheckBoxes are on the top and
                           the TextCtrls are on the bottom. If `bottom` the
                           inverse will happen.
        :param tuple labels: A list of labels used in the StaticText widgets.
        :param int pos_idx: The position y index for the GridBagSizer.
        :param bool search: If False (default) most thing are active, else if
                            True, the code is optimized for the search panel.
        :returns: Position of the next available position.
        :rtype: int
        """
        assert (len(labels) - 1) == (num_cb + num_txt), (
            f"The number of labels '{len(labels) - 1}' are not equal to the "
            f"number of ColorCheckBoxes and TextCtrls '{num_cb + num_txt}'.")
        category = labels[0]
        assert self.is_valid_label(
            category, self._CAT_LABEL_1ST, self._CAT_LABEL_ALOW), (
                f"Invalid category label {category}.")
        assert all(self.is_valid_label(
            lb, self._WGT_LABEL_1ST, self._WGT_LABEL_ALOW)
                   for lb in labels[1:]), f"Invalid label(s) in {labels[1:]}."

        start_pos = pos_idx
        self.reset_checkboxes()
        self.reset_textctrls()
        tmp_label = make_name(category)

        if tmp_label in self._tcp.category_titles():  # Expenses only
            tmp_labels = [f"{lbl[0]}expenses" if i == 0 else lbl
                          for i, lbl in enumerate(labels)]
        else:  # Everything else
            if search:
                tmp_labels = [lbl for lbl in labels
                              if lbl not in ('@Amount:', '%Balance:')]
                num_txt -= len(labels) - len(tmp_labels)
            else:
                tmp_labels = labels

        if cb_pos == 'top':  # CheckBoxs are on the top
            pos_idx = self._create_ccbs(num_cb, tmp_labels, pos_idx)
            ctrl_labels = [category] + labels[num_cb+1:]
            self._create_ctrls(num_txt, ctrl_labels, pos_idx)
        else:  # TextCtrl are on the bottom
            pos_idx = self._create_ctrls(num_txt, tmp_labels, pos_idx)
            ccb_labels = [category] + labels[num_txt+1:]
            self._create_ccbs(num_cb, ccb_labels, pos_idx)

        if category[0] not in ('!', '&'):  # Only $ or no prefix is allowed.
            for cb in self.checkboxes:
                cb.Bind(EVT_COLOR_CHECKBOX,
                        self.on_checkbox_selected_wrapper(category))

        if category[0] not in ('$', '&'):  # Only ! or no prefix is allowed.
            for tc in self.textctrls:
                tc.Bind(wx.EVT_SET_FOCUS, self.on_text_focus_wrapper(category))

        return start_pos + num_cb + num_txt

    def _create_ccbs(self, num_cb: int, labels: list, pos_idx: int) -> int:
        """
        Creates the StaticText and ColorCheckBox objects.

        :param int num_cb: Number of objects.
        :param list labels: The lables for the objects.
        :param int pos_int: The starting GridBagSizer vertical position.
        :returns: The next vertical position.
        :rtype: int
        """
        category = make_name(labels[0])

        for num in range(num_cb):
            label = labels[1:][num]

            # An asterisk as the 1st char indicates non-editable.
            if label[0] == '*':
                label = label[1:]
                read_only = True
            else:
                read_only = False

            st = wx.StaticText(self, wx.ID_ANY, label)
            st.SetForegroundColour(self.w_fg_color)  # Dark Blue
            self.gbs.Add(st, (pos_idx, 0), (1, 1),
                         wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 6)
            cb = ColorCheckBox(self, wx.ID_ANY, bb_color=self.w_fg_color,
                               cb_color=self.w_bg_color, name=make_name(label))
            cb.SetForegroundColour(self.w_fg_color)  # Dark Blue
            cb.SetMinSize((16, 16))
            cb.category = category
            if read_only: cb.SetReadOnly()
            self.gbs.Add(cb, (pos_idx, 1), (1, 1),
                         wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 6)
            self.checkboxes = cb
            pos_idx += 1

        return pos_idx

    def _create_ctrls(self, num_txt: int, labels: list, pos_idx: int) -> int:
        """
        Creates the StaticText and TextCtrl objects.

        :param int num_txt: Number of objects.
        :param list labels: The lables for the objects.
        :param int pos_int: The starting GridBagSizer vertical position.
        :returns: The next vertical position.
        :rtype: int
        """
        category = make_name(labels[0])

        for num in range(num_txt):
            label = labels[1:][num]

            if label[0] == '*':    # Read only
                label = label[1:]
                style = wx.TE_READONLY
            elif label[0] == '@':  # Right aligned, editable, and financial
                label = label[1:]
                style = wx.TE_RIGHT
            elif label[0] == '%':  # Right aligned and read only
                label = label[1:]
                style = wx.TE_READONLY | wx.TE_RIGHT
            else:
                style = 0

            st = wx.StaticText(self, wx.ID_ANY, label)
            st.SetForegroundColour(self.w_fg_color)
            self.gbs.Add(st, (pos_idx, 0), (1, 1),
                         wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 6)
            tc = wx.TextCtrl(self, wx.ID_ANY, "", style=style,
                             name=make_name(label))

            if style in (wx.TE_READONLY, wx.TE_READONLY | wx.TE_RIGHT):
                tc.Enable(False)
                tc.SetBackgroundColour(self.w1_bg_color)  # Gray
            else:
                tc.SetBackgroundColour(self.w_bg_color)   # Cream

            tc.SetForegroundColour(self.w_fg_color)       # Dark Blue
            tc.SetMinSize((self.tc_width, 26))
            tc.financial = False if style == 0 else True
            tc.category = category

            if tc.financial:
                if category == 'expenses':
                    tc.Bind(wx.EVT_TEXT, self.on_expense_changed)
                    self.expenses_ctrls = tc
                else:
                    tc.Bind(wx.EVT_TEXT, self.set_dirty_flag)

            self.gbs.Add(tc, (pos_idx, 1), (1, 1),
                         wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 6)
            self.textctrls = tc
            pos_idx += 1

        return pos_idx

    def on_expense_changed(self, event) -> None:
        """
        Convert the expense balance value to a Decimal.

        :param event: The event object.
        """
        if not self.initializing:
            self.dirty = True

        total = Decimal("0")

        for ctrl in self.expenses_ctrls:
            value = ctrl.GetValue().strip()

            if value:
                total += Decimal(value)

        self.balance_ctrl.SetValue(f"{total:.2f}")
        event.Skip()

    def on_checkbox_selected_wrapper(self, category_name: str):
        """
        Set to True a ColorCheckBox to editable and it's value to True
        and a TextCtrl to not editable and value to an empty string and
        the color.

        :param str category_name: The name of the category.
        :returns: The event function.
        """
        # The next two lines must be here and not in the function below.
        cb_list = self.checkboxes
        tc_list = self.textctrls

        def on_checkbox_selected(event):
            selected_cb = event.GetEventObject()

            for cb in cb_list:
                if cb.IsEditable():
                    cb.Enable(cb == selected_cb)
                    cb.SetValue(cb == selected_cb)

            for tc in tc_list:
                if category_name[0] != '$' and tc.IsEditable():
                    tc.Enable(False)
                    tc.SetValue("")
                    tc.SetBackgroundColour(self.w1_bg_color)

        return on_checkbox_selected

    def on_text_focus_wrapper(self, category_name: str):
        """
        Disables all ColorCheckBox and TextCtrl objects.

        :param str category_name: The name of the category.
        :returns: The event function.
        """
        # The next two lines must be here and not in the function below.
        cb_list = self.checkboxes
        tc_list = self.textctrls

        def on_text_focus(event):
            selected_tc = event.GetEventObject()

            # Disable all checkboxes
            for cb in cb_list:
                if category_name[0] != '!' and cb.IsEditable():
                    cb.Enable(False)
                    cb.SetValue(False)

            # Disable all TextCtrls except the selected one.
            for tc in tc_list:
                if tc.IsEditable():
                    if tc == selected_tc:
                        tc.Enable(True)
                        tc.SetBackgroundColour(self.w_bg_color)
                    else:
                        tc.Enable(False)
                        tc.SetBackgroundColour(self.w1_bg_color)

                    tc.SetValue("")

            event.Skip()

        return on_text_focus

    def reset_inputs_wrapper(self):
        """
        Resets both the ColorCheckBox and TextCtrl objects.

        :returns: The event function.
        """
        cb_list = self.checkboxes
        tc_list = self.textctrls

        def reset_inputs(event):
            for cb in cb_list:
                if cb.IsEditable():
                    cb.Enable(True)
                    cb.SetValue(False)

            for tc in tc_list:
                if tc.IsEditable():
                    tc.Enable(True)
                    tc.SetValue("")
                    tc.SetBackgroundColour(self.w_bg_color)

        return reset_inputs

    def is_valid_label(self, label: str, chars: str, regex: str) -> bool:
        """
        Validate the label based on it beeing for a category or a widget.

        .. note::

           Category first char: '!$&'
           Category allowed char regex: "áí'a-z_"
           Widget first char: '*@%'
           Widget allowed char regex: "áí'a-zA-Z-:/() "

        :param str label: The label being validated.
        :param str chars: The characters permitted in the label.
        :param str regex: The regular expression used to validate the label.
        :returns: True if the label is valid or False if not valid.
        :rtype: bool
        """
        if re.match(rf'^[{chars}]?[{regex}]+$', label):
            return all(c not in label[1:] for c in chars)

        return False
