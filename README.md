# Fulfillment Hub V2 – Order & Inventory Risk Dashboard

A lightweight Streamlit-based warehouse operations dashboard built using Python, Pandas, NumPy and Streamlit.

## Overview

Fulfillment Hub V2 builds on my earlier version by introducing rule-based operational risk monitoring and explainable recommendations for order fulfilment and inventory management.

## Key Features

- **Dashboard:** Track total orders, priority orders, overdue orders and stock-blocked orders.
- **Order Risk Intelligence:** Identify high-, medium- and low-risk orders using rule-based scoring.
- **Inventory Risk Intelligence:** Monitor stock levels across warehouses and identify critical inventory.
- **Smart Replenishment:** Recommend stock transfers and replenishment quantities.
- **Exception Management:** Identify operational exceptions, filter by severity and view recommended actions.
- **Analytics:** Visualize order risks and exception categories.

## Technology Stack

- Python
- Pandas
- NumPy
- Streamlit

## Project Data

This prototype uses fictional sample data for demonstration purposes. Risk scores and recommendations are based on predefined business rules, not machine learning models.

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```
