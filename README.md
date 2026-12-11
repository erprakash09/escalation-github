# Regional Escalation Dashboard, Multi-Country Workbook Edition

## Weekly process, mostly automated

Maintain one master workbook in `input/`, with one worksheet per country. Every valid country sheet must use the same escalation columns. Sheet names may be country codes such as `MY`, `SG`, `TH`, `VN`, `PH`, `ID`, `PK`, `BD`, `BN`, `LK`, `AU`, or `NZ`. If the Country column is present, its value is used. If it is absent, the converter can infer the country from these sheet names.

Each week:

1. Update each country worksheet in the master workbook.
2. In GitHub, open `input/` and replace the prior master workbook with the latest version, keeping the same filename.
3. Commit directly to `main`, or submit a pull request if approval is required.
4. The workflow automatically detects every valid country worksheet, validates it, consolidates cases, generates JSON, and publishes the refreshed dashboard.
5. Open **Actions** and confirm the workflow succeeded, then refresh the Pages dashboard.

No HTML, JSON, Python, or workflow editing is required for a normal weekly update.

## Workbook rules

- One worksheet per country, same column structure on every country sheet.
- Prefer two-letter sheet names such as `MY`, `SG`, and `VN`.
- Keep `Ticket / SO #` unchanged between reporting weeks.
- Use one row per case.
- Update Reporting Week and Last Update Date weekly.
- Keep closed cases as L7 with Closed Date populated.
- Instructions, Summary, Dashboard, Lookup, Lists, Config, and empty sheets are ignored.
- The unique case key is `Country + Ticket / SO #`.
- Where duplicate keys exist, the latest Reporting Week, Last Update Date, or Date Opened is retained.

## First deployment

1. Create a GitHub repository and upload all package contents, including `.github/`.
2. Commit to `main`.
3. In **Settings > Pages**, set **Source** to **GitHub Actions**.
4. In **Actions**, open `Build data and deploy GitHub Pages`.
5. The workflow also supports **Run workflow** for an on-demand rebuild.

## Folder structure

```text
index.html
input/                         Replace this one master workbook each week
scripts/build_data.py          Multi-workbook and multi-worksheet converter
.github/workflows/deploy-pages.yml
data/escalations.json          Generated dashboard data
requirements.txt
README.md
```

## Security

GitHub Pages is static hosting. The browser-side login in the HTML is not secure authentication. Do not publish confidential customer data through a public repository or public Pages site. Use an organization-approved private/internal configuration or an identity-aware hosting platform.


## Included master workbook

The package includes `input/Regional_Weekly_Escalation_Master.xlsx`, created from the supplied multi-worksheet template. The current worksheets include Instructions, Malaysia, SG, TH, ANZ, and IDO. Malaysia, SG, and TH are direct country tabs; IDO can contain multiple countries because the Country column is read row by row. Empty country worksheets are accepted and simply contribute no records.

See `WEEKLY_UPDATE_SOP.md` for the operating procedure.
