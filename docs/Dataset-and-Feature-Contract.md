# CampaignIQ Dataset and Feature Contract

**User story:** US-02 - Select the dataset and define the feature contract  
**Status:** US-02 complete; feature scope approved and numeric bounds provisional  
**Scope:** Documentation only; no model training or raw-data modification

## 1. Dataset decision

The selected primary dataset is `data/raw/bank-full.csv`.

| Dataset file | Version relationship | Use in this contract |
|---|---|---|
| `data/raw/bank-full.csv` | Older 17-column Bank Marketing version: 16 input columns plus target `y`; 45,211 rows. This is the selected primary dataset. | **Use for this contract.** |
| `data/raw/bank.csv` | 10% subset of `bank-full.csv`: 4,521 rows, 17 columns. | Separate subset; **not combined** with `bank-full.csv`. |
| `data/raw/bank-additional/bank-additional-full.csv` | Separate/additional Bank Marketing version: 41,188 rows and 20 input columns according to the UCI page. | Separate schema; **not combined** with the primary dataset and not used for this contract. |

No records or schemas from `bank.csv` or the additional dataset should be merged into the primary dataset.

## 2. Source, version, license, and attribution

- **Source:** UCI Machine Learning Repository, Dataset 222, “Bank Marketing.”
- **Official page:** <https://archive.ics.uci.edu/dataset/222/bank+marketing>
- **Official page DOI:** <https://doi.org/10.24432/C5K306>
- **Primary-file version:** older version described on the UCI page as `bank-full.csv`, with all examples ordered by date from May 2008 to November 2010. The local header and `bank-names.txt` confirm 17 columns total: 16 input features plus target `y`. The UCI page's phrase “17 inputs” is ambiguous against those local files; the local CSV header is used for the contract.
- **Local documentation:** `data/raw/bank-names.txt`
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0), as stated on the official UCI page.
- **Official UCI citation:**

  Moro, S., Rita, P., & Cortez, P. (2014). *Bank Marketing* [Dataset]. UCI Machine Learning Repository. <https://doi.org/10.24432/C5K306>

- **Citation request in `bank-names.txt`:** the file asks users to cite [Moro et al., 2011]:

  Moro, S., Laureano, R., & Cortez, P. (2011). “Using Data Mining for Bank Direct Marketing: An Application of the CRISP-DM Methodology.” In P. Novais et al. (Eds.), *Proceedings of the European Simulation and Modelling Conference - ESM’2011*, pp. 117-121, Guimarães, Portugal, October 2011. EUROSIS.

  `bank-names.txt` supplies this handle for the paper: <http://hdl.handle.net/1822/14838>.

Attribution requirements must be retained in the repository and public documentation. The CC BY 4.0 license permits use and adaptation with appropriate credit; this contract does not create or publish customer records.

## 3. Primary CSV inspection

The checks below concern only `data/raw/bank-full.csv`.

- **Delimiter:** semicolon (`;`)
- **Header:** 17 named columns
- **Rows:** 45,211
- **Columns:** 17
- **Duplicate rows:** 0
- **Blank/NA values:** 0 in every column
- **Target:** `y`, binary string label

The dataset is heavily imbalanced:

| `y` value | Meaning | Count | Share |
|---|---|---:|---:|
| `no` | The client did **not** subscribe to the term deposit. | 39,922 | 88.30% |
| `yes` | The client **did** subscribe to the term deposit. | 5,289 | 11.70% |

No percentages should be presented as guarantees. Accuracy alone will be misleading in US-04.

## 4. Observed data contract

“Observed” means the minimum and maximum or exact category labels seen in the primary CSV. “Proposed validation limit” is an application decision and is not a claim that the dataset proves every real-world value is valid.

The project owner approved the observed numeric ranges below as provisional input bounds for this project. They are dataset-derived, not universal domain limits; any changes require an explicit contract update.

