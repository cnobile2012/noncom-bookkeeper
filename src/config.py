# -*- coding: utf-8 -*-
#
# src/config.py
#
__docformat__ = "restructuredtext en"

import os
import re
import copy
import logging
import shutil
from datetime import datetime
from appdirs import AppDirs
from pathlib import Path

import tomlkit as tk

from .bases import find_dict
from .utilities import make_name, Borg, StoreObjects


class Settings(AppDirs, Borg):
    """
    This class has all the default app, file, and log names used bye the
    system.
    """
    _DEBUG = False
    _TESTING = False
    _BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    _APP_NAME = "nc-bookkeeper"
    _DEVELOPERS = ('Carl J. Nobile',)
    _LOGGER_NAME = "ncb"
    _LOGFILE_NAME = "ncbookkeeper.log"
    _LOCAL_CONFIG = os.path.join(_BASE_DIR, 'config')
    _DATA_FILE = 'data.sqlite3'
    _PANEL_FACTORY_DIR = 'factory'
    _CONFIG_FILES = {'local': {'bahai': 'default_bahai.toml',
                               'generic': 'default_generic.toml'},
                     'user': {'bahai': 'bahai.toml',
                              'generic': 'generic.toml'}}

    # Even if not in debug mode these two variables need to be defined
    # or the Borg won't like it and you may get assimilated.
    _debug_data_dir = ''
    _debug_log_dir = ''
    _testing_data_dir = ''

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(appname=self.app_name,
                         appauthor=self.primary_developer, *args, **kwargs)
        # The three lines below read an environment variable which is used
        # during the app build process. The default is to use the Baha'i
        # configuration.
        self.__config_type = os.environ.get('NCB_TYPE', 'bahai')
        self.__local_toml = self._CONFIG_FILES['local'][self.__config_type]
        self.__user_toml = self._CONFIG_FILES['user'][self.__config_type]
        # Setup the logger for this module.
        self.__app_toml = 'nc-bookkeeper.toml'
        self._log = logging.getLogger(self.logger_name)
        self.log_level = logging.INFO

    def create_dirs(self) -> None:
        """
        Create the directory tree based on the debug, testing, or absence
        of these flags.
        """
        if self.debug:
            self._debug_data_dir = os.path.join(self._BASE_DIR, 'data')
            self._debug_log_dir = os.path.join(self._debug_data_dir, 'log')

            if not os.path.exists(self._debug_data_dir):  # pragma: no cover
                os.makedirs(self._debug_data_dir, mode=0o775, exist_ok=True)

            if not os.path.exists(self._debug_log_dir):  # pragma: no cover
                os.makedirs(self._debug_log_dir, mode=0o775, exist_ok=True)

            if not os.path.exists(self.cached_factory_dir):  # pragma: no cover
                os.makedirs(self.cached_factory_dir, mode=0o775, exist_ok=True)

            paths = (self._debug_data_dir, self._debug_log_dir,
                     self.cached_factory_dir)
        elif self.testing:
            self._testing_data_dir = os.path.join(
                self._BASE_DIR, 'tests', 'data')

            if not os.path.exists(self._testing_data_dir):  # pragma: no cover
                os.makedirs(self._testing_data_dir, mode=0o775, exist_ok=True)

            if not os.path.exists(self.cached_factory_dir):  # pragma: no cover
                os.makedirs(self.cached_factory_dir, mode=0o775, exist_ok=True)

            paths = (self._testing_data_dir, self.cached_factory_dir)
        else:  # Production dirs
            if not os.path.exists(self.user_data_dir):  # pragma: no cover
                os.makedirs(self.user_data_dir, mode=0o775, exist_ok=True)

            if not os.path.exists(self.user_config_dir):  # pragma: no cover
                os.makedirs(self.user_config_dir, mode=0o775, exist_ok=True)

            if not os.path.exists(self.user_cache_dir):  # pragma: no cover
                os.makedirs(self.user_cache_dir, mode=0o775, exist_ok=True)

            if not os.path.exists(self.user_log_dir):  # pragma: no cover
                os.makedirs(self.user_log_dir, mode=0o775, exist_ok=True)

            if not os.path.exists(self.cached_factory_dir):  # pragma: no cover
                os.makedirs(self.cached_factory_dir, mode=0o775, exist_ok=True)

            paths = (self.user_data_dir, self.user_config_dir,
                     self.user_cache_dir, self.user_log_dir,
                     self.cached_factory_dir)

        self._log.info("Created, if necessary, the following paths: %s", paths)

    @property
    def local_toml(self) -> str:
        """
        Get the current path to the local TOML config file.
        """
        return self.__local_toml

    @local_toml.setter
    def local_toml(self, alt_path: str) -> None:
        """
        Set the current path to the local TOML config file.
        Used during startup so a, alternate config file can be used.
        """
        self.__local_toml = alt_path

    @property
    def log_level(self) -> int:
        return self._log.level

    @log_level.setter
    def log_level(self, level: int) -> None:
        self._log.setLevel(level)

    @property
    def debug(self) -> bool:
        return self._DEBUG

    @debug.setter
    def debug(self, value: bool) -> None:
        self._TESTING = False
        self._DEBUG = value

    @property
    def testing(self) -> bool:
        return self._TESTING

    @testing.setter
    def testing(self, value: bool) -> None:
        self._DEBUG = False
        self._TESTING = value

    @staticmethod
    def base_dir() -> str:
        return Settings._BASE_DIR

    @property
    def app_name(self) -> str:
        return self._APP_NAME

    @property
    def user_toml_name(self):
        return self.__user_toml

    @user_toml_name.setter
    def user_toml_name(self, name):
        self.__user_toml = name

    @property
    def primary_developer(self) -> str:
        return self._DEVELOPERS[0]

    def contributors(self, array: bool=False) -> str | tuple:
        result = None

        if array:
            result = self._DEVELOPERS
        else:
            result = ''.join([s+'\n' for s in self._DEVELOPERS]).strip()

        return result

    @property
    def logger_name(self) -> str:
        return self._LOGGER_NAME

    @property
    def logfile_name(self) -> str:
        return self._LOGFILE_NAME

    @property
    def data_file_name(self) -> str:
        return self._DATA_FILE

    @property
    def panel_factory_name(self) -> str:
        return self._PANEL_FACTORY_DIR

    @property
    def data_dir(self) -> str:
        if self.debug:
            path = self._debug_data_dir
        elif self.testing:
            path = self._testing_data_dir
        else:
            path = self.user_data_dir

        return path

    @property
    def user_data_fullpath(self) -> str:
        path = os.path.join(self.data_dir, self.data_file_name)
        assert 'data' in path or '.local' in path, (
            f"user_data_fullpath: {path}")
        return path

    @property
    def user_config_fullpath(self) -> str:
        if self.debug:
            path = os.path.join(self._debug_data_dir, self.user_toml_name)
        elif self.testing:
            path = os.path.join(self._testing_data_dir, self.user_toml_name)
        else:
            path = os.path.join(self.user_config_dir, self.user_toml_name)

        assert 'data' in path or '.config' in path, (
            f"user_config_fullpath: {path}")
        return path

    @property
    def user_app_config_fullpath(self) -> str:
        if self.debug:
            path = os.path.join(self._debug_data_dir, self.__app_toml)
        elif self.testing:
            path = os.path.join(self._testing_data_dir, self.__app_toml)
        else:
            path = os.path.join(self.user_config_dir, self.__app_toml)

        assert 'data' in path or '.config' in path, (
            f"user_app_config_fullpath: {path}")
        return path

    @property
    def user_log_fullpath(self) -> str:  # pragma: no cover
        if self.debug:
            path = os.path.join(self._debug_log_dir, self.logfile_name)
        else:
            path = os.path.join(self.user_log_dir, self.logfile_name)

        assert 'data' in path or '.cache' in path, (
            f"user_log_fullpath: {path}")
        return path

    @property
    def cached_factory_dir(self) -> str:
        if self.debug:
            path = os.path.join(self._debug_data_dir, self.panel_factory_name)
        elif self.testing:
            path = os.path.join(self._testing_data_dir,
                                self.panel_factory_name)
        else:
            path = os.path.join(self.user_cache_dir, self.panel_factory_name)

        assert 'data' in path or '.cache' in path, (
            f"cached_factory_dir: {path}")
        return path

    @property
    def local_config_fullpath(self) -> str:
        head, tail = os.path.split(self.local_toml)

        if tail == self._CONFIG_FILES['local'][self.__config_type]:
            path = os.path.join(self._LOCAL_CONFIG, self.local_toml)
        else:  # pragma: no cover
            path = self.local_toml

        return path

    @property
    def config_type(self) -> str:
        """
        The type of config file. There are only two, either 'bahai' or
        'generic'.
        """
        return self.__config_type


