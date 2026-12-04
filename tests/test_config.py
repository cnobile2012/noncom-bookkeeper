# -*- coding: utf-8 -*-
#
# tests/test_config.py
#
__docformat__ = "restructuredtext en"

import os
import unittest
import shutil
import wx

from pathlib import Path
from unittest.mock import patch

import tomlkit as tk

from . import (BASE_DIR, PATH, LOGGER_NAME, LOGFILE_NAME, log, check_flag,
               patchers)
from .base_database_test import BaseTests, BaseAsyncTests
from .conftest import (TMP_USER_CONFIG_FILE, TMP_USER_APP_CONFIG_FILE,
                       TMP_LOCAL_CONFIG_FILE, TMP_LOCAL_DOES_NOT_EXIST,
                       TMP_TESTING_DATA_DIR)
from src.config import (Settings, BaseSystemData, TomlMetaData,
                        TomlPanelConfig, TomlAppConfig, TomlCreatePanel)
from src.bases import find_dict


class TestSettingsBorg(unittest.TestCase):

    def __init__(self, name, *args, **kwargs):
        super().__init__(name, *args, **kwargs)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        patchers(cls)

    def setUp(self):
        check_flag(self.__class__.__name__)
        self._set = Settings()
        self._set.testing = True

    #@unittest.skip("Temporarily skipped")
    def test_local_toml_setter_and_getter(self):
        """
        Tet that the local_toml setter and getter set and get an alternate
        config file.
        """
        data = (
            (False, False),
            (True, True),
            )
        msg = "Expected {} found {}"

        for set, expected in data:
            self._set.local_toml = set
            result = self._set.local_toml
            self.assertEqual(expected, result, msg.format(expected, result))

    #@unittest.skip("Temporarily skipped")
    def test_log_level_setter_getter(self):
        """
        Test that the log_level properties set and get the logging level.
        """
        data = (
            (False, False),
            (True, True),
            )
        msg = "Expected {} found {}"

        for set, expected in data:
            self._set.log_level = set
            result = self._set.log_level
            self.assertEqual(expected, result, msg.format(expected, result))

    #@unittest.skip("Temporarily skipped")
    def test_debug_setter_getter(self):
        """
        Test that the debug properties cause the directory environment
        to change properly.
        """
        data = (
            (False, False),
            (True, True),
            )
        msg = "Expected {} found {}"

        for set, expected in data:
            self._set.debug = set
            result = self._set.debug
            self.assertEqual(expected, result, msg.format(expected, result))

    #@unittest.skip("Temporarily skipped")
    def test_testing_setter_getter(self):
        """
        Test that the testing properties cause the directory environment
        to change properly.
        """
        data = (
            (False, False),
            (True, True),
            )
        msg = "Expected {} found {}"

        for set, expected in data:
            self._set.testing = set
            result = self._set.testing
            self.assertEqual(expected, result, msg.format(expected, result))

    #@unittest.skip("Temporarily skipped")
    def test_SettingsBorg_with_TomlMetaData(self):
        """
        Test that multiple instantiations of the Settings and TomlMetaData
        class' have the same state.
        """
        tmd = TomlMetaData()
        tmd.debug = True
        result = tmd.debug
        msg = f"Expected {True}, found {result}"
        self.assertTrue(result, msg)

    #@unittest.skip("Temporarily skipped")
    def test_SettingsBorg_with_TomlAppConfig(self):
        """
        Test that multiple instantiations of the Settings and TomlAppConfig
        class' have the same state.
        """
        tac = TomlAppConfig()
        tac.debug = True
        result = tac.debug
        msg = f"Expected {True}, found {result}"
        self.assertTrue(result, msg)

    #@unittest.skip("Temporarily skipped")
    def test_SettingsBorg_with_TomlCreatePanel(self):
        """
        Test that multiple instantiations of the Settings and TomlCreatePanel
        class' have the same state.
        """
        tcp = TomlCreatePanel()
        tcp.debug = True
        result = tcp.debug
        msg = f"Expected {True}, found {result}"
        self.assertTrue(result, msg)


