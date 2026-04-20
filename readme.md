Misc scripts for interacting with Atlas.

For programmatic tracker updates, download example_atlas_update_request_sheet.xlsx. It is populated with an example you should delete. The template is currently formatted for two types of updates:

1. If you want to filter to specific rows based on columns A1, A2, A3, ... AN:
	- set "use_filter_col"==TRUE
	- set "col_to_update" to the name of the column that you want updates to (capitalization sensitive)
	- set "current" to the value currently contained in the column you wish to update. This can be a substring or the entire cell value.
	- set "change" to the value you want the substring to be replaced with
	- for each column you wish to filter on, add that column as a column in this sheet, with the corresponding filter value.
	- column order does not matter in this sheet
2. If you do not wish to filter by any columns, but rather for a specific column replace all rows with a certain value:
	- set "use_filter_col"==FALSE
	- set "col_to_update" to the name of the column that you want updates to (capitalization sensitive)
	- set "current" to the value currently contained in the column you wish to update. This can be a substring or the entire cell value.
	- set "change" to the value you want the substring to be replaced with
	- column order does not matter in this sheet

Let me know if you want changes that this template doesn't accommodate!