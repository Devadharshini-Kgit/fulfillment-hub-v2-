import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

st.set_page_config(page_title="Fulfillment Hub", page_icon="📦", layout="wide")
st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    h1, h2, h3 {
        font-weight: 700;
    }

    [data-testid="stMetric"] {
        background-color: rgba(128, 128, 128, 0.08);
        padding: 16px;
        border-radius: 12px;
        border: 1px solid rgba(128, 128, 128, 0.2);
    }

    [data-testid="stDataFrame"] {
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)
# -----------------------------
# Sample data
# -----------------------------
NOW = datetime(2026, 10, 5, 10, 0)

orders = pd.DataFrame([
    ["ORD-1001", "Priya S", "Wireless Earbuds", "Black", "Priority", "Processing", NOW + timedelta(hours=1), "ShipRocket"],
    ["ORD-1002", "Arun K", "Running Shoes", "Blue-9", "Regular", "Picking", NOW + timedelta(hours=6), "Delhivery"],
    ["ORD-1003", "Meena R", "Cotton Kurti", "Maroon-M", "Priority", "Awaiting Stock", NOW + timedelta(minutes=45), "BlueDart"],
    ["ORD-1004", "Rahul P", "Laptop Stand", "Silver", "Regular", "Packed", NOW + timedelta(hours=8), "Delhivery"],
    ["ORD-1005", "Divya N", "Water Bottle", "1L-Black", "Regular", "Staging", NOW + timedelta(hours=2), "ShipRocket"],
    ["ORD-1006", "Karthik V", "Wireless Mouse", "White", "Priority", "Picking", NOW - timedelta(minutes=20), "BlueDart"],
    ["ORD-1007", "Sneha M", "Yoga Mat", "Purple", "Regular", "Processing", NOW + timedelta(hours=5), "Delhivery"],
    ["ORD-1008", "Vijay S", "T-Shirt", "Black-L", "Priority", "Packed", NOW + timedelta(hours=1, minutes=30), "ShipRocket"],
    ["ORD-1009", "Nisha P", "Phone Case", "iPhone 15-Clear", "Regular", "Picking", NOW + timedelta(hours=7), "Delhivery"],
    ["ORD-1010", "Suresh G", "Cotton Kurti", "Maroon-L", "Regular", "Awaiting Stock", NOW + timedelta(hours=4), "BlueDart"],
    ["ORD-1011", "Anitha R", "Bluetooth Speaker", "Black", "Priority", "Staging", NOW - timedelta(minutes=10), "ShipRocket"],
    ["ORD-1012", "Manoj T", "Running Shoes", "Black-10", "Regular", "Shipped", NOW + timedelta(days=1), "Delhivery"],
], columns=["Order ID", "Customer", "Product", "Variant", "Priority", "Status", "Ship By", "Courier"])

inventory = pd.DataFrame([
    ["P001", "Wireless Earbuds", "Black", 12, 3, 8, 5, "OK"],
    ["P002", "Running Shoes", "Blue-9", 4, 0, 6, 4, "OK"],
    ["P002", "Running Shoes", "Black-10", 1, 5, 4, 3, "OK"],
    ["P003", "Cotton Kurti", "Maroon-M", 0, 7, 5, 2, "Transfer needed"],
    ["P003", "Cotton Kurti", "Maroon-L", 1, 0, 4, 2, "Low stock"],
    ["P004", "Laptop Stand", "Silver", 7, 0, 5, 2, "OK"],
    ["P005", "Water Bottle", "1L-Black", 10, 2, 6, 4, "OK"],
    ["P006", "Wireless Mouse", "White", 2, 0, 5, 3, "Low stock"],
    ["P007", "Yoga Mat", "Purple", 8, 0, 5, 3, "OK"],
    ["P008", "T-Shirt", "Black-L", 6, 0, 5, 2, "OK"],
    ["P009", "Phone Case", "iPhone 15-Clear", 0, 8, 4, 3, "Transfer needed"],
    ["P010", "Bluetooth Speaker", "Black", 3, 0, 5, 2, "Low stock"],
], columns=["SKU", "Product", "Variant", "Main WH", "Second WH", "Today Demand", "Reorder Point", "Inventory Flag"])

# -----------------------------
# Helpers
# -----------------------------
def urgency(row):
    minutes = (row["Ship By"] - NOW).total_seconds() / 60
    if row["Status"] in ["Shipped"]:
        return "Complete"
    if minutes < 0:
        return "OVERDUE"
    if minutes <= 60:
        return "Due < 1h"
    if minutes <= 180:
        return "Due < 3h"
    return "On track"
