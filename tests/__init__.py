# Create loging object.

import os
import sys
import logging

from src.config import Settings

from unittest.mock import patch, PropertyMock

from .fixtures import FakeFrame, FakeWidget, FakeEvent, FakePanel

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

__all__ = ('FakeFrame', 'FakeWidget', 'FakeEvent', 'FakePanel', 'log',
           'check_flag', 'Settings', 'BaseSystemData', 'TomlMetaData',
           'TomlPanelConfig', 'TomlAppConfig', 'TomlCreatePanel', 'BASE_DIR')

LOGGER_NAME = 'testing'
LOGFILE_NAME = 'testing.log'
PATH = os.path.join(BASE_DIR, 'logs')


def setup_logging():
    # *** TODO *** Make the file a cache not on disk.
    from src import Logger

    log_path = os.path.abspath(os.path.join(BASE_DIR, 'logs'))

    if not os.path.exists(log_path):
        os.mkdir(log_path)

    full_path = os.path.abspath(os.path.join(log_path, LOGFILE_NAME))
    logger = Logger()
    logger.config(logger_name=LOGGER_NAME, file_path=full_path,
                  level=logging.DEBUG, initial_msg=False)
    return logging.getLogger(LOGGER_NAME)


log = setup_logging()  # Only used in test_config.py


def initial_log_message(message, *args, **kwargs):
    log.info(message, *args, **kwargs)


RUN_FLAG = {'TestBadiCalendarPopup': False,
            'TestBadiDateChangedEvent': False,
            'TestBadiDatePickerCtrl': False,
            'TestBaseDatabase': False,
            'TestBaseFunctions': False,
            'TestBaseGenerated': False,
            'TestBasePanel': False,
            'TestBaseSystemData': False,
            'TestCache': False,
            'Test_ClickPosition': False,
            'TestColorCheckBox': False,
            'TestConfirmationDialog': False,
            'TestCustomTextCtrl': False,
            'Test_CreateWidgets': False,
            'TestDatabase': False,
            'TestDataPreperation': False,
            'TestEventStaticText': False,
            'TestExceptions': False,
            'TestFieldEdit': False,
            'TestFiscalSettings': False,
            'TestFlatArrowButton': False,
            'TestFlatArrowClickEvent': False,
            'TestFunctions': False,
            'TestGridBagSizer': False,
            'TestLedgerDataEntry': False,
            'TestLedgerTransaction': False,
            'TestLogger': False,
            'TestMainFrame': False,
            'TestMutuallyExclusiveWidgets': False,
            'TestPanelFactory': False,
            'TestPaths': False,
            'TestPopulateCollect': False,
            'TestSearchDialog': False,
            'TestSettings': False,
            'TestSettingsBorg': False,
            'TestShortCuts': False,
            'TestTomlAppConfig': False,
            'TestTomlAppConfigAsync': False,
            'TestTomlCreatePanel': False,
            'TestTomlMetaData': False,
            'TestTomlPanelConfig': False,
            }


def check_flag(name):
    if not RUN_FLAG[name]:
        initial_log_message("Start logging for %s", name)
        RUN_FLAG[name] = True


def patchers(self):
    patches = {'_LOGGER_NAME': LOGGER_NAME, 'user_log_fullpath': PATH,
               '_LOGFILE_NAME': LOGFILE_NAME}

    for name, value in patches.items():
        patcher = patch.object(Settings, name, new_callable=PropertyMock)
        mock = patcher.start()
        mock.return_value = value
        self.addClassCleanup(patcher.stop)
