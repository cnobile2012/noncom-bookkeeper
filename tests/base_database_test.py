# -*- coding: utf-8 -*-
#
# tests/base_database_test.py
#
__docformat__ = "restructuredtext en"

import re
import unittest
import aiosqlite
import wx
import badidatetime

from src.bahai_database import Database
from src.utilities import StoreObjects

from . import patchers
from .sample_data import TEST_DATA
from .fixtures import FakeMainFrame, Options

__all__ = ('BaseAsyncTests', 'BaseTests')


class BaseTests:
    _RE_FIRST_LINE = r'^.*{}.*$'

    def read_text_file(self, fullpath: str) -> str:
        try:
            with open(fullpath) as f:
                ret = f.read()
        except FileNotFoundError:
            ret = ''

        return ret

    def _find_text_span(self, data_str: str, start: str, num_lines: int):
        """
        Finds text in a file. i.e. log files, but could be any file.

        :param str data_str: A string of the file contents.
        :param str start: A starting string, usually put in by the test.
        :param int num_lines: The number of line in `data_str` to include in
                              the sample. This includes the start string.
        :returns: A list of lines from the target file.
        :rtype: list
        """
        out = []
        first_line = self._RE_FIRST_LINE.format(re.escape(start))
        sre = re.search(first_line, data_str, re.MULTILINE)

        if sre:
            file_list = [line for line in data_str.split('\n')]
            count = 0

            for line in file_list:
                if count > 0 and count < num_lines:
                    out.append(line)
                    count += 1

                if sre.group() in line:
                    count += 1
                    out.append(line)

        return out

    def find_text(self, data_str: str, start: str, num_lines: int, text: str
                  ) -> str:
        """
        Finds the line in the file that contains the queried text or
        returns an empty string.

        :param str data_str: A string of the file contents.
        :param str start: A starting string, usually put in by the test.
        :param int num_lines: The number of line in `data_str` to include in
                              the sample. This includes the start string.
        :param str text: The text that is being queried.
        :returns: The line in the file that contains the queried text.
        :rtype: str
        """
        line = ""

        for line in self._find_text_span(data_str, start, num_lines):
            if text in line:
                break

        return line if line else ""