| Dataset column | Dataset role/type | Observed values or range | Feature contract constraints | Constraint rationale |
|---|---|---|---|---|
| `age` | Integer feature | 18 to 95; median 39 | Selected input; integer 18 through 95 inclusive (provisional) | Approved observed-range bounds for this project contract; not a claim about all valid customer ages. |
| `job` | Categorical | `admin.`, `blue-collar`, `entrepreneur`, `housemaid`, `management`, `retired`, `self-employed`, `services`, `student`, `technician`, `unemployed`, `unknown` | Selected input; exact allowed label from the observed 12-category set | 288 rows use `unknown`; retain it as an explicit category. |
| `marital` | Categorical | `divorced`, `married`, `single` | Selected input; exact one of three labels | UCI notes `divorced` includes divorced or widowed; no `unknown` observed in the primary CSV. |
| `education` | Categorical | `primary`, `secondary`, `tertiary`, `unknown` | Selected input; exact one of four labels | Preserve `unknown` (1,857 rows) as an explicit category. |
| `default` | Binary categorical | `yes`, `no` | Selected input; exact one of `yes`, `no` | Binary accepted values come directly from the data. |
| `balance` | Integer feature; average yearly balance in euros | -8,019 to 102,127 | Selected input; integer -8,019 through 102,127 inclusive (provisional) | Negative values occur in the data and must not be discarded. Bounds are provisional observed-range limits. |
| `housing` | Binary categorical | `yes`, `no` | Selected input; exact one of `yes`, `no` | Binary accepted values come directly from the data. |
| `loan` | Binary categorical | `yes`, `no` | Selected input; exact one of `yes`, `no` | Binary accepted values come directly from the data. |
| `contact` | Categorical | `cellular`, `telephone`, `unknown` | Selected input as planned contact method; exact one of the three observed labels | Source values describe historical contact type; the form contract means the planned method. `unknown` represents an unspecified method. 13,020 source rows use `unknown`. |
| `day` | Integer date component | 1 to 31 | Excluded from the pre-outreach feature set | Records the day of the last contact, not a planned contact date. |
| `month` | Categorical month | `jan`, `feb`, `mar`, `apr`, `may`, `jun`, `jul`, `aug`, `sep`, `oct`, `nov`, `dec` | Excluded from the pre-outreach feature set | Records the month of the last contact, not a planned contact month. |
| `duration` | Integer; last call duration in seconds | 0 to 4,918 | **Exclude from pre-outreach contract**; do not currently request or validate as a supported input | This value describes a completed call and is unavailable before outreach. It is strong timing-related leakage. |
| `campaign` | Integer | 1 to 63; count includes the last contact | Excluded from the pre-outreach feature set | This is the realized count including a contact, not a known final count before outreach. |
| `pdays` | Integer; days since prior contact | -1 or 1 to 871 | Selected prior-history input; `-1` or integer 1 through 871 inclusive (provisional observed bounds) | `-1` means the client was not previously contacted (36,954 rows). A value of 0 was not observed. |
| `previous` | Integer; prior-campaign contact count | 0 to 275 | Selected prior-history input; integer 0 through 275 inclusive (provisional) | Use when prior-campaign history is available. If no prior contact is represented, the observed record uses 0. |
| `poutcome` | Categorical previous-campaign outcome | `unknown`, `failure`, `other`, `success` | Selected prior-history input; exact one of four labels | `unknown` appears in 36,959 rows and remains an explicit category. |
| `y` | Binary target | `yes`, `no` | Output label only; never accept from a prediction request | `yes` means subscribed; `no` means did not subscribe. |

## 5. Sentinel and missing-value findings

- The primary CSV contains no pandas/CSV missing values (`NA`, null, or blank) in any column.
- `bank-names.txt` says “Missing Attribute Values: None.”
- Dataset-meaning sentinels are present:
  - `pdays=-1`: client was not previously contacted.
  - `unknown`: observed in `job`, `education`, `contact`, and `poutcome`.
- Every row with `pdays=-1` also has `previous=0` and `poutcome=unknown` (36,954 rows). However, five rows with `pdays` other than `-1` have `poutcome=unknown`; do not treat `poutcome=unknown` alone as proof of no prior contact.
- These are valid observed category/sentinel values, not evidence that the CSV has an empty field.
- Preprocessing treatment (imputation versus explicit category/sentinel encoding) remains an unresolved implementation decision for US-03.

## 6. SRS planned form-field mapping

Source for this section is the SRS section 3.1, not the placeholder frontend.