class TestSettings(unittest.TestCase):

    def __init__(self, name, *args, **kwargs):
        super().__init__(name, *args, **kwargs)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        patchers(cls)

    def setUp(self):
        check_flag(self.__class__.__name__)
        self._set = Settings()
        self._set.testing = True

    #@unittest.skip("Temporarily skipped")
    def test_logger_name_patcher(self):
        """
        Test that the logger_name property was patch correctly.
        """
        log.debug("The 'logger_name' property was patched with %s.",
                  self._set.logger_name)
        self.assertEqual(self._set.logger_name, LOGGER_NAME)

    #@unittest.skip("Temporarily skipped")
    def test_logfile_path_patcher(self):
        """
        Test that the user_log_fullpath property was patched correctly.
        """
        log.debug("The 'user_log_fullpath' property was patched with %s.",
                  self._set.user_log_fullpath)
        self.assertEqual(self._set.user_log_fullpath, PATH)

    #@unittest.skip("Temporarily skipped")
    def test_logfile_name_patcher(self):
        """
        Test that the logfile_name property was patched correctly.
        """
        log.debug("The 'logfile_name' property was patched with %s.",
                  self._set.logfile_name)
        self.assertEqual(self._set.logfile_name, LOGFILE_NAME)

    #@unittest.skip("Temporarily skipped")
    @patch('src.config.Settings._BASE_DIR', PATH)
    def test_base_dir(self):
        """
        Test that this static method returns the base directory without
        instantiating the class.
        """
        path = Settings.base_dir()
        expected = Settings._BASE_DIR
        msg = f"Expected path '{expected}' found '{path}'."
        self.assertEqual(expected, path, msg)

    #@unittest.skip("Temporarily skipped")
    def test_primary_developer(self):
        """
        Test that the primary developer is returned.
        """
        dev = self._set.primary_developer
        expected = self._set._DEVELOPERS[0]
        msg = f"Expected '{expected}' found '{dev}'"
        self.assertEqual(expected, dev, msg)

    #@unittest.skip("Temporarily skipped")
    def test_contributors(self):
        """
        Test that the contributors are returned.
        """
        # Test that a list is returned.
        cont = self._set.contributors(True)
        expected = self._set._DEVELOPERS
        msg = f"Expected '{expected}' found '{cont}'"
        self.assertEqual(expected, cont, msg)
        # Test that a srting is returned.
        cont = self._set.contributors()
        expected = ''.join([s+'\n' for s in self._set._DEVELOPERS]).strip()
        msg = f"Expected '{expected}' found '{cont}'"
        self.assertEqual(expected, cont, msg)

    #@unittest.skip("Temporarily skipped")
    def test_logger_name(self):
        """
        Test that the data logger name is returned. THIS METHOD IS PATCHED
        SO THE ACTUAL METHOD IS NEVER CALLED see patchers() above.
        """
        name = self._set.logger_name
        expected = LOGGER_NAME
        msg = f"Expected '{expected}' found '{name}'."
        self.assertEqual(expected, name, msg)

    #@unittest.skip("Temporarily skipped")
    def test_logfile_name(self):
        """
        Test that the data logfile name is returned.
        """
        name = self._set.logfile_name
        expected = LOGFILE_NAME
        msg = f"Expected '{expected}' found '{name}'."
        self.assertEqual(expected, name, msg)

    #@unittest.skip("Temporarily skipped")
    def test_data_file_name(self):
        """
        Test that the data file name is returned.
        """
        df = self._set.data_file_name
        expected = self._set._DATA_FILE
        msg = f"Expected '{expected}' found '{df}'."
        self.assertEqual(expected, df, msg)

    #@unittest.skip("Temporarily skipped")
    def test_panel_factory_name(self):
        """
        Test that the panel_factory_name property returns the directory
        name for the panel factory files.
        """
        result = self._set.panel_factory_name
        self.assertEqual('factory', result)

    #@unittest.skip("Temporarily skipped")
    def test_data_dir(self):
        """
        Test that the data_dir property returns the correct system
        directories depending on the environment.
        """
        self._set.testing = False
        data = (
            (None, 'user_data_dir'),
            ('debug', '_debug_data_dir'),
            ('testing', '_testing_data_dir'),
            )
        msg = "Expected {}, found {}"

        for env, method in data:
            if env is not None:
                self._set.debug = False
                setattr(self._set, env, True)

            self._set.create_dirs()
            expected = getattr(self._set, method)
            result = self._set.data_dir
            self.assertEqual(expected, result, msg.format(expected, result))

    #@unittest.skip("Temporarily skipped")
    def test_user_data_fullpath(self):
        """
        Test that the user data file path is returned.
        """
        self._set.testing = False
        data = (
            (None, 'user_data_dir'),
            ('debug', '_debug_data_dir'),
            ('testing', '_testing_data_dir'),
            )
        msg = "Expected {}, found {}"

        for env, method in data:
            if env is not None:
                self._set.debug = False
                setattr(self._set, env, True)

            self._set.create_dirs()
            expected = os.path.join(getattr(self._set, method),
                                    self._set.data_file_name)
            result = self._set.user_data_fullpath
            self.assertEqual(expected, result, msg.format(expected, result))

    #@unittest.skip("Temporarily skipped")
    def test_user_config_fullpath(self):
        """
        Test that the user config file path is returned.
        """
        self._set.testing = False
        data = (
            (None, 'user_config_dir'),
            ('debug', '_debug_data_dir'),
            ('testing', '_testing_data_dir'),
            )
        msg = "Expected {}, found {}"

        for env, method in data:
            if env is not None:
                self._set.debug = False
                setattr(self._set, env, True)

            self._set.create_dirs()
            expected = os.path.join(getattr(self._set, method),
                                    self._set._Settings__user_toml)
            result = self._set.user_config_fullpath
            self.assertEqual(expected, result, msg.format(expected, result))

    #@unittest.skip("Temporarily skipped")
    def test_user_app_config_fullpath(self):
        """
        Test that the user_app_config_fullpath property returns the
        correct paths.
        """
        self._set.testing = False
        data = (
            (None, 'user_config_dir'),
            ('debug', '_debug_data_dir'),
            ('testing', '_testing_data_dir'),
            )
        msg = "Expected {}, found {}"

        for env, method in data:
            if env is not None:
                self._set.debug = False
                setattr(self._set, env, True)

            self._set.create_dirs()
            expected = os.path.join(getattr(self._set, method),
                                    self._set._Settings__app_toml)
            result = self._set.user_app_config_fullpath
            self.assertEqual(expected, result, msg.format(expected, result))

    #@unittest.skip("Temporarily skipped")
    def test_user_log_fullpath(self):
        """
        Test that the user log file path is returned. THIS WILL ALWAYS RETURN
        A PATCHED PATH see patchers() above.
        """
        msg = "Expected {}, found {}"
        expected = os.path.join(BASE_DIR, 'logs')
        result = self._set.user_log_fullpath
        self.assertEqual(expected, result, msg.format(expected, result))

    #@unittest.skip("Temporarily skipped")
    def test_cached_factory_dir(self):
        """
        Test that the cached_factory_dir method returns the factory path.
        """
        self._set.testing = False
        data = (
            (None, 'user_cache_dir'),
            ('debug', '_debug_data_dir'),
            )
        msg = "Expected {}, found {}"

        for env, method in data:
            if env is not None:
                self._set.debug = False
                setattr(self._set, env, True)

            self._set.create_dirs()
            expected = os.path.join(getattr(self._set, method),
                                    self._set.panel_factory_name)
            result = self._set.cached_factory_dir
            self.assertEqual(expected, result, msg.format(expected, result))

    #@unittest.skip("Temporarily skipped")
    def test_local_config_fullpath(self):
        """
        Test that the local data file path is returned.
        """
        msg = "Expected {}, found {}."
        expected = os.path.join(self._set._LOCAL_CONFIG,
                                self._set._Settings__local_toml)
        result = self._set.local_config_fullpath
        self.assertEqual(expected, result, msg.format(expected, result))