class BaseSystemData(Settings):
    """
    This base class writes and reads config files and is used
    in all the types of config sub-classes.
    """
    SYS_FILES = {'data': None, 'panel_config': None, 'app_config': None}
    CHG_FILES = {}
    # Error conditions
    ERR_FILE_NOT_FOUND = 1    # Cannot find file
    ERR_TOML_ERROR = 2        # TOML error, maybe corrupted
    ERR_ZERO_LENGTH_FILE = 3  # Zero length file
    ERR_UNKNOWN_ERROR = 4     # Could be PermissionError, IOError, OSError
    ERR_MESSAGES = {
        ERR_FILE_NOT_FOUND: "File '{}' not found.",
        ERR_TOML_ERROR: "Cannot parse file '{}' may be corrupted.",
        ERR_ZERO_LENGTH_FILE: "Cannot parse zero length file '{}'.",
        ERR_UNKNOWN_ERROR: "Critical unknown error."
        }
    _VERSION = (2, 0, 0)  # TOML config version currently being used.

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.__err_msg = None
        self.__error = None

    @property
    def panel_config(self) -> tk.TOMLDocument | None:
        """
        Get the entire TOML doc for the panels.

        :returns: The TOML document.
        :rtype: tk.TOMLDocument or None
        """
        return self.SYS_FILES.get('panel_config')

    @panel_config.setter
    def panel_config(self, value) -> None:
        """
        Set the entire TOML doc for the panels.

        :param tk.TOMLDocument value: The TOML doc.
        """
        self.SYS_FILES['panel_config'] = value

    def get_panel_chg_config(self, panel_name: str) -> dict:
        """
        Get the change data for the given panel name.

        :param str panel_name: The panel name.
        :returns: The data from the TOML change file.
        :rtype: dict
        """
        return self.CHG_FILES.get(panel_name, {})

    def set_panel_chg_config(self, panel_name: str, doc: dict) -> None:
        """
        Set the change data for a given panel name.

        :param str panel_name: The panel name.
        """
        self.CHG_FILES[panel_name] = doc

    @property
    def app_config(self):
        return self.SYS_FILES.get('app_config')

    @app_config.setter
    def app_config(self, value):
        self.SYS_FILES['app_config'] = value

    def parse_toml(self, filepath: str) -> tk.TOMLDocument | int:
        """
        Open and read the specified TOML file.

        :param str filepath: The file to open and read.
        :returns: TOML doc if no error or a tuple (errmsg, errcode) if
                  an error.
        :rtype: tk.TOMLDocument or int
        """
        error = doc = None

        try:
            with open(filepath, 'r') as f:
                raw_doc = f.read()
        except FileNotFoundError as e:
            msg = self.ERR_MESSAGES[self.ERR_FILE_NOT_FOUND].format(filepath)
            self._log.error(msg[:-1] + ", %s", e)
            error = self.ERR_FILE_NOT_FOUND
        else:
            if raw_doc != "":
                try:
                    doc = tk.parse(raw_doc)
                except tk.exceptions.TOMLKitError as e:
                    msg = self.ERR_MESSAGES[
                        self.ERR_TOML_ERROR].format(filepath)
                    self._log.error(msg[:-1] + ", %s", e)
                    error = self.ERR_TOML_ERROR
            else:
                msg = self.ERR_MESSAGES[
                    self.ERR_ZERO_LENGTH_FILE].format(filepath)
                self._log.error(msg)
                error = self.ERR_ZERO_LENGTH_FILE

        return error if error else doc

    def read_toml_file(self, filepath: str) -> dict:
        """
        Open and read the local panel file.

        :param str filepath: The full path to the file that will be parsed.
        """
        doc = self.parse_toml(filepath)

        if isinstance(doc, int):  # Has an error
            self.error = doc  # If an error then doc is an error code.
            doc = None
        else:
            self.error = None

        return doc

    @property
    def err_msg(self) -> str:
        return self.__err_msg

    @err_msg.setter
    def err_msg(self, msg: str) -> None:
        self.__err_msg = msg

    @property
    def error(self) -> int:
        return self.__error

    @error.setter
    def error(self, err: int) -> None:
        self.__error = err