| Planned form field (SRS) | Dataset mapping | Status | Observed type/values/range | Justified inclusion constraint |
|---|---|---|---|---|
| Age | `age` | Included | Integer, 18-95 | Supported. Provisional input bounds are 18-95. |
| Job | `job` | Included | Categorical, 12 observed labels including `unknown` | Supported exact-label field. Preserve `unknown`. |
| Marital status | `marital` | Included | Categorical, `divorced`/`married`/`single` | Supported exact-label field; UCI defines `divorced` to include widowed. |
| Education | `education` | Included | Categorical, `primary`/`secondary`/`tertiary`/`unknown` | Supported exact-label field. |
| Credit default status | `default` | Included with privacy review | Binary `yes`/`no` | Exact binary field. It may expose sensitive financial status, but it is listed in the SRS. |
| Account balance | `balance` | Included with privacy review | Integer euros, -8,019 to 102,127 | Provisional observed-range input bounds; negative values are valid in the source. |
| Housing loan status | `housing` | Included with privacy review | Binary `yes`/`no` | Exact binary field. |
| Personal loan status | `loan` | Included with privacy review | Binary `yes`/`no` | Exact binary field. |
| Contact type | `contact` | Included as planned contact method | Categorical, `unknown`/`telephone`/`cellular` | The prediction input means the planned channel; `unknown` means no channel has been specified. |
| Previous campaign result | `poutcome` | Included when prior history is available | Categorical, `unknown`/`failure`/`other`/`success` | Use the recorded previous-campaign outcome; preserve `unknown` as a category. |
| Number of previous contacts | `previous` | Included when prior history is available | Integer, 0-275 | Represents contacts before this campaign; provisional observed-range bounds. |
| Campaign duration | `duration` | **Excluded** | Integer seconds, 0-4,918 in source | Known only after the call; unavailable before outreach and a source of timing-related leakage. |
| Number of contacts during the campaign | `campaign` | **Excluded** | Integer, 1-63 in source | Includes the last contact and is not a known final count before outreach. |
| Days since the customer was previously contacted | `pdays` | Included when prior history is available | Integer, `-1` or 1-871 | `-1` means not previously contacted; provisional observed-range bounds. |
| Economic indicators, if included by selected dataset | No matching column in primary schema | **Excluded/unavailable** | Not present in `bank-full.csv` | Do not mix in columns from `bank-additional-full.csv`. |

Any SRS field not listed above was not a planned named form field in the SRS section 3.1. The exact UI control names remain a US-10 implementation decision.

## 7. Timing leakage and pre-outreach assessment

The SRS project background and section 3.1 describe prediction **before outreach begins**. The approved feature set is `age`, `job`, `marital`, `education`, `default`, `balance`, `housing`, `loan`, planned `contact`, and prior-history fields `pdays`, `previous`, and `poutcome` when available.

1. **`duration` — excluded.** It is last-call duration and can only be known after a call ends. Using it would let the model learn target-correlated information unavailable at prediction time.
2. **`campaign` — excluded.** It is the realized number of contacts, including the last contact, rather than a known final count before outreach.
3. **`day` and `month` — excluded.** They describe the last contact date; the primary dataset does not establish them as planned future contact dates.
4. **`pdays`, `previous`, and `poutcome` — included only when reliable prior-campaign history is available.** For the observed no-prior-contact case, the source consistently records `pdays=-1`, `previous=0`, and `poutcome=unknown`. Do not infer no history from `poutcome=unknown` alone.
5. **`contact` — planned channel.** At inference, this means the intended contact method, not an unknown future realization of historical contact. `unknown` is an explicit category for an unspecified planned channel.
6. **Demographic and loan fields** are selected because they are available before outreach in the dataset, but are financially or demographically sensitive. The public demonstration must use synthetic examples only.

Economic indicators are unavailable in the selected dataset and excluded. Changing the prediction moment or adding excluded fields requires an explicit contract and SRS update.

## 8. Synthetic test guidance

The public demonstration and future API tests must use synthetic or non-identifying example inputs only. No real bank customer row should be displayed, copied, or used as a public demo case. Final synthetic examples should be chosen during US-06/US-07 and must use the accepted labels and ranges above.

## 9. Decisions deferred to later stories

US-02 feature scope is approved. The following implementation details are intentionally deferred:

- US-03 will choose preprocessing for `unknown` categories and the `pdays=-1` sentinel without changing the approved input meaning.
- US-06/API design will decide requiredness and how to represent unavailable prior-campaign history; the selected prior-history features must not be silently dropped or fabricated.
- Numeric bounds are approved as provisional observed-range limits for this project; any revised limits require an explicit contract update.
- Adding economic indicators, changing the prediction moment, or including `campaign`, `day`, `month`, or `duration` requires an approved scope change and corresponding documentation updates.

## 10. US-02 verification

Verified from `data/raw/bank-full.csv`:

- Semicolon delimiter
- 45,211 rows and 17 columns
- No blank/NA values
- Target counts and binary meaning
- Integer and categorical types
- Exact categorical levels
- Numeric ranges
- `unknown` and `pdays=-1` sentinels
- Approved pre-outreach feature set and field-by-field SRS mapping
- Exclusions and reasons for `duration`, `campaign`, `day`, `month`, and unavailable economic indicators

No model was trained, no raw data was changed, and no US-03 or US-04 implementation was started.
