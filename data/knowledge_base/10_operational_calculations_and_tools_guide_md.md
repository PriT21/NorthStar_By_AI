---
title: Operational Calculations and Compliance Formulas
document_type: procedure
effective_date: 2026-01-01
version: 1.0
---
# Purpose
This document defines standard calculation formulas, deadline rules, and eligibility checks for Northstar employees and automated support tools. All calculations rely strictly on approved policies and exclude unapproved drafts.

# Travel Per Diem and Accommodation Math
Use these formulas to calculate maximum reimbursable amounts for approved business travel:
* **Domestic Meal Allowance:** $\text{Total Meal Allowance (INR)} = (\text{Full Travel Days} \times 1200) + (\text{Partial Travel Days} \times 600)$.
* **Domestic Accommodation Cap:** $\text{Max Hotel Reimbursement (INR)} = \text{Nights} \times 6500$ (excludes applicable taxes). Unused hotel allowance cannot be transferred to meals.
* **International Meal Allowance:** $\text{Total Meal Allowance (USD)} = \text{Full Travel Days} \times 45$ (unless a destination-specific rate is published by the travel desk).
* **Receipt Requirement Check:** Any single expense line item strictly greater than $\text{INR } 1,000$ requires an itemized receipt or an approved lost-receipt declaration.

# Expense Submission Deadline Calculation
* **Submission Cutoff Date:** $\text{Deadline Date} = \text{Trip End Date} + 15\text{ calendar days}$.
* **Late Status:** If $\text{Submission Date} > \text{Deadline Date}$, the claim is flagged as **Late** and requires written justification plus line-manager approval.

# Prorated Annual Leave and Carry-Forward Math
* **Prorated Annual Leave (New Joiners):** Employees joining mid-year receive a prorated share of the standard $20\text{-day}$ annual entitlement based on remaining full or partial months worked in the calendar year:
  $$\text{Prorated Leave} = \text{round}\left( 20 \times \frac{\text{Months Remaining in Calendar Year}}{12}, 1 \right)$$
* **Advance Notice Date Check:** For planned leave of $3$ or more consecutive working days, the request must be submitted at least $10\text{ working days}$ prior to the $\text{Leave Start Date}$.
* **Carry-Forward Expiration:** Unused leave carried over from the previous year ($\max 5\text{ days}$) is forfeited if not used on or before **March 31** of the current year.

# IT Asset Refresh Eligibility Check
* **Standard Refresh Date:** $\text{Eligible Refresh Date} = \text{Laptop Issue Date} + 4\text{ years}$.
* **Early Refresh Rule:** If $\text{Current Date} < \text{Eligible Refresh Date}$, the employee is **Not Eligible** for a standard cycle refresh unless an exception code (`HW_FAIL`, `SEC_RISK`, or `ROLE_CHANGE`) is logged with IT Asset Management.

# Remote Work Reimbursement Caps
* **Home-Office Setup:** $\text{Remaining Setup Balance (INR)} = 12000 - \text{Previous Approved Claims}$ (one-time lifetime limit per full-time employee).
* **Monthly Connectivity:** $\text{Reimbursable Amount (INR)} = \min(\text{Actual Billed Amount}, 1000)$, provided $\text{Unpaid Leave Days in Month} < \text{Total Days in Month}$.