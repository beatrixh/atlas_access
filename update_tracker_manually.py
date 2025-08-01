# this is for updating the tracker with an upload from Elle
# best to run in a notebook so you can look through / vet data first
# commenting out so nothing gets run accidentally

# import pandas as pd, numpy as np
# import os
# from datetime import datetime
# from labkey.api_wrapper import APIWrapper
#
# # format data from Elle
# new_data = pd.read_excel('/networks/vtn/lab/SDMC_labscience/operations/documents/templates/assay/template_testing/Import_321_01AUG2025.xlsx')
# new_data = new_data.dropna(how='all')
# new_data = new_data.iloc[:24]
# new_data = new_data.iloc[1:]
# new_data.STUDY = new_data.STUDY.astype(int)
#
# new_data = new_data.dropna(how='all', axis=1)
#
# # pull from atlas to get number of rows (and/or look at format)
# api = APIWrapper(
#     'atlas.scharp.org',
#     'HVTN/Tools and Reports/SCHARP LDO/Assay Tracker',
#     'cpas',
#     use_ssl=True
# )
#
# # pull tracker data
# tracker = api.query.select_rows(
#     schema_name='lists',
#     query_name='HVTN SDMC Lab/Assay Data Status Tracker',
#     view_name='Full Export'
# )
# rows = tracker['rows']
#
# # update in a loop (i bet you could just stick them all in [new_row_1, new_row_2,...] and do at once? havent tested)
# key = len(rows)
# for i in range(len(new_data)):
#     new_row = new_data.iloc[i].dropna().to_dict()
#     new_row['KEY'] = key
#     key += 1
#     insert_result = api.query.insert_rows('lists', 'HVTN SDMC Lab/Assay Data Status Tracker', [new_row])
