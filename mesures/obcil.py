# -*- coding: utf-8 -*-
from mesures.dates import *
from mesures.headers import OBCIL_HEADER as COLUMNS
from mesures.parsers.dummy_data import DummyCurve
from mesures.utils import check_line_terminator_param, to_csv_compat
import os
import pandas as pd


class OBCIL(object):
    def __init__(self, data, emissor=None, distribuidora=None, periode=None, compression='bz2', version=0):
        """
        :param data: list of dicts or absolute file_path
        :param emissor: str emissor REE code
        :param distribuidora: str distribuïdora REE code
        :param periode: str e.g. '202401'
        :param compression: 'bz2', 'gz'... OR False otherwise
        :param version: int
        """
        if isinstance(data, list):
            data = DummyCurve(data).curve_data
        self.columns = COLUMNS
        self.file = self.reader(data)
        self.generation_date = datetime.now()
        self.prefix = 'OBCIL'
        self.version = version
        self.emissor = emissor
        self.distribuidora = distribuidora
        self.default_compression = compression
        self.periode = periode

    def __len__(self):
        return len(self.file)

    @property
    def filename(self):
        filename = "{prefix}_{emissor}_{distribuidora}_{periode}_{timestamp}.{version}".format(
            prefix=self.prefix,
            emissor=self.emissor,
            distribuidora=self.distribuidora,
            periode=self.periode,
            timestamp=self.generation_date.strftime(SIMPLE_DATE_MASK),
            version=self.version
            )
        if self.default_compression:
            filename += '.{compression}'.format(compression=self.default_compression)

        return filename

    def reader(self, filepath):
        if isinstance(filepath, str):
            df = pd.read_csv(filepath, sep=';', names=self.columns)
        elif isinstance(filepath, list):
            df = pd.DataFrame(data=filepath)
        else:
            raise Exception("Filepath must be an str or a list")

        for col in ['comentari_emissor',
                    'ae_publicada', 'ae_proposada',
                    'r2_publicada', 'r3_proposada',
                    'r3_publicada', 'r3_proposada']:
            if col not in df.columns:
                df[col] = ''
            else:
                df[col] = df[col].replace(False, '')

        return df

    def writer(self):
        """
        OBCIL TMP file generattion
        :return: file path
        """
        # Check and change value version of file
        existing_files = os.listdir('/tmp')
        if existing_files:
            version_prefix = self.filename.split('.')[0]
            versions = [int(f.split('.')[1]) for f in existing_files if version_prefix in f]
            if versions:
                self.version = max(versions) + 1

        # Generate file path
        file_path = os.path.join('/tmp', self.filename)

        kwargs = {'sep': ';',
                  'header': False,
                  'columns': self.columns,
                  'index': False,
                  'float_format': '%.2f',
                  check_line_terminator_param(): ';\n',
                  'encoding': 'iso-8859-15',
                  }

        if self.default_compression:
            kwargs.update({'compression': self.default_compression})

        # Convert dict data to csv file and save it to the file path generated
        to_csv_compat(self.file, file_path, **kwargs)

        # Return location tmp file
        return file_path
