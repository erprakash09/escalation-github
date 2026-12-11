# Weekly Update SOP

## Country-team update
1. Open `Regional_Weekly_Escalation_Master.xlsx`.
2. Update the existing case row using the same Ticket / SO #. Add a row only for a new case.
3. Complete Status, Severity, Issue / History, Follow-up Owner, Last Update Date, Waiting On, Responsibility, Next Action Due Date, and Reporting Week.
4. For closed cases, select Closed and L7, and enter Closed Date.
5. Save the workbook without renaming worksheets or rearranging columns.

## Regional upload
1. Open the GitHub repository and browse to `input/`.
2. Select the existing `Regional_Weekly_Escalation_Master.xlsx`.
3. Choose the edit/delete option to remove the prior file, then upload the refreshed file with the exact same name.
4. Commit to `main`, using a message such as `Weekly escalation refresh YYYY-MM-DD`.
5. Open Actions and check `Build data and deploy GitHub Pages`.
6. Open the Pages dashboard and verify the Published dataset timestamp, record total, country filters, and Data Quality Report.

## Automatic processing
The workflow scans every worksheet. It ignores instruction/configuration sheets, recognizes the header row, merges valid country sheets, uses the Country column for mixed-country tabs such as IDO, and de-duplicates by Country + Ticket / SO #. It then publishes only `index.html` and `data/escalations.json`.

## If the workflow fails
- Confirm the workbook is `.xlsx` or `.xlsm`.
- Confirm `Ticket / SO #` and other mandatory headers were not renamed.
- Confirm at least one valid country worksheet exists.
- Check the Actions log for the workbook, worksheet, and row identified by the validation message.
