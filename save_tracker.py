## ---------------------------------------------------------------------------##
# Author: Beatrix Haddock
# Date: 04/22/2024
# Purpose:  Export a copy of the tracker to the network drive
## ---------------------------------------------------------------------------##
import pandas as pd, numpy as np
import os
from datetime import datetime
from labkey.api_wrapper import APIWrapper

def main():
    # pull data ---------------------------------------------------##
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

    df = pd.DataFrame(tracker['rows'])
    df = df.rename(columns=rename)

    # merge on DisplayNames ---------------------------------------##
    full_names = api.query.select_rows(
    schema_name='lists',
    query_name='HVTN SDMC Lab/Assay Data Status Tracker',
    view_name='Full Export',
    columns='KEY, CreatedBy/DisplayName, ModifiedBy/DisplayName'
    )

    full_names = pd.DataFrame(full_names['rows'])
    full_names = full_names.rename(columns = {
        'ModifiedBy/DisplayName': 'Modified By (DisplayName)',
        'KEY': 'Record',
        'CreatedBy/DisplayName': 'Created By (DisplayName)'
    })
    df = df.merge(full_names, on='Record', how='left')

    # reorder columns ---------------------------------------------##
    df = df[ref + [
        '_labkeyurl_assay',
        '_labkeyurl_createdby',
        '_labkeyurl_data status',
        '_labkeyurl_data tfr method',
        '_labkeyurl_dtp_status',
        '_labkeyurl_lab',
        '_labkeyurl_modifiedby',
        '_labkeyurl_network',
        '_labkeyurl_objective',
        '_labkeyurl_req action',
        '_labkeyurl_spec type',
        '_labkeyurl_study'
    ]]

    # fix date format ---------------------------------------------##
    def to_dt(x):
        try:
            date = pd.to_datetime(x)
            if date.hour == 0 and date.minute == 0 and date.second == 0 and date.microsecond == 0:
                return date.date().isoformat()
            else:
                return x
        except:
            return x

    for col in timepts:
        df[col] = df[col].apply(to_dt)

    # write to xlsx -----------------------------------------------##
    savedir = '/networks/vtn/lab/SDMC_labscience/operations/projects/HVTN_LC_projects/assaytracking/Atlas_Tracker/Atlas_Tracker_Weekly_Back-ups/'
    timestamp = datetime.now().strftime("%Y-%m-%d_%H_%M_%S")
    savepath = savedir + f"HVTN SDMC Lab_Assay Data Status Tracker_{timestamp}.xlsx"

    writer = pd.ExcelWriter(
        savepath,
        engine='xlsxwriter',
        engine_kwargs={'options': {'strings_to_urls': False}}
    )
    df.to_excel(writer, sheet_name="data", index=False)
    workbook = writer.book
    text_format = workbook.add_format({'text_wrap': True})
    worksheet = writer.sheets["data"]

    # save each column width / + text wrapping
    for idx, col in enumerate(df):
        if col in ["Assay", "Assay Subtype", "Status", "Sample Set"]:
            worksheet.set_column(idx, idx, 50, text_format)
        elif col in ["Status Comments", "Status History"]:
            worksheet.set_column(idx, idx, 100, text_format)
        else:
            worksheet.set_column(idx, idx, 30, text_format)

    # force all the values in the "example" column to be strings
    for idx in range(len(df.columns)):
        col = df.columns[idx]
        for i, data in enumerate(df[col]):
            if isinstance(data, float):
                if math.isnan(data):
                    data = ""
            worksheet.write_string(i + 1, idx, str(data))

    writer.close()

    # delete older ones -------------------------------------------##
    files = np.sort(os.listdir(savedir))
    today = datetime.today()
    for fname in files:
        date = datetime.strptime(fname[40:-14], '%Y-%m-%d')
        if (today - date).days > 30 * 3:
            fpath = savedir + fname
            os.remove(fpath)
        else:
            break