class TomlMetaData(BaseSystemData):
    """
    Get the META data from the TOML panel config file.
    """

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)

    @property
    def toml_version(self) -> str:
        version = self.panel_config.get('meta', {}).get('version').split('.')

        if len(version) != 3:  # pragma: no cover
            raise ValueError(f"Invalid TOML config version number, {version}.")
        else:
            rn = int(version[0])
            vn = int(version[1])
            pn = int(version[2])

        return rn, vn, pn

    @property
    def title(self) -> str:
        return self.panel_config.get('meta', {}).get('title')

    @property
    def panels(self) -> list:
        """
        Returns a list of lists. Each sub-list containes four values. The
        1st is a text representation of the panel, the 2nd is the internal
        panel name, the 3rd is a boolean indicating if the panel fields are
        editable, and the 4th is number of the row that lower numbers cannot
        be moved above and higher numbers cannot be moved below. If the last
        number is 0 then that panel cannot be modified.

        .. note::

           Name,  Internal Name, Editable, Move Boundry
           ex. [['Organization Info', 'organization', False, 0],
                ['Budget', 'budget', True, 8], ...]
        """
        return self.panel_config.get('meta', {}).get('panels')

    @property
    def locale_prefix(self) -> dict:
        return self.panel_config.get('meta', {}).get('locale_prefix')

    @property
    def font_16_bold(self) -> list:
        return self.panel_config.get('meta', {}).get('font_16_bold')

    @property
    def font_14_bold(self) -> list:
        return self.panel_config.get('meta', {}).get('font_14_bold')

    @property
    def font_12_normal(self) -> list:
        return self.panel_config.get('meta', {}).get('font_12_normal')

    @property
    def font_12_bold(self) -> list:
        return self.panel_config.get('meta', {}).get('font_12_bold')

    @property
    def font_10_normal(self) -> list:
        return self.panel_config.get('meta', {}).get('font_10_normal')

    @property
    def font_10_bold(self) -> list:
        return self.panel_config.get('meta', {}).get('font_10_bold')

    def get_font(self, font_type):
        try:
            return getattr(self, font_type)
        except AttributeError as e:
            self._log.error("Invalid font_type, found '%s', %s", font_type, e)

    @property
    def data_entry_title_data(self):
        return self.panel_config.get('meta', {}).get('data_entry_titles')

    @property
    def data_entry_labels(self):
        return self.panel_config.get('meta', {}).get('data_entry_labels')