class TestBaseSystemData(BaseTests, unittest.TestCase):

    def __init__(self, name, *args, **kwargs):
        super().__init__(name, *args, **kwargs)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        patchers(cls)

    def setUp(self):
        check_flag(self.__class__.__name__)
        self._bsd = BaseSystemData()
        self.log_path = os.path.join(self._bsd.user_log_fullpath, LOGFILE_NAME)
        self.backup_file = f"{TMP_USER_CONFIG_FILE}.bak"
        self._bad_file = os.path.join(self._bsd._testing_data_dir,
                                      'bad_file.toml')

    def tearDown(self):
        self.delete_files()

    def delete_files(self):
        files = (TMP_LOCAL_CONFIG_FILE, TMP_USER_APP_CONFIG_FILE,
                 TMP_USER_CONFIG_FILE, self.backup_file, self._bad_file)

        for file in files:
            try:
                os.remove(file)
            except FileNotFoundError:
                pass

    def _handle_errors(self, doc, filepath):
        if isinstance(doc, int):
            result = self._bsd.ERR_MESSAGES[doc].format(filepath)
        else:
            result = ""

        return result

    def make_file(self, filename, data):
        with open(filename, 'w') as f:
            f.write(data)

    #@unittest.skip("Temporarily skipped")
    @patch('src.config.BaseSystemData.user_app_config_fullpath',
           TMP_USER_APP_CONFIG_FILE)
    @patch('src.config.BaseSystemData.user_config_fullpath',
           TMP_USER_CONFIG_FILE)
    def test_parse_toml_user_app_config(self):
        """
        Test that toml files get parsed correctly.
        """
        # Create or copy files to temporary locations.
        tac = TomlAppConfig()
        tac.initializing_config(2560, 1396)
        tac._create_app_config()
        shutil.copy2(self._bsd.local_config_fullpath, TMP_USER_CONFIG_FILE)
        TOMLDocument = tk.toml_document.TOMLDocument
        data = ('user_config_fullpath', 'user_app_config_fullpath')
        msg = "Expected {}, filepath {}, found {}."

        for prop in data:
            filepath = getattr(self._bsd, prop)
            doc = self._bsd.parse_toml(filepath)
            error = self._handle_errors(doc, filepath)
            self.assertEqual("", error, msg.format("", filepath, error))
            self.assertIsInstance(doc, TOMLDocument, msg.format(
                TOMLDocument, filepath, type(doc)))

    #@unittest.skip("Temporarily skipped")
    def test_parse_toml_local_config(self):
        """
        Test that toml files get pared correctly.
        """
        TOMLDocument = tk.toml_document.TOMLDocument
        data = ('local_config_fullpath',)
        msg = "Expected {}, filepath {}, found {}."

        for prop in data:
            filepath = getattr(self._bsd, prop)
            doc = self._bsd.parse_toml(filepath)
            error = self._handle_errors(doc, filepath)
            self.assertEqual("", error, msg.format("", filepath, error))
            self.assertIsInstance(doc, TOMLDocument, msg.format(
                TOMLDocument, filepath, type(doc)))

    #@unittest.skip("Temporarily skipped")
    @patch('src.config.BaseSystemData.user_config_fullpath',
           TMP_USER_CONFIG_FILE)
    def test_parse_toml_errors(self):
        """
        Test that the correct variables are set with error conditions.
        """
        self.delete_files()
        err_msg0 = self._bsd.ERR_MESSAGES[self._bsd.ERR_FILE_NOT_FOUND]
        err_msg1 = self._bsd.ERR_MESSAGES[self._bsd.ERR_TOML_ERROR]
        err_msg2 = self._bsd.ERR_MESSAGES[self._bsd.ERR_ZERO_LENGTH_FILE]
        data = (
            (self._bsd.ERR_FILE_NOT_FOUND, err_msg0),    # ERR_FILE_NOT_FOUND
            (self._bsd.ERR_TOML_ERROR, err_msg1),        # ERR_TOML_ERROR
            (self._bsd.ERR_ZERO_LENGTH_FILE, err_msg2),  # ERR_ZERO_LENGTH_FILE
            )
        msg = "Expected {}, err_code {}, found {}."

        for err_code, expected_results in data:
            if err_code == self._bsd.ERR_FILE_NOT_FOUND:
                pass  # The file was never created.
            elif err_code == self._bsd.ERR_TOML_ERROR:
                # Create an unparsable file.
                with open(TMP_USER_CONFIG_FILE, 'w') as f:
                    f.write("[meta]\nsomevar = {junk='some_value'")
            elif err_code == self._bsd.ERR_ZERO_LENGTH_FILE:
                # Create a zero length file.
                with open(TMP_USER_CONFIG_FILE, 'w') as f:
                    f.write("")
            else:
                self.assertTrue(false, f"Invalid error code {err_code}.")

            error = self._bsd.parse_toml(self._bsd.user_config_fullpath)
            self.assertEqual(expected_results, self._bsd.ERR_MESSAGES[error],
                             msg.format(expected_results, err_code, error))

    #@unittest.skip("Temporarily skipped")
    def test_read_toml_file(self):
        """
        Test that the read_toml_file method properly reports the three
        condition it handles.
        """
        data = (  # These tests must be executed in the order below.
            (TMP_USER_CONFIG_FILE, '', True, True),
            (self._bad_file, '', False, self._bsd. ERR_FILE_NOT_FOUND),
            (self._bad_file, '', False, self._bsd.ERR_ZERO_LENGTH_FILE),
            (self._bad_file, "[meta]\njunk = {key=value\n}", False,
             self._bsd.ERR_TOML_ERROR),
            )
        msg = "Expected {}, found {}."

        for filename, bad_data, valid, expected in data:
            if valid:
                shutil.copy2(self._bsd.local_config_fullpath,
                             TMP_USER_CONFIG_FILE)
                doc = self._bsd.read_toml_file(filename)
                result = os.path.exists(filename)
                self.assertTrue(result, msg.format(expected, result))
                self.assertIsInstance(doc, dict)
            elif expected == self._bsd. ERR_FILE_NOT_FOUND:
                self._bsd.read_toml_file(filename)
                result = self._bsd.error
                self.assertEqual(expected, result, msg.format(
                    expected, result))
            else:
                self.make_file(filename, bad_data)
                self._bsd.read_toml_file(filename)
                result = self._bsd.error
                self.assertEqual(expected, result, msg.format(
                    expected, result))

    #@unittest.skip("Temporarily skipped")
    def test_err_msg(self):
        """
        Test that the err_msg properties returns an error message.
        """
        data = (None, "Test Message")
        msg = "Expected '{}', found '{}'."

        for test_msg in data:
            self._bsd.err_msg = test_msg
            result = self._bsd.err_msg
            self.assertEqual(test_msg, result, msg.format(test_msg, result))

    #@unittest.skip("Temporarily skipped")
    def test_error(self):
        """
        Test that the error properties returns an error message.
        """
        data = (None, 1)
        msg = "Expected '{}', found '{}'."

        for test_msg in data:
            self._bsd.error = test_msg
            result = self._bsd.error
            self.assertEqual(test_msg, result, msg.format(test_msg, result))


class BaseTomlTest(BaseTests, unittest.TestCase):

    def __init__(self, name, *args, **kwargs):
        super().__init__(name, *args, **kwargs)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        patchers(cls)

    def _make_file(self, filename, data):
        with open(filename, 'w') as f:
            f.write(data)

    def _remove_test_files(self, files):
        for file in files:
            try:
                os.remove(file)
            except FileNotFoundError:
                pass


