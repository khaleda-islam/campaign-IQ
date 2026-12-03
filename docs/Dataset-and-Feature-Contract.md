# CampaignIQ Dataset and Feature Contract

**User story:** US-02 - Select the dataset and define the feature contract  
**Status:** Proposed contract / unresolved decisions listed below  
**Scope:** Documentation only; no model training or raw-data modification

## 1. Dataset decision

The proposed primary dataset is `data/raw/bank-full.csv`.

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

Numeric bounds below are provisional dataset-derived suggestions, not established domain-valid limits. Approve them before using them as production validation rules; values outside the observed sample range may still be valid.

| Dataset column | Dataset role/type | Observed values or range | Proposed API/form constraints | Constraint rationale |
|---|---|---|---|---|
| `age` | Integer feature | 18 to 95; median 39 | Integer from 18 through 95 inclusive | Tight match to observed range; do not silently permit out-of-contract values. Values 18 and 95 are real endpoints. |
| `job` | Categorical | `admin.`, `blue-collar`, `entrepreneur`, `housemaid`, `management`, `retired`, `self-employed`, `services`, `student`, `technician`, `unemployed`, `unknown` | Exact allowed label from the observed 12-category set | 288 rows use `unknown`; preserve it as an explicit category rather than converting it to missing unless preprocessing strategy is later approved. |
| `marital` | Categorical | `divorced`, `married`, `single` | Exact one of three labels | No `unknown` observed in the primary CSV. |
| `education` | Categorical | `primary`, `secondary`, `tertiary`, `unknown` | Exact one of four labels | Preserve `unknown` (1,857 rows) as an explicit category. |
| `default` | Binary categorical | `yes`, `no` | Exact one of `yes`, `no` | Binary accepted values come directly from the data. |
| `balance` | Integer feature; average yearly balance in euros | -8,019 to 102,127 | Integer from -8,019 through 102,127 inclusive | Negative values are observed and likely represent debt/overdraft or negative account balance; filtering them would change the contract. |
| `housing` | Binary categorical | `yes`, `no` | Exact one of `yes`, `no` | Binary accepted values come directly from the data. |
| `loan` | Binary categorical | `yes`, `no` | Exact one of `yes`, `no` | Binary accepted values come directly from the data. |
| `contact` | Categorical | `cellular`, `telephone`, `unknown` | Exact one of three labels | 13,020 rows use `unknown`; preserve it explicitly. |
| `day` | Integer date component | 1 to 31 | Integer 1 through 31 inclusive | Calendar day at last contact. |
| `month` | Categorical month | `jan`, `feb`, `mar`, `apr`, `may`, `jun`, `jul`, `aug`, `sep`, `oct`, `nov`, `dec` | Exact lowercase three-letter label in the observed set | Match exact data labels. |
| `duration` | Integer; last call duration in seconds | 0 to 4,918 | **Exclude from pre-outreach contract**; do not currently request or validate as a supported input | This value describes a completed call and is unavailable before outreach. It is strong timing-related leakage. |
| `campaign` | Integer | 1 to 63; count includes the last contact | Integer 1 through 63 inclusive if approved | Dataset semantics include contacts already performed; for true pre-outreach prediction this may describe the campaign only after some interactions. |
| `pdays` | Integer; days since prior contact | -1 or 1 to 871 | Accept `-1` or integer 1 through 871 inclusive | `-1` means the client was not previously contacted (36,954 rows). A value of 0 is not documented and was not observed. |
| `previous` | Integer; prior-campaign contact count | 0 to 275 | Integer 0 through 275 inclusive | If `pdays=-1`, the data still generally indicates no prior contact; the relationship should not be silently asserted as one value in US-02. |
| `poutcome` | Categorical previous-campaign outcome | `unknown`, `failure`, `other`, `success` | Exact one of four labels | `unknown` appears in 36,959 rows and should remain an explicit category. |
| `y` | Binary target | `yes`, `no` | Output label only; never accept from a prediction request | `yes` means subscribed; `no` means did not subscribe. |

## 5. Sentinel and missing-value findings

- The primary CSV contains no pandas/CSV missing values (`NA`, null, or blank) in any column.
- `bank-names.txt` says “Missing Attribute Values: None.”
- Dataset-meaning sentinels are present:
  - `pdays=-1`: client was not previously contacted.
  - `unknown`: observed in `job`, `education`, `contact`, and `poutcome`.
- These are valid observed category/sentinel values, not evidence that the CSV has an empty field.
- Preprocessing treatment (imputation versus explicit category/sentinel encoding) remains an unresolved implementation decision for US-03.

## 6. SRS planned form-field mapping

Source for this section is the SRS section 3.1, not the placeholder frontend.