class TomlPanelConfig(BaseSystemData):
    """
    Read and write the TOML panel config files.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._backup_file = f"{self.user_config_fullpath}.bak"

    @property
    def _has_user_config(self) -> bool:
        """
        Check if the user panel config exists.

        :returns: True if file exists and False if it does not exist.
        :rtype: bool
        """
        if not (has := os.path.exists(self.user_config_fullpath)):
            msg = "The path '%s' does not exist, file will be copied."
            self._log.info(msg, self.user_config_fullpath)
            self.err_msg = msg

        return has

    @property
    def _has_local_config(self) -> bool:
        """
        Check if the local panel config exists. This is a fatal and
        critical error if it does not exist.

        :returns: True if file exists and False if it does not exist.
        :rtype: bool
        """
        if not (has := os.path.exists(self.local_config_fullpath)):
            msg = "The path '%s' does not exist, exiting application."
            self._log.critical(msg, self.local_config_fullpath)
            self.err_msg = msg

        return has

    def initializing_config(self) -> None:
        """
        Initialize the config files.
        """
        if not self._has_user_config or self.debug:
            if self._has_local_config:
                self._copy_file(self.local_config_fullpath,
                                self.user_config_fullpath)
                self._copy_file(self.local_config_fullpath, self._backup_file)
            else:  # pragma: no cover
                msg = ("The original config file could not be found, "
                       "you may need to contact the developer.")
                self._log.critical(msg)

    def recover_config(self) -> None:
        """
        Try to recover from damaged or missing config files.
        """
        if self.error:
            self._log.warning("Error: %s is corrupted, using the backup file.",
                              self.user_config_fullpath)
            # First, try to copy the backup file to the user file.
            self._copy_file(self._backup_file, self.user_config_fullpath)

            if not self._validate():
                if self.error:
                    self.err_msg = self.ERR_MESSAGES[self.error].format(
                        self.user_config_fullpath)

                # Second, try to copy the local file to the user file.
                # We need to remove any corrupted file fist.
                try:
                    os.remove(self.user_config_fullpath)
                except FileNotFoundError:  # This is a normal situation.
                    pass
                except Exception as e:  # pragma: no cover
                    self.error = self.ERR_UNKNOWN_ERROR
                    self._log.warning(
                        "Error: %s could not remove the user file, %s",
                        self.user_config_fullpath, e)

                self.initializing_config()

    @property
    def is_valid(self) -> bool:
        return self._validate()

    def _validate(self) -> bool:
        """
        Read the TOML file and determine if it is valid. This method will
        also try to read and change files and merge the results into the
        original file.

        :returns: `True` if the file is valid and `False` if it is invalid.
        :rtype: bool
        """
        def handle_error(path, ret):
            if self.error:
                self.err_msg = self.ERR_MESSAGES[self.error].format(fullpath)
                ret = False

            return ret

        ret = True
        fullpath = self.user_config_fullpath
        config = self.read_toml_file(fullpath)
        ret = handle_error(fullpath, ret)

        if ret:
            panels = config.get('meta', {}).get('panels')

            # Merge change file data into the original TOML data.
            for text_name, panel_name, can_mod, move_boundry in panels:
                if can_mod:
                    orig_data = config[panel_name]['widgets']
                    doc = self.find_change_file(panel_name)
                    self.set_panel_chg_config(panel_name, copy.deepcopy(doc))

                    if doc and (chg_data := doc.get(panel_name)):
                        ret = handle_error(fullpath, ret)

                        if ret:
                            for widget, value in chg_data['widgets'].items():
                                orig_data[widget] = value

        self.panel_config = config
        return ret

    def _copy_file(self, fname0: str, fname1: str) -> None:
        """
        Copy the TOML config files.

        :param str fname0: File name that is to be copied.
        :param str fname1: File name to copy to.
        """
        try:
            shutil.copy2(fname0, fname1)
        except FileNotFoundError as e:
            self._log.error("Could not copy file %s to %s, %s",
                            fname0, fname1, e)
            self.error = self.ERR_FILE_NOT_FOUND
        except Exception as e:  # pragma: no cover
            self._log.error("Could not copy file %s to %s, %s",
                            fname0, fname1, e)
            self.error = self.ERR_UNKNOWN_ERROR

    def find_change_file(self, panel_name: str) -> dict:
        """
        Return the data from the change file.

        :param str panel_name: The panel name used in the change file name.
        :returns: The data from the change file.
        :rtype: dict
        """
        filename = f"{panel_name}_{self.config_type}.toml"
        fullpath = os.path.join(self.data_dir, filename)
        return self.read_toml_file(fullpath)


class TomlAppConfig(BaseSystemData):
    """
    Read and write the TOML app config file.
    """
    _FILE_LIST = ('user_app_config_fullpath',)
    _DEFAULT_SCREEN_SIZE = (645, 850)
    BASE_WIDTH = 1920
    BASE_HEIGHT = 1080
    MIN_SCALE = 0.8
    MAX_SCALE = 1.5

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._scale: int
        self.scaled_screen_size: tuple

    @property
    def _has_app_user_config(self) -> bool:
        """
        Check if the user app config exists.

        :returns: True if file exists and False if it does not exist.
        :rtype: bool
        """
        if not (has := os.path.exists(self.user_app_config_fullpath)):
            msg = "The path '%s' does not exist, file will be created."
            self._log.info(msg, self.user_app_config_fullpath)
            self.err_msg = msg

        return has

    @property
    def scale_factor(self) -> float:
        return self._scale

    def initializing_config(self, width: int, height: int) -> None:
        """
        Initialize the config files.

        My 30" monitor 2560x1396 (2560x1440)
        """
        scale_x = width / self.BASE_WIDTH
        scale_y = height / self.BASE_HEIGHT
        scale = (scale_x * scale_y) ** 0.5
        scale = scale ** 0.3
        self._scale = max(self.MIN_SCALE, min(scale, self.MAX_SCALE))
        a_w, a_h = self._DEFAULT_SCREEN_SIZE
        self.scaled_screen_size = (int(round(a_w * self._scale)),
                                   int(round(a_h * self._scale)))

        if (config := self.app_config) is not None:
            f_scale = config.get('app-size', {}).get('scale-factor')
        else:
            f_scale = 0

        if not self._has_app_user_config or f_scale != self._scale:
            self._create_app_config()

    def recover_config(self) -> None:
        """
        Try to recover from damaged or missing config files.
        """
        if self.error:
            fullpath = self.user_app_config_fullpath
            self.err_msg = self.ERR_MESSAGES[self.error].format(fullpath)
            self._log.warning("Error: %s is corrupted, recreating file.",
                              fullpath)
            self._create_app_config()

    @property
    def is_valid(self) -> bool:
        """
        Test the app config file that it can be parsed and that it exists.
        This property always returns True.

        :returns: A `True` or `False` depending on the validity of the
                  toml file.
        :rtype: bool
        """
        return self._validate()

    def _validate(self) -> bool:
        """
        Read the TOML file and determine if it is valid.

        :returns: `True` if the file is valid and `False` if it is invalid.
        :rtype: bool
        """
        ret = True
        fullpath = self.user_app_config_fullpath
        self.app_config = self.read_toml_file(fullpath)

        if self.error:
            self.err_msg = self.ERR_MESSAGES[self.error].format(fullpath)
            ret = False

        return ret

    def _create_app_config(self) -> None:
        doc = tk.document()
        # Create header
        doc.add(tk.comment(""))
        doc.add(tk.comment("Noncommercial Accounting System config file."))
        doc.add(tk.comment(""))
        doc.add(tk.comment(f"Date Created: {datetime.now()}"))
        doc.add(tk.comment(""))
        doc.add(tk.nl())
        # Create app size
        app_size = tk.table()
        app_size.add('default', self.scaled_screen_size)
        app_size.add('size', self.scaled_screen_size)
        app_size.add('scale-factor', self.scale_factor)
        doc.add('app-size', app_size)
        # Create filename
        app_config = tk.table()
        app_config.add('config-filename', self.get_filename())
        doc.add('app-config', app_config)
        self._write_file(tk.dumps(doc))

    def get_filename(self) -> str:
        """
        """
        db = StoreObjects().get_object('Database')
        location = ''
        filename = self.user_toml_name

        if db:
            for row in db.cache.get(db._T_DATA, r_type='organization'):
                if row[1] == 'location_city_name':
                    location = make_name(row[2])
                    filename = f"{location}.toml"
                    break

        self.user_toml_name = filename
        return filename

    def get_value(self, table: str, key: str) -> None:
        doc = self.app_config
        assert doc, f"The {doc=} must be a valid toml document."
        item_table = doc.get(table)
        have_keys = False

        if item_table:
            item_key = item_table.get(key)

            if item_key:
                have_keys = True
                return doc[table][key]

        msg = (f"Could not find the table '{table}' or key: '{key}' in "
               f"{self.user_app_config_fullpath}.")
        self._log.error(msg)
        assert have_keys, msg

    def update_app_config(self, table: str, key: str, value) -> None:
        doc = self.app_config
        item_table = doc.get(table)

        if item_table:
            item_key = item_table.get(key)

            if item_key:
                doc[table][key] = value
            else:
                item_table.add(key, value)
        else:
            item_table = tk.table()
            item_table.add(key, value)
            doc.add(table, item_table)

        self._write_file(tk.dumps(doc))

    def _write_file(self, data) -> None:
        try:
            with open(self.user_app_config_fullpath, 'w') as f:
                f.write(data)
        except (OSError, PermissionError) as e:
            msg = (f"Could not create the {self.user_app_config_fullpath} "
                   f"file, {str(e)}")
            self._log.critical(msg)
            raise e


class TomlCreatePanel(BaseSystemData):
    """
    Create an updated panel Toml file.
    """
    _KEY_NUM = re.compile(r"^.*_(?P<count>\d+)$")
    _LAST_CHANGED = None
    __panel = None
    __changes = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.panel_name = None

    @property
    def last_changed(self) -> tuple | None:
        return self._LAST_CHANGED

    @last_changed.setter
    def last_changed(self, change: tuple) -> None:
        self._LAST_CHANGED = change

    @property
    def current_panel(self):
        """
        Returns the Toml doc of the current panel.
        """
        return self.__panel

    @current_panel.setter
    def current_panel(self, current) -> tk.TOMLDocument:
        """
        Make a copy of the Toml doc for the current panel.

        :param tk.TOMLDocument current: The current panel's Toml doc.
        """
        self.__panel = current

    @property
    def changes(self) -> dict:
        """
        Return the changes in the current panel.
        """
        return self.__changes

    @changes.setter
    def changes(self, changes: dict) -> None:
        self.__changes = changes

    @property
    def panel_meta_data(self):
        return self.panel_config.get('meta', {}).get('panels')

    @property
    def all_field_names(self):
        """
        Get all field names.
        """
        assert self.current_panel, (
            "There is no panel that is currently being worked on.")
        names = []

        for item in self.current_panel.values():
            list_ = find_dict(item).get('args', [])

            if len(list_) >= 3 and list_[2] != '':
                names.append(list_[2])

        return names

    @property
    def field_names(self) -> list:
        """
        A list of field names not including title names.
        """
        return [name for name in self.all_field_names
                if name and name.endswith(':')]

    @property
    def field_names_by_category(self) -> dict:
        """
        Get the field names by the category.

        :returns: Field names by the category.
        :rtype: dict
        """
        items = {}
        last_name = 'no-cat'

        for name in self.all_field_names:
            if name and not name.endswith(':'):
                last_name = name
                items.setdefault(last_name, [])
            elif name:
                names = items.setdefault(last_name, [])
                names.append(name)

        return items

    def category_titles(self, search: str='expenses') -> list:
        fields = []
        has_cat = False

        for key in self.field_names_by_category.keys():
            field = make_name(key)

            if search == field:
                has_cat = True

            if has_cat and not field.endswith(':') and field != search:
                fields.append(field)

        return fields

    def _has_change_file(self, fullpath: str) -> bool:
        """
        Check if a panel change config TOML file exists.

        :returns: True if file exists and False if it does not exist.
        :rtype: bool
        """
        if not (has := os.path.exists(fullpath)):
            msg = ("The path '%s' does not exist, if no panel changes have "
                   "been made this would be normal.")
            self._log.warning(msg, fullpath)
            self.err_msg = msg

        return has

    def initialize_changes(self, panel_name: str, current: dict) -> None:
        """
        Initialize the changes made to a panel.

        :param str panel_name: The name of the panel being changed.
        :param dict current: The current panel data.
        """
        self.panel_name = panel_name
        filename = f"{panel_name}_{self.config_type}.toml"
        fullpath = os.path.join(self.data_dir, filename)

        if self._has_change_file(fullpath):
            self.changes = self.read_toml_file(fullpath)
        else:
            self.changes = {panel_name: {'widgets': {}}}

        self.current_panel = current

    def add_widgets(self, label: str, key_num: int=None) -> None:
        """
        Add the named StaticText and its companion the TextCtrl to the end
        of the current panel's section in the Toml file. If `key_num` is
        provided the `key_num is the x coordinate and 0 will be the y
        continent.

        :param str label: The value label of the StaticText widget.
        :param int key_num: The key number to use.
        """
        assert self.current_panel, "Programming error: Current panel not set."

        if key_num is None:
            key_num = self._next_widget_num

        key = self._make_key(key_num)
        wdgt_tbl = self.changes[self.panel_name].setdefault('widgets', {})
        wdgt_tbl[key] = [
            'StaticText', 'w_fg_color_1',
            {'args': ['self', 'ID_ANY', label],
             'min': [-1, -1],
             'add': [0, 'ALIGN_BOTTOM | LEFT | RIGHT | TOP', 6],
             'pos': [0],
             'span': [1, 1],
             'added': True}]
        key = self._make_key(key_num + 1)
        wdgt_tbl[key] = [
            'TextCtrl', 'w_bg_color_1', 'w_fg_color_1',
            {'args': ['self', 'ID_ANY', ''], 'style': 'TE_RIGHT',
             'min': [-1, -1],
             'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT | TOP', 6],
             'pos': [1],
             'span': [1, 1],
             'financial': True,
             'mandatory': False,
             'added': True}]
        self.last_changed = (label, key_num, 'add')

    def hide_widget(self, label: str, *, undo: bool=False) -> None:
        """
        Hide the StaticText with the provided label and its companion
        the TextCtrl in the TOML doc.

        :param str label: The label of the StaticText widget.
        :param bool undo: If `False` (default) hide the widgets, else `True`
                          unhide the widgets.
        """
        key0, items = self._find_label_in_panel(label)
        wdgt_tbl = self.changes[self.panel_name].setdefault('widgets', {})

        if key0 and items:
            # Update the StaticText
            values = copy.deepcopy(items)
            inner = find_dict(values)
            inner['hidden'] = False if undo else True
            wdgt_tbl[key0] = values
            # Update the CtrlText
            key_num = self._find_key_num(key0)
            key1 = self._make_key(key_num + 1)
            items = self.current_panel[key1]
            values = copy.deepcopy(items)
            inner = find_dict(values)
            inner['hidden'] = False if undo else True

            if len(inner['pos']) > 1:
                inner['pos'] = [inner['pos'][1]]
                self._log.warning("The 'pos' key for '%s' still has a "
                                  "vertical parameter.", label)

            wdgt_tbl[key1] = values
            self.last_changed = (label, 'hide')

    def rename_label(self, old_label: str, new_label: str) -> None:
        """
        Rename the field in the TOML doc.

        :param str old_label: The field to rename.
        :param str new_label: The new label for the field.
        """
        def check_pos(inner, old_label):
            if len(inner['pos']) > 1:
                inner['pos'] = [inner['pos'][1]]
                self._log.warning("The 'pos' key for '%s' still has a "
                                  "vertical parameter.", old_label)

        key, items = self._find_label_in_panel(old_label)
        wdgt_tbl = self.changes[self.panel_name].setdefault('widgets', {})

        if key and items:
            values = copy.deepcopy(items)
            inner = find_dict(values)
            inner['old_label'] = old_label

            # We never change the original label after the 1st time.
            if inner.get('orig_label') is None:
                inner['orig_label'] = old_label

            inner['args'][2] = new_label
            check_pos(inner, old_label)
            wdgt_tbl[key] = values
            self.last_changed = (old_label, new_label, 'rename')

    def undo_change(self) -> None:
        """
        Undo last changed field.
        """
        if self.last_changed:
            type_ = self.last_changed[-1]
            wdgt_tbl = self.changes[self.panel_name].setdefault('widgets', {})

            if type_ == 'add':
                label, key_num = self.last_changed[:2]
                key = self._make_key(key_num)
                wdgt_tbl.pop(key)
                wdgt_tbl.pop(self._make_key(key_num + 1))
                self.last_changed = None
            elif type_ == 'hide':
                self.hide_widget(self.last_changed[0], undo=True)
                self.last_changed = None
            elif type_ == 'rename':
                old_name, new_name = self.last_changed[:2]
                self.rename_label(new_name, old_name)
                self.last_changed = None

    def save_updated_panel(self, panel_name: str) -> None:
        """
        Save the updated panel data.

        :param str panel_name: The lower case panel name.

        Example data:
        {'budget': {'widgets': {
           'widget_04': ['StaticText', 'w_fg_color_1',
            {'args': ['self', 'ID_ANY',
             'Online Contribution Service Holdings:'],
             'min': [-1, -1],
             'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT', 6],
             'pos': [0], 'span': [1, 1], 'hidable': False}],
           'widget_28': ['StaticText', 'w_fg_color_1',
            {'args': ['self', 'ID_ANY',
             "Bahá'í Chair for World Peace - Reserved Fund:"],
             'min': [-1, -1],
             'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT', 6],
             'pos': [0], 'span': [1, 1], 'hidden': True}],
           'widget_29': ['TextCtrl', 'w_bg_color_1', 'w_fg_color_1',
            {'args': ['self', 'ID_ANY', ''], 'style': 'TE_RIGHT',
             'min': [-1, 26],
             'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT | TOP', 6],
             'pos': [1], 'span': [1, 1], 'financial': True, 'mandatory': False,
             'hidden': True}]}}}
        """
        def dict_to_toml(doc, data):
            def convert_value(value):
                if isinstance(value, dict):
                    result = tk.inline_table()

                    for key, item in value.items():
                        result[key] = convert_value(item)

                    return result

                if isinstance(value, list):
                    result = tk.array()

                    for item in value:
                        result.append(convert_value(item))

                    return result

                return value

            def add_tables(parent, values):
                for key, value in values.items():
                    key = str(key)

                    if isinstance(value, dict):
                        child = tk.table()
                        parent.add(key, child)
                        add_tables(child, value)
                    else:
                        parent.add(key, convert_value(value))

            add_tables(doc, data)

        # Example: budget_bahai.toml
        filename = f"{panel_name}_{self.config_type}.toml"
        fullpath = os.path.join(self.data_dir, filename)
        doc = tk.document()
        doc.add(tk.comment("-*- coding: utf-8 -*-"))
        doc.add(tk.comment(""))
        doc.add(tk.comment(fullpath))
        doc.add(tk.comment(""))
        version = '.'.join(str(c) for c in self._VERSION)
        doc.add(tk.comment(f"Version {version}"))
        doc.add(tk.comment(""))
        doc.add(tk.comment("This file provides updated definitions "
                           f"to the {panel_name.capitalize()} panel."))
        doc.add(tk.comment(""))
        doc.add(tk.comment(f"Date Created: {datetime.now()}"))
        doc.add(tk.comment(""))
        doc.add(tk.comment("TOML field definitions: "
                           "https://toml.io/en/v1.0.0"))
        doc.add(tk.comment(""))
        doc.add(tk.comment("Noncommercial Bookkeeper META data"))
        doc.add(tk.comment("=================================="))
        doc.add(tk.comment(""))
        doc.add(tk.nl())

        if self.changes:
            dict_to_toml(doc, self.changes)
            Path(fullpath).write_text(doc.as_string(), encoding='utf-8')
        else:
            try:
                os.remove(fullpath)
            except Exception:
                pass

        self.current_panel = None
        self.changes = None

    def cancel_updated_panel(self):
        """
        Cancel the update by setting the current panel to None.
        """
        self.current_panel = None
        self.changes = None

    def _find_label_in_panel(self, label: str) -> tuple:
        """
        With the widget label return the key and the data.

        :param str label: The widget label.
        :returns: The widget name (key) and data.
        :rtype: tuple
        """
        w_key = data = None

        for key, item in self.current_panel.items():
            inner_tbl = find_dict(item)
            list_ = inner_tbl.get('args', [])

            if label in list_:
                w_key = key
                data = item
                break

        return w_key, data

    @property
    def _next_widget_num(self) -> int:
        """
        Get the next widget key to be used when adding a new widget.

        :returns: The next widget number.
        :rtype: int
        """
        widget = [item for item in self.current_panel.keys()
                  if item.startswith('widget')][-1]
        return self._find_key_num(widget) + 1

    def _find_key_num(self, key: int) -> int:
        """
        With the widget name (key) find the widget number (key_num).

        :param int key: The widget name. eg widget_01
        :returns: The number attached to the widget name. eg. For widget_01
                  the value of 1 is returned.
        :rtype: int
        """
        sre = self._KEY_NUM.search(key)
        assert sre is not None, f"The key '{key}' was an invalid."
        return int(sre.group('count'))

    def _make_key(self, key_num):
        return f"widget_{key_num:>02}"