class TestTomlMetaData(BaseTomlTest):
    _NUM_PANELS = 4

    def __init__(self, name, *args, **kwargs):
        super().__init__(name, *args, **kwargs)

    def setUp(self):
        check_flag(self.__class__.__name__)
        self._tmd = TomlMetaData()
        self._tmd.panel_config = self._tmd.parse_toml(
            self._tmd.local_config_fullpath)

        self.NUM_MONTHS = {'bahai': 20, 'generic': 12}.get(
            self._tmd.config_type)

    def tearDown(self):
        self._tmd.panel_config = None
        self._tmd = None
        files = (TMP_USER_CONFIG_FILE,)
        self._remove_test_files(files)

    #@unittest.skip("Temporarily skipped")
    def test_toml_version(self):
        """
        Test that the toml_version property returns the version of the
        TOML config files.
        """
        result = self._tmd.toml_version
        self.assertEqual((2, 0, 0), result)

    #@unittest.skip("Temporarily skipped")
    def test_title(self):
        """
        Test that the title property returns the META data title.
        """
        expected = "Bahá'í Bookkeeper"
        result = self._tmd.title
        self.assertEqual(expected, result)

    #@unittest.skip("Temporarily skipped")
    def test_panels_property(self):
        """
        Test that the panel property returns a list of list containing
        [[Menu Name, Toml File Name],...]
        """
        log.debug("Testing test_panels_property")
        panels = self._tmd.panels
        num_panels = len(panels)
        msg = f"There should be {self._NUM_PANELS}, found {num_panels}."
        self.assertEqual(self._NUM_PANELS, num_panels, msg)
        expected = 4  # Panel Title, Internam Name, Editable (bool)
        msg = (f"There should be {expected} fields in each panel object, "
               "found {} in panel {}.")

        for panel in panels:
            result = len(panel)
            self.assertEqual(expected, result, msg.format(result, panel))

    #@unittest.skip("Temporarily skipped")
    def test_locale_prefix_property(self):
        """
        Test that the locality prefix is correct.

        Note: This is only tested for the Bahá'í app.
        """
        if self._tmd.config_type == 'bahai':
            locale_prefix = self._tmd.locale_prefix
            found_num_prefix = len(locale_prefix)
            expected = 2
            msg = f"There should be {expected}, found {found_num_prefix}."
            self.assertEqual(expected, found_num_prefix, msg)

    #@unittest.skip("Temporarily skipped")
    def test_font_16_bold(self):
        """
        Test that the font is correct.
        """
        font_16_bold = self._tmd.font_16_bold
        expected = 16
        found_points = font_16_bold[0]
        msg = f"The points should be {expected}, found {found_points}."
        self.assertEqual(expected, found_points, msg)
        # Test weight
        expected = 'FONTWEIGHT_BOLD'
        found_weight = font_16_bold[3]
        msg = f"The weight should be {expected}, found {found_weight}."
        self.assertEqual(expected, found_weight, msg)

    #@unittest.skip("Temporarily skipped")
    def test_font_14_bold(self):
        """
        Test that the font is correct.
        """
        font_14_bold = self._tmd.font_14_bold
        expected = 14
        found_points = font_14_bold[0]
        msg = f"The points should be {expected}, found {found_points}."
        self.assertEqual(expected, found_points, msg)
        # Test weight
        expected = 'FONTWEIGHT_BOLD'
        found_weight = font_14_bold[3]
        msg = f"The weight should be {expected}, found {found_weight}."
        self.assertEqual(expected, found_weight, msg)

    #@unittest.skip("Temporarily skipped")
    def test_font_12_normal_property(self):
        """
        Test that the font is correct.
        """
        font_12_normal = self._tmd.font_12_normal
        # Test points
        expected = 12
        found_points = font_12_normal[0]
        msg = f"The points should be {expected}, found {found_points}."
        self.assertEqual(expected, found_points, msg)
        # Test weight
        expected = 'FONTWEIGHT_NORMAL'
        found_weight = font_12_normal[3]
        msg = f"The weight should be {expected}, found {found_weight}."
        self.assertEqual(expected, found_weight, msg)

    #@unittest.skip("Temporarily skipped")
    def test_font_12_bold_property(self):
        """
        Test that the font is correct.
        """
        font_12_bold = self._tmd.font_12_bold
        # Test points
        expected = 12
        found_points = font_12_bold[0]
        msg = f"The points should be {expected}, found {found_points}."
        self.assertEqual(expected, found_points, msg)
        # Test weight
        expected = 'FONTWEIGHT_BOLD'
        found_weight = font_12_bold[3]
        msg = f"The weight should be {expected}, found {found_weight}."
        self.assertEqual(expected, found_weight, msg)

    #@unittest.skip("Temporarily skipped")
    def test_font_10_normal_property(self):
        """
        Test that the font is correct.
        """
        font_10_normal = self._tmd.font_10_normal
        # Test points
        expected = 10
        found_points = font_10_normal[0]
        msg = f"The points should be {expected}, found {found_points}."
        self.assertEqual(expected, found_points, msg)
        # Test weight
        expected = 'FONTWEIGHT_NORMAL'
        found_weight = font_10_normal[3]
        msg = f"The weight should be {expected}, found {found_weight}."
        self.assertEqual(expected, found_weight, msg)

    #@unittest.skip("Temporarily skipped")
    def test_font_10_bold_property(self):
        """
        Test that the font is correct.
        """
        font_10_bold = self._tmd.font_10_bold
        # Test points
        expected = 10
        found_points = font_10_bold[0]
        msg = f"The points should be {expected}, found {found_points}."
        self.assertEqual(expected, found_points, msg)
        # Test weight
        expected = 'FONTWEIGHT_BOLD'
        found_weight = font_10_bold[3]
        msg = f"The weight should be {expected}, found {found_weight}."
        self.assertEqual(expected, found_weight, msg)

    #@unittest.skip("Temporarily skipped")
    def test_get_font(self):
        """
        Test that the proper font is returned.
        """
        fonts = {'font_12_normal': (12, 'FONTWEIGHT_NORMAL'),
                 'font_12_bold': (12, 'FONTWEIGHT_BOLD'),
                 'font_10_normal': (10, 'FONTWEIGHT_NORMAL'),
                 'font_10_bold': (10, 'FONTWEIGHT_BOLD'),
                 'font_100_normal': (100, 'DOES_NOT_EXIST')}
        msg = "The font {} should be {}, found {}. "

        for font_type, values in fonts.items():
            font = self._tmd.get_font(font_type)

            if font is None:
                err_msg0 = f"Invalid font_type, found '{font_type}'"
                full_path = os.path.join(self._tmd.user_log_fullpath,
                                         LOGFILE_NAME)
                file_data = self.read_text_file(full_path)
                result = self.find_text(file_data, 'get_font', 1, err_msg0)
                self.assertIn(err_msg0, result)
            else:
                self.assertEqual(values[0], font[0], msg.format(
                    'points', values[0], font[0]))
                self.assertEqual(values[1], font[3], msg.format(
                    'weight', values[0], font[3]))

    #@unittest.skip("Temporarily skipped")
    def test_data_entry_title_data(self):
        """
        Test that the data_entry_title_data method returns the data entry
        titles.
        """
        result = self._tmd.data_entry_title_data
        self.assertIsInstance(result, list)
        self.assertIsInstance(result[0], list)

    #@unittest.skip("Temporarily skipped")
    def test_data_entry_labels(self):
        """
        Test that the data_entry_labels method returns the data entry labels.
        """
        result = self._tmd.data_entry_labels
        self.assertIsInstance(result, list)
        self.assertIsInstance(result[0], list)


