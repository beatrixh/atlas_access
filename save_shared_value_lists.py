## ---------------------------------------------------------------------------##
# Author: Beatrix Haddock
# Date: 06/10/2024
# Purpose:  Export a copy of the shared values lists to the network drive
## ---------------------------------------------------------------------------##

import pandas as pd
import numpy as np
import os
from datetime import datetime

# This script targets the Python client API version 2.0.0 and later
import labkey
from labkey.api_wrapper import APIWrapper

def main():
    # pull data ---------------------------------------------------##
    api = APIWrapper('atlas.scharp.org', 'Shared/Value Lists', 'cpas', use_ssl=True)

    # get list of lists
    listmanager = api.query.select_rows(
        schema_name='ListManager',
        query_name='ListManager',
        sort='Name'
    )
    list_names = [i['Name'] for i in listmanager['rows']]

    # pull each list
    shared_value_lists = {}
    for name in list_names:
        vals = api.query.select_rows(
            schema_name='lists',
            query_name=name
        )
        shared_value_lists[name] = pd.DataFrame(vals["rows"])

    # write to txt -----------------------------------------------##
    savedir = "/networks/vtn/lab/SDMC_labscience/operations/projects/Atlas_Backups/shared_value_lists/"

    for l in shared_value_lists:
        l_fname = l.replace("/","_").replace(" ", "_")
        if not os.path.exists(savedir + l_fname):
            print(f"Creating dir for {l_fname}")
            os.mkdir(savedir + l_fname)
        timestamp = datetime.now().strftime("%Y-%m-%d_%H_%M_%S")
        savepath = savedir + l_fname + f"/{l_fname}_{timestamp}.txt"
        shared_value_lists[l].to_csv(savepath, sep="\t", index=False)

        # delete older ones
        files = np.sort(os.listdir(savedir + l_fname))
        today = datetime.today()
        for file in files:
            date = file.split(f"{l_fname}_")[1][:-4]
            date = datetime.strptime(date, '%Y-%m-%d_%H_%M_%S')
            if (today - date).days > 30 * 3:
                older_filepath = savedir + l_fname + "/" + file
                os.remove(older_filepath)
            else:
                break

## run script ----------------------------------------------------------------##

if __name__=="__main__":
    main()
