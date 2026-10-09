## probably run this in a notebook a few times before just scripting it to make sure no bugs.
## code for updating rows of atlas based on template


import pandas as pd, numpy as np
from labkey.api_wrapper import APIWrapper
from datetime import datetime
import argparse
import pickle
import os

def parse_args():
    parser = argparse.ArgumentParser(description="Apply an atlas update request sheet.")
    parser.add_argument(
        "config_path",
        help="Path to the Excel config sheet (e.g. from Elle)",
    )
    return parser.parse_args()


def main():
	args = parse_args()
	# read in col map
	with open("/home/bhaddock/repos/atlas_access/atlas_col_map.pkl", 'rb') as handle:
	    atlas_col_map = pickle.load(handle)

	# pull from atlas to get number of rows (and/or look at format)
	api = APIWrapper(
	    'atlas.scharp.org',
	    'HVTN/Tools and Reports/SCHARP LDO/Assay Tracker',
	    'cpas',
	    use_ssl=True
	)

	# pull tracker data
	tracker = api.query.select_rows(
	    schema_name='lists',
	    query_name='HVTN SDMC Lab/Assay Data Status Tracker',
	    view_name='Full Export'
	)
	rows = tracker['rows']

	# replace this path with requests from elle
	new_data = pd.read_excel(args.config_path)
	new_data.col_to_update = new_data.col_to_update.map(atlas_col_map)
	new_data.columns = [(atlas_col_map | {'current':'current', 'change':'change','use_filter_col':'use_filter_col','col_to_update':'col_to_update'})[i] for i in new_data.columns]

	# update rows using a filter
	use_filters = new_data.loc[new_data.use_filter_col]
	if len(use_filters)>0:
	    updates = []
	    for i, s in use_filters.iterrows():
	        c = s.col_to_update
	        s = pd.DataFrame(s).T.dropna(axis=1).reset_index(drop=True)
	        merge_cols = list(set(s.columns).difference(['current','change','use_filter_col','col_to_update']))
	        change_rows = s[merge_cols].merge(rows, on=merge_cols, how='left')
	        change_rows = change_rows.loc[change_rows[c].str.contains(s.current[0]),['KEY',c]]
	        change_rows[c] = change_rows[c].str.replace(s.current[0], s.change[0])
	        updates += [change_rows]
	    
	    updates = pd.concat(updates).reset_index(drop=True)

	for i in range(len(updates)):
	    updated_row = updates.iloc[i].dropna().to_dict()
	    update_result = api.query.update_rows('lists', 'HVTN SDMC Lab/Assay Data Status Tracker', [updated_row])

	# update rows, no filter
	no_filters = new_data.loc[~new_data.use_filter_col]
	if len(no_filters)>0:
	    updates = []
	    for i, s in no_filters.iterrows():
	        c = s.col_to_update
	        change_rows = rows.loc[rows[c]==s.current,['KEY',c]]
	        change_rows[c] = s.change
	        updates += [change_rows]
	    updates = pd.concat(updates).reset_index(drop=True)

	for i in range(len(updates)):
	    updated_row = updates.iloc[i].dropna().to_dict()
	    update_result = api.query.update_rows('lists', 'HVTN SDMC Lab/Assay Data Status Tracker', [updated_row])