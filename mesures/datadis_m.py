# -*- coding: utf-8 -*-
from mesures.dates import *
from mesures.headers import DATADIS_M_HEADER as columns
from mesures.parsers.dummy_data import DummyKeys
from mesures.utils import check_line_terminator_param, to_csv_compat
import os
import pandas as pd
import numpy as np


class DATADIS_M(object):
    def __init__(self, data, distributor=None, compression='bz2', version=0):
        """
        :param data: list of dicts or absolute file_path
        :param distributor: str distributor REE code
        :param compression: 'bz2', 'gz'... OR False otherwise
        """
        data = DummyKeys(data).data
        self.columns = columns
        self.file = self.reader(data)
        self.generation_date = datetime.now()
        self.prefix = 'DATADIS_M'
        self.version = version
        self.default_compression = compression
        self.distributor = distributor

    def __repr__(self):
        return "{}: {}".format(self.prefix, self.filename)

    def __eq__(self, other):
        return self.file.equals(other.file)

    def __add__(self, other):
        return self.file.append(other.file)

    def __len__(self):
        return len(self.file)

    @property
    def filename(self):
        filename = '{prefix}_{distributor}_{measures_date}_{timestamp}.{version}'.format(
            prefix=self.prefix, distributor=self.distributor, measures_date=self.measures_date,
            timestamp=self.generation_date.strftime(SIMPLE_DATE_MASK), version=self.version
        )
        if self.default_compression:
            filename += '.{compression}'.format(compression=self.default_compression)

        return filename

    @property
    def zip_filename(self):
        return "{prefix}_{distributor}_{measures_date}_{timestamp}.{version}.zip".format(
            prefix=self.prefix, distributor=self.distributor, measures_date=self.measures_date,
            timestamp=self.generation_date.strftime(SIMPLE_DATE_MASK), version=self.version
        )

    @property
    def tipologias(self):
        return list(set(self.file['tipologia']))

    @property
    def sum_energia(self):
        return float(self.file['sum_energia'].sum())

    @property
    def n_contratos(self):
        return self.file['num_contratos'].sum()

    @property
    def sum_potencia(self):
        return float(self.file['sum_potencia'].sum())

    def reader(self, file_path):
        if isinstance(file_path, str):
            df = pd.read_csv(file_path, sep=';', names=self.columns)
        elif isinstance(file_path, list):
            df = pd.DataFrame(data=file_path)
        else:
            raise Exception("Filepath must be an str or a list")

        df = df[self.columns]

        year = df['anio'].min()
        month = df['mes'].min()

        self.measures_date = '{}{}'.format(year, str(month).zfill(2))

        return df

    def writer(self):
        """
        :return: file path of generated AUTOCONSUMO File
        """
        existing_files = os.listdir('/tmp')
        if existing_files:
            versions = [int(f.split('.')[1]) for f in existing_files if self.filename.split('.')[0] in f]
            if versions:
                self.version = max(versions) + 1

        file_path = os.path.join('/tmp', self.filename)
        kwargs = {'sep': ';',
                  'header': False,
                  'columns': self.columns,
                  'index': False,
                  check_line_terminator_param(): ';\n'
                  }
        if self.default_compression:
            kwargs.update({'compression': self.default_compression})

        to_csv_compat(self.file, file_path, **kwargs)
        return file_path
