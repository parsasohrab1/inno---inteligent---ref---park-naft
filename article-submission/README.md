# Article submission content

Branch `article-submission-content` holds the material for the article planned for this product. The product code on the default branch is unchanged.

| Item | Value |
|------|-------|
| Target venue | MIMAR2027 – 14th IMA Conference on Modelling in Industrial Maintenance and Reliability |
| Type | conf |
| Deadline | 2027-02-19 – ددلاین چکیده تأیید نشده؛ پیشنهاد نشست ویژه تا ۱۸ دسامبر ۲۰۲۶ |
| Official page | https://ima.org.uk/29258/14th-ima-international-conference-on-modelling-in-industrial-maintenance-and-reliability-mimar2027/ |
| Abstract rule (Springer / EasyChair conference) | Single paragraph of 150–250 words, written for the full-paper track; 3–5 keywords. Typical length 150–250 words; keywords 3–5. |

## Title
A Condition-Based Maintenance Dashboard with Traffic-Light Health Indices for Petrochemical and Refinery Assets

## Abstract (draft)
Maintenance teams in refineries and petrochemical plants must decide which of many assets need attention first, but raw condition data from vibration, temperature and process systems is difficult to interpret across equipment types. This paper describes a condition-based maintenance dashboard that converts such data into rule-based health indices shown as traffic-light states. Each asset class has a set of monitoring rules defined with maintenance engineers, and the indices are aggregated from component to unit level so that a planner can move from plant overview to the cause of an alert. The dashboard is built as a web application that connects to plant data sources through OPC-UA, MQTT and REST interfaces. We report the design of the rule base, the aggregation scheme and the interface, and an evaluation on [N] assets of [plant] over [period]. Alerts from the rules were compared with the maintenance work orders, and [X]% of work orders on the evaluated assets were preceded by a red or amber state with a median lead time of [Y] days, while [Z]% of alerts did not lead to action. Maintenance staff rated usefulness at [score] on a [scale]. The results indicate that transparent rule-based indices are an effective first stage before predictive models and give a basis for the reliability modelling of later stages.

**Keywords:** condition-based maintenance; health index; dashboard; refinery; reliability

## Before submitting
1. Replace every `[bracketed]` placeholder with values measured by the team on real data; no number in the draft is a result.
2. Add author names and affiliations; confirm the abstract limits in the venue's author guidelines (the limits above are typical for the venue family).
3. Add the experiment scripts and data description used for the results to this branch.
4. The Word file for the submission system is prepared in the platform repository (`outputs/abstracts/`).