class TestTomlPanelConfig(BaseTomlTest):
    BUDGET_CHANGE_FILE = 'budget_bahai.toml'
    BUDGET_CHANGE_PATH = os.path.join(TMP_TESTING_DATA_DIR, BUDGET_CHANGE_FILE)

    def __init__(self, name, *args, **kwargs):
        super().__init__(name, *args, **kwargs)

    def setUp(self):
        check_flag(self.__class__.__name__)
        self._tpc = TomlPanelConfig()
        self.log_path = os.path.join(self._tpc.user_log_fullpath, LOGFILE_NAME)
        self.backup_file = f"{TMP_USER_CONFIG_FILE}.bak"
        self._TESTING = True

    def tearDown(self):
        files = (TMP_USER_CONFIG_FILE, TMP_LOCAL_CONFIG_FILE,
                 self.backup_file)
        self._remove_test_files(files)
        self._TESTING = False

    #@unittest.skip("Temporarily skipped")
    @patch('src.config.TomlPanelConfig.user_config_fullpath',
           TMP_USER_CONFIG_FILE)
    def test__has_user_config(self):
        """
        Test that the _has_user_config property returns `True` or `False`
        depending on if the user config file exists and that on `False` a
        log message is created.
        """
        err_msg0 = "The path '{}' does not exist, file will be copied."
        data = (False, True)
        msg = "Expected {}, found {}."
        good_file = TMP_USER_CONFIG_FILE

        for expected in data:
            if expected:
                self._make_file(good_file, "This is mostly an empty file.")

                with patch('src.config.TomlPanelConfig.user_config_fullpath',
                           good_file):
                    result = self._tpc._has_user_config
                    self.assertTrue(result, msg.format(expected, result))
            else:
                result = self._tpc._has_user_config
                self.assertFalse(result, msg.format(expected, result))
                file_data = self.read_text_file(self.log_path)
                err_msg = err_msg0.format(self._tpc.user_config_fullpath)
                result = self.find_text(
                    file_data, 'Start logging for TestTomlPanelConfig',
                    10, err_msg)
                self.assertIn(err_msg, result)

    #@unittest.skip("Temporarily skipped")
    def test__has_local_config(self):
        """
        Test that the _has_local_config property returns `True` or `False`
        depending on if the local config file exists and that on `False` a
        log message is created.
        """
        err_msg0 = "The path '{}' does not exist, exiting application."
        data = (True, False)
        msg = "Expected {}, found {}."

        for expected in data:
            if expected:
                result = self._tpc._has_local_config
                self.assertTrue(result, msg.format(expected, result))
            else:
                bad_file = '/tmp/DoesNotExist'

                with patch('src.config.TomlPanelConfig.local_config_fullpath',
                           bad_file):
                    result = self._tpc._has_local_config
                    self.assertFalse(result, msg.format(expected, result))
                    file_data = self.read_text_file(self.log_path)
                    err_msg = err_msg0.format(bad_file)
                    result = self.find_text(
                        file_data, 'Start logging for TestTomlPanelConfig',
                        10, err_msg)
                    self.assertIn(err_msg, result)

    #@unittest.skip("Temporarily skipped")
    @patch('src.config.TomlPanelConfig.user_config_fullpath',
           TMP_USER_CONFIG_FILE)
    def test_initializing_config(self):
        """
        Test that the initializing_config method copies the local config and
        the backup files to the user location.
        """
        msg = "Expected {}, found {}."
        self._tpc.initializing_config()
        result = os.path.exists(self._tpc.user_config_fullpath)
        self.assertTrue(result, msg.format(True, result))
        result = os.path.exists(self.backup_file)
        self.assertTrue(result, msg.format(True, result))

    #@unittest.skip("Temporarily skipped")
    def test_recover_config(self):
        """
        Test that the recover_config method recovers from various error
        conditions.
        """
        err_msg0 = "Cannot parse file '{}' may be corrupted,"
        err_msg1 = "Cannot parse zero length file .{}'."
        err_msg2 = "File '{}' not found."
        data0 = "[meta]\njunk = {key=value\n}"
        data = (
            (data0, (self._tpc.ERR_TOML_ERROR, True, err_msg0)),
            ('', (self._tpc.ERR_ZERO_LENGTH_FILE, True, err_msg1)),
            (None, (self._tpc.ERR_FILE_NOT_FOUND, True, err_msg2)),
            )
        msg = "Expected {}, found {}."

        for bad_data, expected in data:
            if bad_data is not None:
                self._make_file(self._tpc.user_config_fullpath, bad_data)
            else:
                files = (TMP_USER_CONFIG_FILE, TMP_LOCAL_CONFIG_FILE,
                         self.backup_file)
                self._remove_test_files(files)

            self._tpc.is_valid
            result = self._tpc.error
            self.assertEqual(expected[0], result, msg.format(
                expected[0], result))
            self._tpc.recover_config()
            result = self._tpc.is_valid
            self.assertEqual(expected[1], result, msg.format(
                expected[1], result))
            file_data = self.read_text_file(self.log_path)
            err_msg = expected[2].format(self._tpc.user_config_fullpath)
            result = self.find_text(
                file_data, 'Start logging for TestTomlPanelConfig',
                10, expected[2])

    #@unittest.skip("Temporarily skipped")
    def test_is_valid_property(self):
        """
        Test that the is_valid property returns a True for normal operation.
        """
        # Copy files to temporary locations.
        shutil.copy2(self._tpc.local_config_fullpath,
                     self._tpc.user_config_fullpath)
        # Run test
        ret = self._tpc.is_valid
        msg = f"Expected True, found {ret}."
        self.assertTrue(ret, msg)

    #@unittest.skip("Temporarily skipped")
    def test__validate(self):
        """
        Test that the _validate method reads the TOML file and returns
        true or false depending on the files viability.
        """
        data = (
            (True, True),
            (False, False)
            )
        msg = "Expected {}, found {}."

        for valid, expected in data:
            if valid:
                shutil.copy2(self._tpc.local_config_fullpath,
                             self._tpc.user_config_fullpath)
                result = self._tpc._validate()
                self.assertEqual(expected, result, msg.format(
                    expected, result))
            else:
                bad_data = "[meta]\njunk = {key=value\n}"
                self._make_file(self._tpc.user_config_fullpath, bad_data)
                result = self._tpc._validate()
                self.assertEqual(expected, result, msg.format(
                    expected, result))

    #@unittest.skip("Temporarily skipped")
    def test__copy_file(self):
        """
        Test that the _copy_file method correctly copies a file.
        """
        file0 = TMP_USER_CONFIG_FILE
        err_msg0 = "Could not copy file {} to {},"

        data = (
            (file0, self.backup_file, True),
            ('', self.backup_file, self._tpc.ERR_FILE_NOT_FOUND),
            )
        msg = "Expected {}, found {}."

        for f0, f1, expected in data:
            if f0:
                self._make_file(f0, "Nothing much.")
                self._tpc._copy_file(f0, f1)
                result = os.path.exists(f1)
                self.assertTrue(result, msg.format(expected, result))
            else:
                self._tpc._copy_file(f0, f1)
                self.assertEqual(expected, self._tpc.error, msg.format(
                    expected, self._tpc.error))
                file_data = self.read_text_file(self.log_path)
                err_msg = err_msg0.format(f0, f1)
                result = self.find_text(
                    file_data, 'Start logging for TestTomlPanelConfig',
                    10, err_msg)
                self.assertIn(err_msg, result)

    #@unittest.skip("Temporarily skipped")
    def test_find_change_file(self):
        """
        Test that a change file is found and has the correct format and data.
        """
        from_path = os.path.join(TMP_TESTING_DATA_DIR, '..',
                                 self.BUDGET_CHANGE_FILE)
        shutil.copy2(from_path, self.BUDGET_CHANGE_PATH)
        panel_name = 'budget'
        result = self._tpc.find_change_file(panel_name)
        self.assertNotEqual(result, {})

        for widget, values in result[panel_name]['widgets'].items():
            inner = find_dict(values)
            self.assertEqual(1, len(inner['pos']))