def calculate_order_risk(row):
    minutes = (row["Ship By"] - NOW).total_seconds() / 60

    if row["Status"] == "Shipped":
        return pd.Series([0, "Low", "Order already shipped"])

    score = 0
    reasons = []

    if minutes < 0:
        score += 60
        reasons.append("Order is overdue")
    elif minutes <= 60:
        score += 45
        reasons.append("Shipping deadline is within 1 hour")
    elif minutes <= 180:
        score += 25
        reasons.append("Shipping deadline is within 3 hours")

    if row["Priority"] == "High":
        score += 20
        reasons.append("High priority order")

    if row["Status"] == "Awaiting Stock":
        score += 30
        reasons.append("Stock availability issue")

    score = min(score, 100)

    if score >= 60:
        level = "High"
    elif score >= 30:
        level = "Medium"
    else:
        level = "Low"

    reason = ", ".join(reasons) if reasons else "No immediate risk detected"

    return pd.Series([score, level, reason])

orders["Urgency"] = orders.apply(urgency, axis=1)
orders["Ship By Display"] = orders["Ship By"].dt.strftime("%d %b, %I:%M %p")
orders[["Risk Score", "Risk Level", "Risk Reason"]] = orders.apply(
    calculate_order_risk, axis=1
)

# -----------------------------
# Styling
# -----------------------------
st.markdown("""
<style>
.block-container {padding-top: 1.2rem; padding-bottom: 2rem;}
.main-title {font-size: 2rem; font-weight: 750; margin-bottom: 0.1rem;}
.subtitle {color: #6b7280; margin-bottom: 1rem;}
.card {padding: 14px 16px; border: 1px solid #e5e7eb; border-radius: 12px; background: white;}
.alert {padding: 10px 14px; border-radius: 9px; margin-bottom: 8px; border: 1px solid #e5e7eb;}
.small {font-size: 0.82rem; color: #6b7280;}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# Sidebar navigation
# -----------------------------
st.sidebar.title("📦 Fulfillment Hub")
st.sidebar.caption("XYZ Operations")
page = st.sidebar.radio("Navigate", ["Dashboard", "Orders", "Inventory", "Exceptions"])
st.sidebar.divider()
st.sidebar.caption("Demo data • 05 Oct 2026 • 10:00 AM")

# -----------------------------
# Header
# -----------------------------
st.markdown('<div class="main-title">Fulfillment Hub</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">One clear view of orders, inventory and operational exceptions.</div>', unsafe_allow_html=True)

if page == "Dashboard":
    st.subheader("Operational Overview")
    st.caption("Real-time view of order fulfilment performance and operational priorities.")
    total = len(orders)
    priority = int((orders["Priority"] == "Priority").sum())
    overdue = int((orders["Urgency"] == "OVERDUE").sum())
    blocked = int((orders["Status"] == "Awaiting Stock").sum())
    ready = int(orders["Status"].isin(["Packed", "Staging"]).sum())
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Orders today", total)
    c2.metric("Priority", priority)
    c3.metric("Overdue", overdue, delta=None)
    c4.metric("Blocked by stock", blocked)
    c5.metric("Ready / staged", ready)

    st.subheader("AI-Powered Order Risk Insights")

    high_risk = int((orders["Risk Level"] == "High").sum())
    medium_risk = int((orders["Risk Level"] == "Medium").sum())
    low_risk = int((orders["Risk Level"] == "Low").sum())

    r1, r2, r3 = st.columns(3)
    r1.metric("High Risk Orders", high_risk)
    r2.metric("Medium Risk Orders", medium_risk)
    r3.metric("Low Risk Orders", low_risk)
    st.subheader("Order Risk Analysis")

    risk_view = orders[
    ["Order ID", "Product", "Status", "Priority", "Urgency", "Risk Score", "Risk Level", "Risk Reason"]
].copy()

    def recommend_action(row):
        if row["Status"] == "Shipped":
            return "No action required"
        if row["Status"] == "Awaiting Stock":
            return "Check stock and arrange transfer"
        if row["Urgency"] == "OVERDUE":
            return "Escalate and contact courier"
        if row["Urgency"] == "Due < 1h":
            return "Prioritize packing and dispatch"
        if row["Priority"] == "Priority":
            return "Process as priority order"
        return "Monitor order progress"

    risk_view["Recommended Action"] = risk_view.apply(
        recommend_action, axis=1
    )

    risk_view = risk_view.sort_values(
        "Risk Score", ascending=False
    )

    risk_filter = st.selectbox(
        "Filter by Risk Level",
        ["All", "High", "Medium", "Low"]
    )

    if risk_filter != "All":
        risk_view = risk_view[risk_view["Risk Level"] == risk_filter]

    st.dataframe(risk_view, use_container_width=True, hide_index=True)

   
    st.subheader("Needs attention now")
    attention = orders[
        (orders["Urgency"].isin(["OVERDUE", "Due < 1h"])) |
        (orders["Status"] == "Awaiting Stock")
    ].copy()

    attention = attention.sort_values(
        ["Urgency", "Priority"], ascending=[True, True]
    )

    if attention.empty:
        st.success("No urgent exceptions.")
    else:
        display = attention[
            ["Order ID", "Product", "Variant", "Priority",
             "Status", "Urgency", "Ship By Display"]
        ]
        st.dataframe(display, use_container_width=True, hide_index=True)

    st.subheader("Smart Priority Action Queue")

    priority_queue = orders[
        orders["Risk Level"] == "High"
    ].copy()

    priority_queue["Recommended Action"] = priority_queue.apply(
        recommend_action, axis=1
    )

    priority_queue = priority_queue[
        ["Order ID", "Product", "Status", "Risk Score",
         "Risk Reason", "Recommended Action"]
    ]

    priority_queue = priority_queue.sort_values(
        "Risk Score", ascending=False
    )

    if priority_queue.empty:
        st.success("No high-risk orders currently.")
    else:
        st.dataframe(
            priority_queue,
            use_container_width=True,
            hide_index=True
        )

    st.subheader("Exception Assistant")
    st.caption("Select an order to investigate its operational issue.")

    selected_order_id = st.selectbox(
        "Select Order",
        orders["Order ID"].tolist(),
        key="exception_assistant_order"
    )

    selected_order = orders[
        orders["Order ID"] == selected_order_id
    ].iloc[0]

    if selected_order["Status"] == "Shipped":
        reason = "The order has already been shipped."
        action = "No action required."
        st.success("Order completed.")

    elif selected_order["Status"] == "Awaiting Stock":
        reason = "Stock availability issue."
        action = "Check warehouse stock and arrange transfer."
        st.warning("Stock exception detected.")

    elif selected_order["Urgency"] == "OVERDUE":
        reason = "Shipping deadline has passed."
        action = "Escalate the order and contact the courier."
        st.error("Overdue order detected.")

    elif selected_order["Urgency"] == "Due < 1h":
        reason = "Shipping deadline is within one hour."
        action = "Prioritize packing and dispatch."
        st.warning("Urgent order detected.")

    elif selected_order["Risk Level"] == "High":
        reason = selected_order["Risk Reason"]
        action = "Review and prioritize this order."
        st.warning("High-risk order detected.")

    else:
        reason = "No major exception detected."
        action = "Continue monitoring order progress."
        st.success("Order is on track.")

    st.write("**Order:**", selected_order_id)
    st.write("**Exception Reason:**", reason)
    st.write("**Recommended Action:**", action)

    if selected_order["Status"] == "Awaiting Stock":
        matching_stock = inventory[
            (inventory["Product"] == selected_order["Product"]) &
            (inventory["Variant"] == selected_order["Variant"])
        ]

        if not matching_stock.empty:
            stock = matching_stock.iloc[0]
            st.write("**Main Warehouse Stock:**", stock["Main WH"])
            st.write("**Secondary Warehouse Stock:**", stock["Second WH"])
    st.subheader("Exception Analytics Dashboard")

    total_exceptions = orders[
        (orders["Urgency"] == "OVERDUE") |
        (orders["Status"] == "Awaiting Stock") |
        (orders["Risk Level"] == "High")
    ]["Order ID"].nunique()

    overdue_count = int(
        (orders["Urgency"] == "OVERDUE").sum()
    )

    stock_blocked = int(
        (orders["Status"] == "Awaiting Stock").sum()
    )

    high_risk_count = int(
        (orders["Risk Level"] == "High").sum()
    )

    e1, e2, e3, e4 = st.columns(4)

    e1.metric("Total Exceptions", total_exceptions)
    e2.metric("Overdue Orders", overdue_count)
    e3.metric("Stock Blocked", stock_blocked)
    e4.metric("High Risk Orders", high_risk_count)
    st.subheader("Exception Details")

    exception_details = orders[
        (orders["Urgency"] == "OVERDUE") |
        (orders["Status"] == "Awaiting Stock") |
        (orders["Risk Level"] == "High")
    ].copy()

    def get_exception_action(row):
        if row["Status"] == "Awaiting Stock":
            return "Check stock and arrange warehouse transfer"
        elif row["Urgency"] == "OVERDUE":
            return "Escalate order and contact courier"
        else:
            return "Review and prioritize this order"

    exception_details["Recommended Action"] = (
        exception_details.apply(get_exception_action, axis=1)
    )

    st.dataframe(
        exception_details[
            [
                "Order ID",
                "Status",
                "Urgency",
                "Risk Level",
                "Risk Reason",
                "Recommended Action"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

   

    risk_counts = (
        orders["Risk Level"]
        .value_counts()
        .reindex(["High", "Medium", "Low"], fill_value=0)
    )

    st.bar_chart(risk_counts.to_frame(name="Number of Orders"))

    st.subheader("Exception Category Analysis")

    exception_categories = pd.Series({
        "Overdue Orders": overdue_count,
        "Stock Blocked": stock_blocked,
        "High Risk Orders": high_risk_count
    })

    st.bar_chart(exception_categories)

    left, right = st.columns([1.2, 1])
    with left:

        st.subheader("Order flow")
        flow = orders["Status"].value_counts().reindex(["Processing", "Picking", "Awaiting Stock", "Packed", "Staging", "Shipped"], fill_value=0)
        st.bar_chart(flow)
    with right:
        st.subheader("Priority order view")
        p = orders[orders["Priority"] == "Priority"][["Order ID", "Status", "Urgency", "Ship By Display"]]
        st.dataframe(p, use_container_width=True, hide_index=True)

    st.info("Design principle: the dashboard surfaces exceptions first so the small office team can act before a shipment is missed.")

elif page == "Orders":
    st.subheader("Order queue")
    f1, f2, f3 = st.columns(3)
    with f1:
        status_filter = st.multiselect("Status", sorted(orders["Status"].unique()), default=[])
    with f2:
        priority_filter = st.multiselect("Priority", ["Priority", "Regular"], default=[])
    with f3:
        search = st.text_input("Search order / product", placeholder="ORD-1001 or earbuds")

    filtered = orders.copy()
    if status_filter:
        filtered = filtered[filtered["Status"].isin(status_filter)]
    if priority_filter:
        filtered = filtered[filtered["Priority"].isin(priority_filter)]
    if search:
        mask = filtered.astype(str).apply(lambda col: col.str.contains(search, case=False, na=False)).any(axis=1)
        filtered = filtered[mask]

    filtered = filtered.sort_values(by=["Priority", "Ship By"], key=lambda s: s.map({"Priority": 0, "Regular": 1}) if s.name == "Priority" else s)
    st.dataframe(filtered[["Order ID", "Customer", "Product", "Variant", "Priority", "Status", "Urgency", "Ship By Display", "Courier"]], use_container_width=True, hide_index=True)

    st.subheader("How an order moves")
    st.caption("Received → Processing → Picking → Packing → Staging → Shipping")


elif page == "Inventory":
    st.subheader("Inventory control")
    st.subheader("Inventory Risk Intelligence")

    inventory_view = inventory.copy()

    def calculate_stock_risk(row):
        main_stock = row["Main WH"]
        secondary_stock = row["Second WH"]
        demand = row["Today Demand"]
        reorder_point = row["Reorder Point"]

        if main_stock < demand and secondary_stock == 0:
            return pd.Series(["Critical", 90, "Insufficient stock across warehouses"])
        elif main_stock < demand and secondary_stock > 0:
            return pd.Series(["High", 75, "Transfer required before picking"])
        elif main_stock <= reorder_point:
            return pd.Series(["Medium", 50, "Main warehouse stock at or below reorder point"])
        else:
            return pd.Series(["Low", 10, "Stock level is sufficient"])

    inventory_view[["Stock Risk", "Risk Score", "Risk Reason"]] = (
        inventory_view.apply(calculate_stock_risk, axis=1)
    )

    st.subheader("Inventory Filters")
    search_sku = st.text_input("Search Product / SKU")

    if search_sku:
        inventory_view = inventory_view[
            inventory_view["SKU"].astype(str).str.contains(
                search_sku, case=False, na=False
            )
        ]

    risk_filter = st.selectbox(
        "Filter by Stock Risk",
        ["All", "Critical", "High", "Medium", "Low"]
    )

    if risk_filter != "All":
        inventory_view = inventory_view[
            inventory_view["Stock Risk"] == risk_filter
        ]

    st.subheader("Smart Replenishment Recommendation")

    def recommend_replenishment(row):
        target_stock = row["Today Demand"] + row["Reorder Point"]

        transfer_qty = min(
            row["Second WH"],
            max(0, target_stock - row["Main WH"])
        )

        replenishment_qty = max(
            0,
            target_stock - row["Main WH"] - transfer_qty
        )

        if transfer_qty > 0 and replenishment_qty > 0:
            action = f"Transfer {transfer_qty} units and replenish {replenishment_qty} units"
        elif transfer_qty > 0:
            action = f"Transfer {transfer_qty} units from Secondary WH"
        elif replenishment_qty > 0:
            action = f"Replenish {replenishment_qty} units"
        else:
            action = "No action required"

        return pd.Series([
            target_stock,
            transfer_qty,
            replenishment_qty,
            action
        ])

    replenishment_results = inventory_view.apply(
        recommend_replenishment, axis=1
    )

    replenishment_results.columns = [
        "Target Stock",
        "Transfer Qty",
        "Replenishment Qty",
        "Next Action"
    ]

    inventory_view = pd.concat(
        [inventory_view, replenishment_results], axis=1
    )

    st.dataframe(
        inventory_view,
        use_container_width=True,
        hide_index=True
    )

    st.caption("Main warehouse is the shipping location. Secondary stock must be transferred before it can be picked.")

    a, b, c = st.columns(3)
    a.metric("SKUs tracked", len(inventory))
    b.metric("Transfer needed", int((inventory["Inventory Flag"] == "Transfer needed").sum()))
    c.metric("Low stock", int((inventory["Inventory Flag"] == "Low stock").sum()))

    st.dataframe(inventory, use_container_width=True, hide_index=True)

    st.subheader("Suggested stock actions")
    actions = inventory[inventory["Inventory Flag"] != "OK"].copy()

    if not actions.empty:
        for _, r in actions.iterrows():
            if r["Inventory Flag"] == "Transfer needed":
                st.warning(f"**{r['Product']} — {r['Variant']}**: move {min(r['Second WH'], max(1, r['Today Demand'] - r['Main WH']))} unit(s) from Secondary WH to Main WH before picking.")
            else:
                st.info(f"**{r['Product']} — {r['Variant']}**: main stock is {r['Main WH']} vs reorder point {r['Reorder Point']}. Monitor/replenish.")

elif page == "Exceptions":

    st.subheader("Exception queue")
    st.caption("A visible exception queue replaces informal reminders and makes ownership easier.")

    exceptions = []
    for _, r in orders.iterrows():
        if r["Urgency"] == "OVERDUE":
            exceptions.append([r["Order ID"], "Shipment deadline missed", "High", "Move to top of queue", r["Status"]])
        elif r["Urgency"] == "Due < 1h":
            exceptions.append([r["Order ID"], "Priority/deadline risk", "High", "Process immediately", r["Status"]])
        if r["Status"] == "Awaiting Stock":
            exceptions.append([r["Order ID"], "Stock unavailable in Main WH", "High", "Check secondary stock / transfer", r["Status"]])
        if r["Status"] == "Staging" and r["Urgency"] in ["OVERDUE", "Due < 1h"]:
            exceptions.append([r["Order ID"], "Courier pickup risk", "High", "Confirm pickup", r["Status"]])

    ex = pd.DataFrame(exceptions, columns=["Order ID", "Issue", "Severity", "Recommended Action", "Current Status"])
    severity_filter = st.selectbox(
        "Filter by Severity",
        ["All", "High", "Medium", "Low"]
    )

    if severity_filter != "All":
        ex = ex[ex["Severity"] == severity_filter]

    if ex.empty:
        st.success("No active exceptions.")
    else:
        st.dataframe(ex, use_container_width=True, hide_index=True)

    st.subheader("Operational rulebook")
    st.markdown("""
    - **Priority + due within 1 hour:** process before regular orders.
    - **Main WH stock = 0 + Secondary WH stock > 0:** create a transfer action.
    - **Awaiting Stock:** do not allow the order to proceed to packing until stock is confirmed.
    - **Packed/Staging + pickup risk:** confirm courier pickup before the deadline.
    - **Every exception is visible in one queue:** reduces reliance on memory or informal messages.
    """)