## define constants for naming/ordering --------------------------------------##
rename = {
    'ASSAY SUBTYPE': 'Assay Subtype',
    '_labkeyurl_REQ ACTION': '_labkeyurl_req action',
    'DATA STATUS': 'Status',
    'STATUS HISTORY': 'Status History',
    'SPECAVAILABILITY': 'Last Specimen Collected',
    '_labkeyurl_NETWORK': '_labkeyurl_network',
    'ModifiedBy': 'Modified By', #this is a number not a name now?
    'STUDY': 'Study',
    'STUDY_PLAN': 'Lab Study Plan',
    'TARGETASSAYCOMPLETION': 'Target Assay Completion Date',
    'UPLOAD COMPLETE': 'Upload Complete',
    '_labkeyurl_DATA TFR METHOD': '_labkeyurl_data tfr method',
    'LAB CONTACT': 'Lab Contact',
    'SAMPLES': 'Sample Set',
    'PRIORITY NOTES': 'Priority Note',
    'EXPUPLOADDATE': 'Expected Data Submission Date',
    'NETWORK': 'Network',
    'CreatedBy': 'Created By',
    'SPEC TYPE': 'Specimen Type',
    'STATUS COMMENT': 'Status Comments',
    'PT RPT DISTRIBUTED': 'PT Report distributed',
    'ANALYSIS PLAN': 'Analysis Plan',
    'PT REPORT ID': 'PT Report ID',
    '_labkeyurl_STUDY': '_labkeyurl_study',
    'PT REPORT NAME': 'PT Report Name',
    'PT REPORT SUMMARY': 'PT Report Summary',
    'STATQC COMPLETE': 'Stat QC Report approved by lab',
    'QDATA DIRECTORU': 'qdata directory',
    '_labkeyurl_OBJECTIVE': '_labkeyurl_objective',
    'FINAL QDATA': 'Final qdata updated',
    'KEY': 'Record',
    'DATA TFR METHOD': 'Data Transfer Method',
    '_labkeyurl_ASSAY': '_labkeyurl_assay',
    'Modified': 'Modified',
    'QC1 COMPLETE': 'QC/Data Upload Summary approved by lab',
    '_labkeyurl_CreatedBy': '_labkeyurl_createdby',
    'STATQC TO LAB': 'Stat QC Report sent to lab',
    'Created': 'Created',
    '_labkeyurl_SPEC TYPE': '_labkeyurl_spec type',
    'STAT CONTACT': 'SCHARP SRA',
    'DRAFT PT RPT TO LAB': 'Draft PT Report sent to Lab Investigator for review & approval',
    'NOTES': 'Notes',
    'OBJECTIVE': 'Objective/ Endpoint',
    'REFERENCE': 'Reference',
    'REQ ACTION': 'Owner', ##??????
    'DATASET NAME': 'qdata dataset name',
    '_labkeyurl_LAB': '_labkeyurl_lab',
    'INTERIM QDATA': 'Interim qdata updated',
    'ASSAY': 'Assay',
    '_labkeyurl_ModifiedBy': '_labkeyurl_modifiedby',
    'ASSAY DETAILS': 'Assay Details',
    'PT RPT TO PRINCIPALS': 'PT Report sent to Principals',
    'LAB': 'Lab',
    'DRAFT PT RPT APPROVED BY LAB': 'Draft PT Report approved by Lab Investigator',
    'PT RPT TO PTL': 'PT Report sent to PTL for distribution',
    '_labkeyurl_DTP_STATUS': '_labkeyurl_dtp_status',
    'STUDY_PLAN_DATE': 'Lab Study Plan Posting Date',
    'QC1 TO LAB': 'QC/Data Upload Summary sent to lab',
    'PT RPT TO LAB OPS': 'PT Report sent to HVTN Lab Ops',
    'FACULTY STAT': 'SDMC Lead Statistician',
    'DTP_STATUS': 'Data Transfer Plan',
    'DTP_DATE': 'Data Transfer Plan Posted',
    '_labkeyurl_DATA STATUS': '_labkeyurl_data status'
}

ref = [
    'Record', 'Study', 'Assay',
    'Lab', 'Assay Subtype', 'Specimen Type',
    'Assay Details', 'Status', 'Status Comments',
    'Expected Data Submission Date', 'Owner', 'Network',
    'Objective/ Endpoint', 'Sample Set',
    'Last Specimen Collected',
    'Target Assay Completion Date', 'Data Transfer Method', 'Analysis Plan',
    'Priority Note', 'Status History', 'Lab Contact', 'SCHARP SRA',
    'SDMC Lead Statistician', 'Upload Complete',
    'QC/Data Upload Summary sent to lab',
    'QC/Data Upload Summary approved by lab', 'Interim qdata updated',
    'Final qdata updated', 'Stat QC Report sent to lab',
    'Stat QC Report approved by lab',
    'Draft PT Report sent to Lab Investigator for review & approval',
    'Draft PT Report approved by Lab Investigator',
    'PT Report sent to HVTN Lab Ops', 'PT Report sent to Principals',
    'PT Report sent to PTL for distribution', 'PT Report distributed',
    'PT Report ID', 'PT Report Name', 'PT Report Summary',
    'qdata directory', 'qdata dataset name', 'Notes', 'Data Transfer Plan',
    'Data Transfer Plan Posted', 'Reference', 'Lab Study Plan',
    'Lab Study Plan Posting Date', 'Modified By', 'Modified By (DisplayName)', 'Modified', 'Created',
    'Created By', 'Created By (DisplayName)'
]

timepts = [
    'Expected Data Submission Date',
    'Last Specimen Collected',
    'Target Assay Completion Date',
    'Upload Complete',
    'QC/Data Upload Summary sent to lab',
    'QC/Data Upload Summary approved by lab',
    'Interim qdata updated',
    'Final qdata updated',
    'Stat QC Report sent to lab',
    'Stat QC Report approved by lab',
    'Draft PT Report sent to Lab Investigator for review & approval',
    'Draft PT Report approved by Lab Investigator',
    'PT Report sent to HVTN Lab Ops',
    'PT Report sent to Principals',
    'PT Report sent to PTL for distribution',
    'PT Report distributed',
    'Data Transfer Plan Posted',
    'Lab Study Plan Posting Date',
    'Modified',
    'Created'
]

## run script ----------------------------------------------------------------##

if __name__=="__main__":
    main()