class TestTomlAppConfig(BaseTomlTest):
    TMP_USER_APP_FILE = '/tmp/user_app_config.toml'
    TMP_UNWRITABLE_PATH = '/invalid_test.toml'

    def __init__(self, name, *args, **kwargs):
        super().__init__(name, *args, **kwargs)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        if not wx.GetApp():
            cls.app = wx.App(False)

        display = wx.Display()
        cls.rect = display.GetClientArea()

    @classmethod
    def tearDownClass(cls):
        if wx.GetApp():
            wx.GetApp().Destroy()

    def setUp(self):
        check_flag(self.__class__.__name__)
        self._tac = TomlAppConfig()
        self.log_path = os.path.join(self._tac.user_log_fullpath, LOGFILE_NAME)

    def tearDown(self):
        files = (self.TMP_USER_APP_FILE, TMP_USER_APP_CONFIG_FILE)
        self._remove_test_files(files)

    def _create_config(self):
        self._tac._create_app_config()
        return self._tac.is_valid

    #@unittest.skip("Temporarily skipped")
    def test__has_app_user_config(self):
        """
        Test that the _has_app_user_config property returns `True` or `False`
        depending on if the local config file exists and that on `False` a
        log message is created.
        """
        err_msg0 = "The path '{}' does not exist, file will be created."
        data = (True, False)
        msg = "Expected {}, found {}."
        good_file = self.TMP_USER_APP_FILE

        for expected in data:
            if expected:
                with open(good_file, 'w') as f:
                    f.write("This is mostly an empty file.")

                with patch('src.config.TomlAppConfig.user_app_config_fullpath',
                           good_file):
                    result = self._tac._has_app_user_config
                    self.assertTrue(result, msg.format(expected, result))
            else:
                bad_file = '/tmp/DoesNotExist'

                with patch('src.config.TomlAppConfig.user_app_config_fullpath',
                           bad_file):
                    result = self._tac._has_app_user_config
                    self.assertFalse(result, msg.format(expected, result))
                    file_data = self.read_text_file(self.log_path)
                    err_msg = err_msg0.format(bad_file)
                    result = self.find_text(
                        file_data, 'Start logging for TestTomlAppConfig',
                        10, err_msg)
                    self.assertIn(err_msg, result, msg.format(err_msg, result))

    #@unittest.skip("Temporarily skipped")
    @patch('src.config.TomlPanelConfig.user_app_config_fullpath',
           TMP_USER_APP_CONFIG_FILE)
    def test_initializing_config(self):
        """
        Test that the initializing_config method copies the local app config
        to the user location.
        """
        msg = "Expected {}, found {}."
        self._tac.initializing_config(self.rect.width, self.rect.height)
        result = os.path.exists(self._tac.user_app_config_fullpath)
        self.assertTrue(result, msg.format(True, result))

    #@unittest.skip("Temporarily skipped")
    def test_recover_config(self):
        """
        Test that the recover_config method recovers from various error
        conditions.
        """
        self._tac.initializing_config(2560, 1396)
        err_msg0 = "Cannot parse file '{}' may be corrupted,"
        err_msg1 = "Cannot parse zero length file .{}'."
        data0 = "[meta]\njunk = {key=value\n}"
        data = (
            (data0, True, (self._tac.ERR_TOML_ERROR, True, err_msg0)),
            ('', True, (self._tac.ERR_ZERO_LENGTH_FILE, True, err_msg1)),
            )
        msg = "Expected {}, found {}."

        for bad_data, valid, expected in data:
            self._make_file(self._tac.user_app_config_fullpath, bad_data)

            if valid:
                self._tac.is_valid
                result = self._tac.error
                self.assertEqual(expected[0], result, msg.format(
                    expected[0], result))
                self._tac.recover_config()
                result = self._tac.is_valid
                self.assertEqual(expected[1], result, msg.format(
                    expected[1], result))
                file_data = self.read_text_file(self.log_path)
                err_msg = expected[2].format(
                    self._tac.user_app_config_fullpath)
                result = self.find_text(
                    file_data, 'Start logging for TestTomlAppConfig',
                    10, expected[2])

    #@unittest.skip("Temporarily skipped")
    def test_is_valid(self):
        """
        Test that the is_valid property returns a boolean for normal
        operation.
        """
        # Create file
        self._tac.initializing_config(self.rect.width, self.rect.height)
        # Run test
        ret = self._tac.is_valid
        msg = f"Expected True, found {ret}."
        self.assertTrue(ret, msg)

    #@unittest.skip("Temporarily skipped")
    def test__validate(self):
        """
        Test that the _validate method reads the TOML file and returns
        true or false depending on the files viability.
        """
        data = (
            (True, True),
            (False, False)
            )
        msg = "Expected {}, found {}."

        for valid, expected in data:
            if valid:
                self._tac.initializing_config(self.rect.width,
                                              self.rect.height)
                result = self._tac._validate()
                self.assertEqual(expected, result, msg.format(
                    expected, result))
            else:
                bad_data = "[meta]\njunk = {key=value\n}"
                self._make_file(self._tac.user_app_config_fullpath, bad_data)
                result = self._tac._validate()
                self.assertEqual(expected, result, msg.format(
                    expected, result))

    #@unittest.skip("Temporarily skipped")
    @patch('src.config.TomlAppConfig.user_app_config_fullpath',
           TMP_USER_APP_FILE)
    def test_create_app_config(self):
        """
        Test that the application config file is created.

        File should contain the following data:
        {'app-size': {'default': <depends on monitor>,
                      'size': <depends on monitor>,
                      'scale-factor': <depends on monitor>},
         'app-config': {'config-filename': 'bahai.toml'}}
        """
        self._tac.initializing_config(self.rect.width, self.rect.height)
        scaled = [int(round(v * self._tac.scale_factor)) for v in (645, 850)]
        data = (
            ('app-size', 'default', scaled),
            ('app-size', 'size', scaled),
            ('app-size', 'scale-factor', self._tac.scale_factor),
            ('app-config', 'config-filename', 'bahai.toml'),
            )
        msg = "Expected {} for {}, found {}."
        ret = self._create_config()
        self.assertTrue(ret)

        for table, key, expected in data:
            doc = self._tac.app_config
            result = doc[table][key]
            self.assertEqual(expected, result, msg.format(
                expected, key, result))

    #@unittest.skip("Temporarily skipped")
    @patch('src.config.TomlAppConfig.user_app_config_fullpath',
           TMP_USER_APP_FILE)
    def test_get_value(self):
        """
        Test that a value can be found.

        File should contain the following data:
        {'app-size': {'default': [530, 830], 'size': [530, 830]}}
        """
        self._create_config()
        value = self._tac.get_value('app-size', 'default')
        msg = f"Value should be a list, found '{value}'."
        self.assertTrue(isinstance(value, list), msg)

    #@unittest.skip("Temporarily skipped")
    @patch('src.config.TomlAppConfig.user_app_config_fullpath',
           TMP_USER_APP_FILE)
    def test_get_value_invalid_key(self):
        """
        Test that an invalid key is logged.

        File should contain the following data:
        {'app-size': {'default': [530, 830], 'size': [530, 830]}}
        """
        self._create_config()
        invalid_key = 'invalid'

        with self.assertRaises(AssertionError) as cm:
            self._tac.get_value('app-size', invalid_key)

        ex = str(cm.exception)
        msg = f"The key '{invalid_key}' was found, {ex}"
        self.assertIn('invalid', ex, msg)

    #@unittest.skip("Temporarily skipped")
    @patch('src.config.TomlAppConfig.user_app_config_fullpath',
           TMP_USER_APP_FILE)
    def test_update_app_config(self):
        """
        Test that a value can be updated.
        """
        self._create_config()
        changed_value = [600, 900]
        self._tac.update_app_config('app-size', 'default', changed_value)
        value = self._tac.get_value('app-size', 'default')
        msg = f"Expected '{changed_value}' found '{value}'."
        self.assertEqual(changed_value, value, msg)

    #@unittest.skip("Temporarily skipped")
    @patch('src.config.TomlAppConfig.user_app_config_fullpath',
           TMP_USER_APP_FILE)
    def test_update_app_config_key_not_found(self):
        """
        Test that a value for a new key gets added properly.

        File should contain the following data:
        {'app-size': {'default': [530, 830], 'size': [530, 830]}}
        """
        self._create_config()
        # Test that the new key does not exist yet.
        new_key = 'test_key'

        with self.assertRaises(AssertionError) as cm:
            value = self._tac.get_value('app-size', new_key)

        ex = str(cm.exception)
        msg = f"The key '{new_key}' was found, {ex}"
        self.assertIn(new_key, ex, msg)

        # Test that the new key can be added and found.
        new_value = 'Test Value'
        self._tac.update_app_config('app-size', new_key, new_value)
        value = self._tac.get_value('app-size', new_key)
        msg = f"Expected '{new_value}' found '{value}'."
        self.assertEqual(new_value, value, msg)

    #@unittest.skip("Temporarily skipped")
    @patch('src.config.TomlAppConfig.user_app_config_fullpath',
           TMP_USER_APP_FILE)
    def test_update_app_config_table_not_found(self):
        """
        Test that a value for a new table and key gets added properly.

        File should contain the following data:
        {'app-size': {'default': [530, 830], 'size': [530, 830]}}
        """
        self._create_config()
        # Test that the new table is not found.
        new_table = 'new_table'
        new_key = 'test_key'

        with self.assertRaises(AssertionError) as cm:
            value = self._tac.get_value(new_table, new_key)

        ex = str(cm.exception)
        msg = f"The table '{new_table}' was found, {ex}"
        self.assertIn(new_table, ex, msg)

        # Test that the new table and key can be added and found.
        new_value = 'Test Value'
        self._tac.update_app_config(new_table, new_key, new_value)
        value = self._tac.get_value(new_table, new_key)
        msg = f"Expected '{new_value}' found '{value}'."
        self.assertEqual(new_value, value, msg)

    #@unittest.skip("Temporarily skipped")
    @patch('src.config.TomlAppConfig.user_app_config_fullpath',
           TMP_UNWRITABLE_PATH)
    def test__write_file_open_failed(self):
        """
        Test that writing to a file fails when a unwritable path is provided.
        """
        with self.assertRaises(PermissionError) as cm:
            self._tac._write_file('Invalid path')

        ex = str(cm.exception)
        msg = (f"The file '{self.TMP_UNWRITABLE_PATH}' could not be "
               f"written, {ex}")
        self.assertIn(self.TMP_UNWRITABLE_PATH, ex, msg)


class TestTomlAppConfigAsync(BaseAsyncTests):

    async def asyncTearDown(self):
        self.db.cache._flush_cache()
        await self.truncate_all_tables()

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        patchers(cls)

    def setUp(self):
        check_flag(self.__class__.__name__)
        self._tac = TomlAppConfig()

    async def test_get_filename(self):
        data = (
            (False, 'bahai.toml'),
            (True, 'new_york.toml'),
            )
        msg = "Expected {}, found {}."

        for store, expected in data:
            if store:
                await self.db.create_db()
                await self.insert_data()
                await self.db.cache.load()

            result = self._tac.get_filename()
            self.assertEqual(expected, result, msg.format(expected, result))