| Planned form field (SRS) | Dataset mapping | Status | Observed type/values/range | Justified inclusion constraint |
|---|---|---|---|---|
| Age | `age` | Included | Integer, 18-95 | Supported and non-sensitive. Proposed integer range 18-95. |
| Job | `job` | Included | Categorical, 12 observed labels including `unknown` | Supported exact-label field. Preserve `unknown`. |
| Marital status | `marital` | Included | Categorical, `divorced`/`married`/`single` | Supported exact-label field. |
| Education | `education` | Included | Categorical, `primary`/`secondary`/`tertiary`/`unknown` | Supported exact-label field. |
| Credit default status | `default` | Included with privacy review | Binary `yes`/`no` | Exact binary field. It may expose sensitive financial status, but it is listed in the SRS. |
| Account balance | `balance` | Included with privacy review | Integer euros, -8,019 to 102,127 | Exact observed range as the initial API contract. |
| Housing loan status | `housing` | Included with privacy review | Binary `yes`/`no` | Exact binary field. |
| Personal loan status | `loan` | Included with privacy review | Binary `yes`/`no` | Exact binary field. |
| Contact type | `contact` | Included | Categorical, `unknown`/`telephone`/`cellular` | Exact observed labels. |
| Previous campaign result | `poutcome` | Included only if history is known | Categorical, `unknown`/`failure`/`other`/`success` | CRM or campaign-history data must exist before outreach. |
| Number of previous contacts | `previous` | Included only if history is known | Integer, 0-275 | Represents contacts before this campaign. |
| Campaign duration | `duration` | **Excluded by recommendation** | Integer seconds, 0-4,918 | Known only after the call. Directly conflicts with prediction before outreach and is timing-related leakage. |
| Number of contacts during the campaign | `campaign` | Exclude or redesign pending decision | Integer, 1-63 | Dataset semantics include the last contact, and the value is an in/outcome-period count, not necessarily a value known before starting outreach. |
| Days since the customer was previously contacted | `pdays` | Conditional inclusion | Integer, `-1` or 1-871 | Requires reliable campaign history. `-1` means never previously contacted. |
| Economic indicators, if included by selected dataset | Not available in primary schema | **Excluded/unavailable** | No `emp.var.rate`, consumer-confidence, or other additional-version columns exist in `bank-full.csv` | The old primary version has no economic-indicator fields. Do not substitute columns from `bank-additional-full.csv`. |

Any SRS field not listed above was not a planned named form field in the SRS section 3.1. The exact UI control names remain a US-10 implementation decision.

## 7. Timing leakage and pre-outreach assessment

The SRS project background and section 3.1 describe prediction **before outreach begins**. That goal conflicts with several column semantics in `bank-full.csv`.

1. **`duration` — recommend exclude.** It is last-call duration and can only be known after a call ends. Using it would let the model learn target-correlated information unavailable to CampaignIQ at prediction time.
2. **`campaign` — conflict/needs redesign.** The names file says it includes the last contact performed during the campaign. Before outreach, a prospective count cannot reproduce this historical field with the same semantics. Exclude it unless the application first defines a count that will be known for every user and test case and the training data is aligned to that definition.
3. **`day` and `month` — availability is conditional.** They describe the last contact date. At pre-outreach time they may represent old campaign history or a planned future date, but the primary dataset semantics do not establish a future-safe contract. Do not present these as general customer attributes. They should be included only if their exact date meaning is approved and made available consistently.
4. **`pdays`, `previous`, and `poutcome` — use only if the campaign system has reliable prior-campaign history.** `pdays=-1` and `poutcome=unknown` encode no prior contact in many rows. These fields are not customer-immutable attributes and require source availability at inference time.
5. **`contact` — planned channel only.** It describes communication type for the last contact. For pre-outreach use, a separate planned contact type must match the training value semantics. Do not assume an unknown future channel should be encoded as historical `unknown`.
6. **Demographic and loan fields** are generally available before outreach, but financial and demographic attributes may be unavailable, stale, or sensitive in real customer systems. The SRS does not specify a source or collection basis.

The final approved model feature set is unresolved. The contract recommends a conservative starting set of pre-outreach attributes only after the listed conflicts are resolved.

## 8. Synthetic test guidance

The public demonstration and future API tests must use synthetic or non-identifying example inputs only. No real bank customer row should be displayed, copied, or used as a public demo case. Final synthetic examples should be chosen during US-06/US-07 and must use the accepted labels and ranges above.

## 9. Unresolved decisions

- Whether any field not in the old primary dataset, especially economic indicators, will be added later. They are unavailable here and must not come from the additional dataset.
- Whether `campaign` is included, redesigned, or excluded.
- Whether `day` and `month` are retained; both are temporal and need a consistent pre-outreach meaning.
- Whether `pdays`, `previous`, and `poutcome` are included, and whether the application can reliably supply prior-campaign history.
- Whether `duration` is permanently excluded or whether the SRS is changed to describe post-contact prediction.
- Whether the application will require every listed included field or whether some will be optional. US-02 documents the allowed values, not an approval of requiredness.
- Which exact subset of features is approved for model training, once timing availability and data-source concerns are resolved.
- Preprocessing strategy for `unknown` categories and `pdays=-1`, to be decided under US-03.
- Proposed validation limits match observed ranges only; a product owner may approve tighter or wider limits, but changes must be explicit and documented.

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

No model was trained, no raw data was changed, and no US-03 or US-04 implementation was started.