class BaseAsyncTests(BaseTests, unittest.IsolatedAsyncioTestCase):
    """
    The base class for all test classes that will be running database access
    code.

    The one caveat is that self.bd = BaseDatabase() must be defined in the
    async def asyncSetUp(self): methods.
    """
    # Below are test data needed by some tests.
    _ORG_DATA = {'locality_prefix': 0, 'locale_name': 'New York',
                 'total_membership': '20', 'treasurer': 'Joe Schmo',
                 'start_of_fiscal_year': badidatetime.date(183, 3, 5),
                 'location_city_name': 'New York', 'iana_name': None,
                 'latitude': None, 'longitude': None}
    _ORG_EMPTY = {'locality_prefix': 0, 'locale_name': '',
                  'total_membership': '', 'treasurer': '',
                  'start_of_fiscal_year': None,
                  'location_city_name': '', 'iana_name': None,
                  'latitude': None, 'longitude': None}
    _BGT_DATA = {'cash_in_bank': '200000', 'ocs_holdings': '10000',
                 'total_outstanding_bills_previous_year': '000',
                 'total_membership_beginning_of_year': '20',
                 'budgeted_contributions': '200000'}
    _BGT_EMPTY = {'cash_in_bank': '', 'ocs_holdings': '',
                  'total_outstanding_bills_previous_year': '',
                  'total_membership_beginning_of_year': '',
                  'budgeted_contributions': ''}
    _MTH_DATA = {'month_index': '183-03 Jamál', 'participation': '2',
                 'outstanding_bills': '1000',
                 'end_of_month_cash_on_hand': '000',
                 'total_membership_this_month': '20',
                 'treasurer_this_month': 'Joe Schmo',
                 'locality_prefix_month': 0}
    _MTH_EMPTY = {'month_index': '', 'participation': '',
                  'outstanding_bills': '',
                  'end_of_month_cash_on_hand': '',
                  'total_membership_this_month': '',
                  'treasurer_this_month': '',
                  'locality_prefix_month': 0}
    _FY_DATA = {'fiscal_year_choice': 0, 'current_fiscal_year': False,
                'work_on_this_fiscal_year': False, 'audit_complete': False}
    _LDG_DATA = {
        'panel': {'transaction_id': '', 'date': None, 'memo': '',
                  'total_expenses': 0},
        'transaction': {'contribution': False, 'distribution': False,
                        'expense': False, 'other': False},
        'reference': {'ocs': False, 'check': False, 'receipt': False,
                      'deposit': False, 'number': ''},
        'bank': {'deposit': False, 'withdrawal': False, 'amount': '',
                 'balance': ''},
        'coh': {'replenishment': False, 'disbursement': False, 'amount': '',
                'balance': ''},
        'income': {'local_fund': False, 'contributed_expense': False,
                   'other': False, 'amount': '', 'balance': ''},
        'expenses': {'administration': '', 'education': '', 'proclamation': '',
                     'scolarships': '', 'teaching': '',
                     'national_baháí_fund': '',
                     'baháí_chair_for_world_peace_reserved_fund': '',
                     'persian_baháí_media_service_fund_payam_e_doost': '',
                     'house_of_worship_campus_reserves_fund': '',
                     'wilmette_institute_unrestricted_contribution': '',
                     'humanitarian_relief_fund_in_usa': '',
                     'us_baháí_archives_renovation_fund': '',
                     'baháí_election_convention_contributions': '',
                     'bosch_facilities_recovery_fund': '',
                     'institute_properties_resurve_fund': '',
                     'legal_defense_for_the_refugees_in_turkey': '',
                     'international_baháí_fund': '',
                     'baháí_development_fund': '',
                     'international_endowment_fund': '',
                     'continental_baháí_fund': '',
                     'national_house_of_worship_canada': '',
                     'shrine_of_abdul_bahá': '',
                     'humanitarian_relief_fund_world_center': '',
                     'persian_relief_fund_world_center': '',
                     'international_temples_fund': '',
                     'asian_continental_board': '',
                     'us_deputization_fund_international_pioneering': '',
                     'regional_baháí_council': '', 'deputization_fund': '',
                     'regional_facilities_fund': '',
                     'area_teaching_committee': ''}
        }
    _BGT_CHANGE_DATA = {
        'meta': {'panels': [['Budget', 'budget', True, 8]]},
        'budget': {
            'widgets': {
                'widget_15': ['StaticText', 'w_fg_color_1', {
                    'args': ['self', 'ID_ANY', 'Administration:'],
                    'min': [-1, -1],
                    'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT', 6],
                    'pos': [0], 'span': [1, 1], }],
                'widget_16': ['TextCtrl', 'w_bg_color_1', 'w_fg_color_1', {
                    'args': ['self', 'ID_ANY', ''], 'style': 'TE_RIGHT',
                    'min': [120, 26],
                    'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT | TOP',
                            6],
                    'pos': [1], 'span': [1, 1], 'financial': True,
                    'mandatory': False}],
                'widget_28': ['StaticText', 'w_fg_color_1', {
                    'args': ['self', 'ID_ANY',
                             "Bahá'í Chair for World Peace - Reserved Fund:"],
                    'min': [-1, -1],
                    'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT', 6],
                    'pos': [0], 'span': [1, 1], 'hidden': True}],
                'widget_29': ['TextCtrl', 'w_bg_color_1', 'w_fg_color_1', {
                    'args': ['self', 'ID_ANY', ''], 'style': 'TE_RIGHT',
                    'min': [-1, 26],
                    'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT | TOP',
                            6],
                    'pos': [1], 'span': [1, 1], 'financial': True,
                    'mandatory': False, 'hidden': True}],
                'widget_76': ['StaticText', 'w_fg_color_1', {
                    'args': ['self', 'ID_ANY', "Regional Facilities Fund:"],
                    'min': [-1, -1],
                    'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT', 6],
                    'pos': [0], 'span': [1, 1]}],
                'widget_77': ['TextCtrl', 'w_bg_color_1', 'w_fg_color_1', {
                    'args': ['self', 'ID_ANY', ''], 'style': 'TE_RIGHT',
                    'min': [120, 26],
                    'add': [0, 'ALIGN_CENTER_VERTICAL | LEFT | RIGHT | TOP',
                            6],
                    'pos': [1], 'span': [1, 1], 'financial': True,
                    'mandatory': False}]}}}

    def __init__(self, name, *args, **kwargs):
        super().__init__(name, *args, **kwargs)

    @classmethod
    def setUpClass(cls):
        patchers(cls)
        cls._db = Database()
        cls._db.set_local_coordinates(40.7127281, -74.0060152)  # New York
        StoreObjects().set_object(cls._db.__class__.__name__, cls._db)
        cls._db.testing = True
        cls._db.create_dirs()

        if not wx.GetApp():
            cls.app = wx.App(False)

        cls.frame = FakeMainFrame(options=Options())

    @classmethod
    def tearDownClass(cls):
        if wx.GetApp():
            wx.GetApp().Destroy()

    @property
    def db(self):
        return self._db

    async def insert_data(self):
        rowcount = 0
        ledger = {}

        for table, data in TEST_DATA.items():
            if table in (self.db._T_LEDGER_HEADER,
                         self.db._T_LEDGER_TRANSACTION,
                         self.db._T_LEDGER_REFERENCE,
                         self.db._T_LEDGER_BANK,
                         self.db._T_LEDGER_COH,
                         self.db._T_LEDGER_INCOME,
                         self.db._T_LEDGER_EXPENSE,
                         self.db._T_LEDGER_TRANS_HISTORY,
                         self.db._T_LEDGER_BALANCES,
                         ):
                ledger[table] = data
            else:
                rowcount += await self.insert_table(table, data)

        if ledger:
            rowcount += await self.insert_table('ledger_data', ledger)

        return rowcount

    async def insert_table(self, table_name: str, data: list) -> None:
        """
        Insert all date in a table.

        :param str table_name: The DB table to insert into.
        :param dict data: The data to insert.
        :returns: The insertion rowcount.
        :rtype: int
        """
        match table_name:
            case self.db._T_FISCAL_YEAR:
                rowcount = await self.db.insert_into_fiscal_year_table(data)
                data_len = len(data)
            case self.db._T_MONTH:
                rowcount = await self.db.insert_into_month_table(data)
                data_len = len(data)
            case self.db._T_FIELD_TYPE:
                rowcount = await self.db.insert_into_field_type_table(data)
                data_len = len(data)
            case self.db._T_DATA:
                rowcount = await self.db.insert_all_into_config_data_table(
                    data)
                data_len = len(data)
            case self.db._T_MONTHLY:
                rowcount = await self.db.insert_all_into_monthly_table(data)
                data_len = len(data)
            case 'ledger_data':
                rowcount = await self._insert_ledger(data)
                data_len = sum([len(v) for v in data.values()])
            case _:
                rowcount = 0
                data_len = 0

        assert data_len == rowcount, (
            f"Invalid inserted {rowcount}, should be {data_len} rows for "
            f"table {table_name}.")

        return rowcount

    async def truncate_all_tables(self):
        """
        Truncate all tables.
        """
        query0 = ("SELECT name FROM sqlite_master "
                  "WHERE type='table' AND name NOT LIKE 'sqlite_%';")
        query1 = ("SELECT name FROM sqlite_master "
                  "WHERE name = 'sqlite_sequence';")

        async with aiosqlite.connect(self.db.user_data_fullpath) as con:
            async with con.execute(query0) as cursor:
                for table in [row[0] for row in await cursor.fetchall()]:
                    await cursor.execute(f"DELETE FROM '{table}';")

                # Reset auto-increment counters if they exist.
                cursor = await con.execute(query1)

                if await cursor.fetchone():
                    await cursor.execute("DELETE FROM sqlite_sequence;")

                await con.commit()

    async def insert_fiscal_year(self) -> int:
        """
        Insert fiscal year data in the DB.
        """
        rowcount = 0

        if not self.db.cache.has_fiscal_cache_data:
            fy_data = {'data': TEST_DATA[self.db._T_FISCAL_YEAR]}
            rowcount = await self.db.cache.insert(self.db._T_FISCAL_YEAR,
                                                  fy_data)
            self.assertEqual(len(fy_data['data']), rowcount)

        return rowcount

    async def insert_field_data(self, data: dict) -> int:
        """
        Insert field data in the DB.
        """
        return await self.db.cache.insert(self.db._T_FIELD_TYPE,
                                          {'data': list(data)})

    async def insert_months(self) -> int:
        """
        Insert months data in the DB.
        """
        data = {'data': TEST_DATA[self.db._T_MONTH]}
        rowcount = await self.db.cache.insert(self.db._T_MONTH, data)
        self.assertEqual(len(data['data']), rowcount)
        return rowcount

    async def insert_monthly(self) -> int:
        """
        Insert monthly data in the DB.
        """
        data = {'year': self.db.cache.year,
                'data': TEST_DATA[self.db._T_MONTHLY]}
        rowcount = await self.db.insert_all_into_monthly_table(
            TEST_DATA[self.db._T_MONTHLY])
        await self.db.cache._load_monthly()
        self.assertEqual(len(data['data']), rowcount)
        return rowcount

    async def insert_ledger_requirements(self):
        """
        Insert all the requirements for the ledger.
        """
        await self.insert_fiscal_year()
        await self.insert_field_data(self._ORG_EMPTY)
        await self.insert_field_data(self._BGT_EMPTY)
        await self.insert_field_data(self._LDG_DATA['expenses'])
        await self.insert_months()
        await self.insert_monthly()
        await self.db.cache.load()

    async def _insert_ledger(self, data: dict) -> int:
        """
        Insert the ledger data.
        """
        async with aiosqlite.connect(
            self.db.user_data_fullpath,
            detect_types=self.db._DETECT_TYPES) as con:
            await con.execute("PRAGMA foreign_keys=ON")
            rowcount = 0

            try:
                await con.execute("BEGIN;")
                rowcount += await self._insert_transaction(
                    con, data[self.db._T_LEDGER_TRANSACTION])
                rowcount += await self._insert_reference(
                    con, data[self.db._T_LEDGER_REFERENCE])
                rowcount += await self._insert_header(
                    con, data[self.db._T_LEDGER_HEADER])
                rowcount += await self._insert_bank(
                    con, data[self.db._T_LEDGER_BANK])
                rowcount += await self._insert_coh(
                    con, data[self.db._T_LEDGER_COH])
                rowcount += await self._insert_income(
                    con, data[self.db._T_LEDGER_INCOME])
                rowcount += await self._insert_expenses(
                    con, data[self.db._T_LEDGER_EXPENSE])
                rowcount += await self._insert_history(
                    con, data[self.db._T_LEDGER_TRANS_HISTORY])
                rowcount += await self._insert_balances(
                    con, data[self.db._T_LEDGER_BALANCES])
                await con.commit()
                return rowcount
            except Exception as e:
                await con.rollback()
                self.db._log.exception("Error during ledger insert.")
                raise

        return rowcount

    async def _insert_transaction(self, con, data) -> int:
        """
        Insert the ledger_transaction data.
        """
        query = (f"INSERT INTO {self.db._T_LEDGER_TRANSACTION} "
                 "(pk, t_type) VALUES (?, ?);")

        cursor = await con.executemany(query, data)
        return cursor.rowcount

    async def _insert_reference(self, con, data) -> int:
        """
        Insert the ledger_reference data.
        """
        query = (f"INSERT INTO {self.db._T_LEDGER_REFERENCE} "
                 "(pk, r_type, number) VALUES (?, ?, ?);")
        cursor = await con.executemany(query, data)
        return cursor.rowcount

    async def _insert_header(self, con, data) -> int:
        """
        Insert the ledger_header data.
        """
        query = (f"INSERT INTO {self.db._T_LEDGER_HEADER} (pk, fy1fk, fy2fk, "
                 "ltfk, lrfk, trans_id, date, memo, purge, ctime) "
                 "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);")
        cursor = await con.executemany(query, data)
        return cursor.rowcount

    async def _insert_bank(self, con, data) -> int:
        """
        Insert the ledger_bank data.
        """
        query = (f"INSERT INTO {self.db._T_LEDGER_BANK} (lhfk, b_type, "
                 "amount) VALUES (?, ?, ?);")
        cursor = await con.executemany(query, data)
        return cursor.rowcount

    async def _insert_coh(self, con, data) -> int:
        """
        Insert the ledger_coh data.
        """
        query = (f"INSERT INTO {self.db._T_LEDGER_COH} (lhfk, c_type, "
                 "amount) VALUES (?, ?, ?);")
        cursor = await con.executemany(query, data)
        return cursor.rowcount

    async def _insert_income(self, con, data) -> int:
        """
        Insert the ledger_income data.
        """
        query = (f"INSERT INTO {self.db._T_LEDGER_INCOME} (lhfk, i_type, "
                 "amount) VALUES (?, ?, ?);")
        cursor = await con.executemany(query, data)
        return cursor.rowcount

    async def _insert_expenses(self, con, data) -> int:
        """
        Insert the ledger_expense data.
        """
        query = (f"INSERT INTO {self.db._T_LEDGER_EXPENSE} (lhfk, ftfk, "
                 "amount) VALUES (?, ?, ?);")
        cursor = await con.executemany(query, data)
        return cursor.rowcount

    async def _insert_history(self, con, data) -> int:
        """
        Insert the ledger_transaction_history data.
        """
        query = (f"INSERT INTO {self.db._T_LEDGER_TRANS_HISTORY} ("
                 "lhfk, fy1fk, history_id, trans_id, details, mtime) "
                 "VALUES (?, ?, ?, ?, ?, ?);")
        cursor = await con.executemany(query, data)
        return cursor.rowcount

    async def _insert_balances(self, con, data) -> int:
        """
        Insert the ledger_balances data.
        """
        query = (f"INSERT INTO {self.db._T_LEDGER_BALANCES} (fy1fk, a_type, "
                 "balance, mtime) VALUES (?, ?, ?, ?);")
        cursor = await con.executemany(query, data)
        return cursor.rowcount