class TestTomlCreatePanel(BaseTomlTest):
    _TESTING_ENV_PATH = os.path.join(BASE_DIR, 'tests', 'data')

    def __init__(self, name, *args, **kwargs):
        super().__init__(name, *args, **kwargs)

    def setUp(self):
        check_flag(self.__class__.__name__)
        self._tcp = TomlCreatePanel()
        items = self._create_toml_doc('budget')  # This must be budget.
        self._tcp.initialize_changes('budget', items)
        self._TESTING = True

    def tearDown(self):
        self._TESTING = False

    def _create_toml_doc(self, panel_name: str=None):
        full_path = os.path.join(BASE_DIR, 'tests', 'panels.toml')
        data = Path(full_path).read_text()
        doc = tk.loads(data)

        if panel_name:
            doc = doc.get(panel_name, {}).get('widgets', {})

        return doc

    def _widget_data_by_label(self, panel=False, hidden=False) -> dict:
        """
        Creates a dict where the key is the StaticText label. Since
        CtrlText widgets do not have labels they are not in the created dict.

        :returns: A dict with only StaticText widgets.
        :rtype: dict
        """
        result = {}

        if panel:
            items = self._tcp.current_panel
        else:
            items = self._tcp.changes['budget']['widgets']

        for key, value in items.items():
            widget = find_dict(value)

            if hidden:
                hide = widget.get('hidden', False)
                result[key] = widget
            else:
                args = widget.get('args', [])

                if len(args) > 2 and args[2]:
                    result[args[2]] = (key, value)

        return result

    #@unittest.skip("Temporarily skipped")
    def test_last_changed_getter_setter(self):
        """
        Test that the last_changed properties gets and sets the last changed
        widget data.
        """
        expected = ('Field Name', 30, 'add')
        self._tcp.last_changed = expected
        result = self._tcp.last_changed
        self.assertEqual(expected, result)

    #@unittest.skip("Temporarily skipped")
    def test_current_panel_getter_and_setter(self):
        """
        Test both the setter and getter for the current_panel properties.
        """
        expected = self._create_toml_doc()
        self._tcp.current_panel = expected
        result = self._tcp.current_panel
        msg = f"Expected {expected}, found {result}."
        self.assertEqual(expected, result, msg)

    #@unittest.skip("Temporarily skipped")
    def test_changes_getter_and_setter(self):
        """
        Test both the setter and getter for the changes properties.
        """
        changes = {'budget': {'widgets': {
            'widget_28': ['StaticText', 'w_fg_color_1', {
                'args': ['self', 'ID_ANY',
                         "Bahá'í Chair for World Peace - Reserved Fund:"],
                'min': [-1, -1],
                'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT', 6],
                'pos': [0], 'span': [1, 1], 'hidden': True}],
            'widget_29': ['TextCtrl', 'w_bg_color_1', 'w_fg_color_1', {
                'args': ['self', 'ID_ANY', ''], 'style': 'TE_RIGHT',
                'min': [-1, 26],
                'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT | TOP', 6],
                'pos': [1], 'span': [1, 1], 'financial': True,
                'mandatory': False, 'hidden': True}],
            'widget_09': ['StaticText', 'w_fg_color_1', {
                'args': ['self', 'ID_ANY', 'New Fund'], 'min': [-1, -1],
                'add': [0, 'ALIGN_BOTTOM | LEFT | RIGHT | TOP', 6], 'pos': [0],
                'span': [1, 1]}],
            'widget_10': ['TextCtrl', 'w_bg_color_1', 'w_fg_color_1', {
                'args': ['self', 'ID_ANY', ''], 'style': 'TE_RIGHT',
                'min': [-1, -1],
                'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT | TOP', 6],
                'pos': [1], 'span': [1, 1]}]}}}
        self._tcp.changes = changes
        result = self._tcp.changes
        self.assertEqual(changes, result)

    #@unittest.skip("Temporarily skipped")
    def test_all_field_names(self):
        """
        Test that the all_field_names property returns all the names of
        all panels.
        """
        number_of_widgets = 45
        err_msg = "There is no panel that is currently being worked on."

        try:
            self._tcp.all_field_names
        except AssertionError as e:
            self.assertEqual(err_msg, str(e))

        names = self._tcp.all_field_names
        msg = f"Expected {number_of_widgets}, found {len(names)}."
        self.assertEqual(number_of_widgets, len(names), msg)

    #@unittest.skip("Temporarily skipped")
    def test_field_names(self):
        """
        Test that the field_names property returns the field names of a
        specified panel.
        """
        number_of_widgets = 36
        names = self._tcp.field_names
        msg = f"Expected {number_of_widgets}, found {len(names)}."
        self.assertEqual(number_of_widgets, len(names), msg)

    #@unittest.skip("Temporarily skipped")
    def test_field_names_by_category(self):
        """
        Test that the field_names_by_category property returns the field
        names by category.
        """
        cat0 = 'Rollover from Last Year'
        cat1 = "Local Bahá'í Expenses"
        data = (
            (cat0, 4),
            (cat1, 5),
            )
        msg = "Expected {}, found {}."

        for cat, expected_result in data:
            names = self._tcp.field_names_by_category.get(cat)
            self.assertEqual(expected_result, len(names), msg.format(
                expected_result, len(names)))

    #@unittest.skip("Temporarily skipped")
    def test_add_widgets(self):
        """
        Test that the add_widgets method adds a StaticText and TextCtrl
        to the end of the current panel.
        """
        expect0 = ('widget_81',
                   ['StaticText', 'w_fg_color_1',
                    {'args': ['self', 'ID_ANY', 'Test Fund:'], 'min': [-1, -1],
                     'add': [0, 'ALIGN_BOTTOM | LEFT | RIGHT | TOP', 6],
                     'pos': [0], 'span': [1, 1], 'added': True}])
        expect1 = (['TextCtrl', 'w_bg_color_1', 'w_fg_color_1',
                   {'args': ['self', 'ID_ANY', ''], 'style': 'TE_RIGHT',
                    'min': [-1, -1],
                    'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT | TOP',
                            6], 'pos': [1], 'span': [1, 1], 'financial': True,
                    'mandatory': False, 'added': True}])

        data = (
            ('Test Fund:', None, (expect0, expect1)),
            ('Test Fund:', 81, (expect0, expect1)),
            )
        msg = "Expected {}, found {}."

        for label, key_num, expected in data:
            self._tcp.add_widgets(label, key_num)
            values = self._widget_data_by_label()
            result = values.get(label)
            self.assertEqual(expected[0], result, msg.format(
                expected[0], result))
            w_key = result[0]
            kn = self._tcp._find_key_num(w_key)
            ct_key = self._tcp._make_key(kn + 1)
            result = self._tcp.changes['budget']['widgets'].get(ct_key)
            self.assertEqual(expected[1], result, msg.format(
                expected[0], result))

    #@unittest.skip("Temporarily skipped")
    def test_hide_widget(self):
        """
        Test that the hide_widget method is able to hide the StaticText
        and CtrlText widget pair.
        """
        label = "Bahá'í Chair for World Peace - Reserved Fund:"
        w_key = 'widget_28'
        expect0 = ['StaticText', 'w_fg_color_1',
                   {'args': ['self', 'ID_ANY',
                             "Bahá'í Chair for World Peace - Reserved Fund:"],
                    'min': [-1, -1],
                    'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT', 6],
                    'pos': [0], 'span': [1, 1], 'hidden': True}]
        expect1 = ['TextCtrl', 'w_bg_color_1', 'w_fg_color_1',
                   {'args': ['self', 'ID_ANY', ''], 'style': 'TE_RIGHT',
                    'min': [-1, 26],
                    'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT | TOP',
                            6], 'pos': [1], 'span': [1, 1], 'financial': True,
                    'mandatory': False, 'hidden': True}]
        expect2 = (label, 'hide')
        msg = "Expected {}, found {}."

        self._tcp.hide_widget(label)
        widgets = self._tcp.changes['budget']['widgets']
        # Test 1
        result = widgets.get(w_key)
        self.assertEqual(expect0, result, msg.format(expect0, result))
        # Test 2
        kn = self._tcp._find_key_num(w_key)
        ct_key = self._tcp._make_key(kn + 1)
        result = widgets.get(ct_key)
        self.assertEqual(expect1, result, msg.format(expect1, result))
        # Test 3
        lc = self._tcp.last_changed
        self.assertEqual(expect2, lc, msg.format(expect2, lc))

    #@unittest.skip("Temporarily skipped")
    def test_rename_label(self):
        """
        Test that the rename_label method renames the StaticText widget.
        """
        old_label = "OCS Holdings:"
        new_label = "Online Contribution Service Holdings:"
        expect0 = ['StaticText', 'w_fg_color_1',
                   {'args': ['self', 'ID_ANY', new_label],
                    'min': [-1, -1],
                    'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT', 6],
                    'pos': [0], 'span': [1, 1], 'hidable': False,
                    'old_label': old_label, 'orig_label': 'OCS Holdings:'}]
        expect1 = (old_label, new_label, 'rename')
        data = (
            (old_label, new_label, (expect0, expect1)),
            )
        msg = "Expected {}, found {}."

        for old, new, expected in data:
            self._tcp.rename_label(old, new)
            values = self._widget_data_by_label(panel=True).get(old)
            key = values[0]
            result = self._tcp.changes['budget']['widgets'].get(key)
            self.assertEqual(expected[0], result, msg.format(
                expected[0], result))
            lc = self._tcp.last_changed
            self.assertEqual(expected[1], lc, msg.format(expected[1], lc))

    #@unittest.skip("Temporarily skipped")
    def test_undo_change(self):
        """
        Test that the undo_change method reverses the last change.
        """
        def get_data(label, hidden=False):
            values = self._widget_data_by_label(hidden=hidden)
            return values.get(label)

        label = "Bahá'í Chair for World Peace - Reserved Fund:"
        new_label = 'Online Contribution Service Holdings:'
        data = (
            ('add', 'New Fund:', None, None, (None, None)),
            ('hide', label, 'widget_28', None, (False, None)),
            ('rename', 'OCS Holdings:', None, new_label, (new_label, None)),
            )
        msg = "Expected {}, found {}."

        for type_, label, widget, new_label, expected in data:
            if type_ == 'add':
                self._tcp.add_widgets(label)
                self._tcp.undo_change()
                result = get_data(label)
            elif type_ == 'hide':
                self._tcp.hide_widget(label)
                self._tcp.undo_change()
                item = get_data(widget, hidden=True)
                result = item['hidden']
            elif type_ == 'rename':
                self._tcp.rename_label(label, new_label)
                self._tcp.undo_change()
                item = get_data(new_label)
                result = item[1][2]['args'][2]

            self.assertEqual(expected[0], result, msg.format(
                expected[0], result))
            lc = self._tcp.last_changed
            self.assertEqual(expected[1], lc, msg.format(expected[1], lc))

    #@unittest.skip("Temporarily skipped")
    def test_save_updated_panel(self):
        """
        Test that the save_updated_panel method saves all changes to
        the panels data.
        """
        panel_name = 'budget'
        label = "Bahá'í Chair for World Peace - Reserved Fund:"
        items = {'budget': {'widgets': {
            'widget_28': ['StaticText', 'w_fg_color_1', {
                'args': ['self', 'ID_ANY',
                         "Bahá'í Chair for World Peace - Reserved Fund:"],
                'min': [-1, -1],
                'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT', 6],
                'pos': [0], 'span': [1, 1], 'hidden': True}],
            'widget_29': ['TextCtrl', 'w_bg_color_1', 'w_fg_color_1', {
                'args': ['self', 'ID_ANY', ''], 'style': 'TE_RIGHT',
                'min': [-1, 26],
                'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT | TOP', 6],
                'pos': [1], 'span': [1, 1], 'financial': True,
                'mandatory': False, 'hidden': True}],
            'widget_09': ['StaticText', 'w_fg_color_1', {
                'args': ['self', 'ID_ANY', 'New Fund'], 'min': [-1, -1],
                'add': [0, 'ALIGN_BOTTOM | LEFT | RIGHT | TOP', 6], 'pos': [0],
                'span': [1, 1]}],
            'widget_10': ['TextCtrl', 'w_bg_color_1', 'w_fg_color_1', {
                'args': ['self', 'ID_ANY', ''], 'style': 'TE_RIGHT',
                'min': [-1, -1],
                'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT | TOP', 6],
                'pos': [1], 'span': [1, 1]}]}}}
        self._tcp.changes = items
        self._tcp.save_updated_panel(panel_name)
        fullpath = os.path.join(self._TESTING_ENV_PATH, 'budget_bahai.toml')
        file_data = self.read_text_file(fullpath)

        for text in ('widget_28', 'widget_29', 'widget_09', 'widget_10'):
            result = self.find_text(file_data, 'coding', 21, text)
            self.assertIn(text, result)

        os.remove(fullpath)

    #@unittest.skip("Temporarily skipped")
    def test_cancel_updated_panel(self):
        """
        Test that the cancel_updated_panel method cancels all changes
        to the panels data.
        """
        self.assertTrue(self._tcp.current_panel)
        self._tcp.cancel_updated_panel()
        self.assertFalse(self._tcp.current_panel)

    #@unittest.skip("Temporarily skipped")
    def test__find_label_in_panel(self):
        """
        Test that the _find_label_in_panel method returns the key and data.
        """
        msg = "Expected {}, found {}."
        label = 'Expenses'
        expect0 = ('widget_13', [
            'StaticText', 'w_fg_color_1',
            {'args': ['self', 'ID_ANY', 'Expenses'], 'font': 'font_14_bold',
             'min': [-1, -1],
             'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT | TOP', 6],
             'pos': [0], 'span': [1, 2], 'hidable': False}])
        expect1 = (None, None)
        result = self._tcp._find_label_in_panel(label)
        self.assertEqual(expect0, result, msg.format(expect0, result))
        self._tcp.current_panel = {}
        result = self._tcp._find_label_in_panel(label)
        self.assertEqual(expect1, result, msg.format(expect1, result))

    #@unittest.skip("Temporarily skipped")
    def test__next_widget_num(self):
        """
        Test that the _next_widget_num property returns the next widget number.
        """
        msg = "Expected {}, found {}."
        expect0 = 81
        result = self._tcp._next_widget_num
        self.assertEqual(expect0, result, msg.format(expect0, result))

    #@unittest.skip("Temporarily skipped")
    def test__find_key_num(self):
        """
        Test that the _find_key_num method returns the numver at the end
        of the widget name.
        """
        msg = "Expected {}, found {}."
        w_name = 'widget_25'
        expect0 = 25
        result = self._tcp._find_key_num(w_name)
        self.assertEqual(expect0, result, msg.format(expect0, result))

    #@unittest.skip("Temporarily skipped")
    def test__make_key(self):
        """
        Test that the _make_key method returns the full widget name.
        """
        data = ((50, 'widget_50'),
                (100, 'widget_100')
                )
        msg = "Expected {}, found {}."

        for key_num, expected in data:
            result = self._tcp._make_key(key_num)
            self.assertEqual(expected, result, msg.format(expected, result))
