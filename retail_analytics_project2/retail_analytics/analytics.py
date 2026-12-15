"""Pandas analytics for sales and inventory."""
import pandas as pd


def sales_summary(sales):
    if sales.empty:
        return {"orders": 0, "units": 0, "gross": 0.0, "discount": 0.0, "net": 0.0, "avg_order": 0.0,
                "first_date": None, "last_date": None}
    gross, net = float(sales["gross"].sum()), float(sales["revenue"].sum())
    return {"orders": int(len(sales)), "units": int(sales["quantity"].sum()), "gross": round(gross, 2),
            "discount": round(gross - net, 2), "net": round(net, 2), "avg_order": round(net / len(sales), 2),
            "first_date": sales["sale_date"].min().date().isoformat(),
            "last_date": sales["sale_date"].max().date().isoformat()}


def revenue_by_product(sales):
    cols = ["product_id", "product_name", "category", "units", "revenue"]
    if sales.empty:
        return pd.DataFrame(columns=cols)
    g = sales.groupby(["product_id", "product_name", "category"], as_index=False).agg(
        units=("quantity", "sum"), revenue=("revenue", "sum"))
    g["revenue"] = g["revenue"].round(2)
    return g.sort_values(["revenue", "units"], ascending=False).reset_index(drop=True)[cols]


def top_products(sales, n=5, by="revenue"):
    if by not in ("revenue", "units"):
        raise ValueError("by must be 'revenue' or 'units'")
    return revenue_by_product(sales).sort_values([by, "revenue"], ascending=False).head(n).reset_index(drop=True)


def revenue_by_category(sales):
    if sales.empty:
        return pd.DataFrame(columns=["category", "units", "revenue", "share_pct"])
    g = sales.groupby("category", as_index=False).agg(units=("quantity", "sum"), revenue=("revenue", "sum"))
    g["revenue"] = g["revenue"].round(2)
    g["share_pct"] = (100 * g["revenue"] / g["revenue"].sum()).round(2)
    return g.sort_values("revenue", ascending=False).reset_index(drop=True)


def monthly_revenue(sales, start=None, end=None):
    """Revenue, units and orders per month. Months with no sales are INCLUDED with zeros."""
    cols = ["month", "orders", "units", "revenue"]
    if sales.empty and start is None:
        return pd.DataFrame(columns=cols)
    s = sales.copy()
    s["month"] = s["sale_date"].dt.to_period("M")
    g = s.groupby("month").agg(orders=("sale_id", "count"), units=("quantity", "sum"), revenue=("revenue", "sum"))
    first = pd.Period(start, "M") if start else g.index.min()
    last = pd.Period(end, "M") if end else g.index.max()
    g = g.reindex(pd.period_range(first, last, freq="M"), fill_value=0)
    g["revenue"] = g["revenue"].round(2)
    out = g.reset_index().rename(columns={"index": "month"})
    out["month"] = out["month"].astype(str)
    return out[cols]


def low_stock(products, threshold=None):
    """Products whose stock is BELOW the reorder level.
    threshold=None uses each product's own reorder_level; otherwise one user-defined level for all."""
    if products.empty:
        return products.assign(reorder_at=[], shortfall=[])
    level = products["reorder_level"] if threshold is None else threshold
    out = products.assign(reorder_at=level)
    out = out[out["stock"] < out["reorder_at"]].copy()
    out["shortfall"] = out["reorder_at"] - out["stock"]
    return out.sort_values(["shortfall", "product_id"], ascending=[False, True]).reset_index(drop=True)


def inventory_value(products):
    if products.empty:
        return 0.0
    return round(float((products["price"] * products["stock"]).sum()), 2)


def unsold_products(products, sales):
    """Products that never appear in the sales data."""
    sold = set(sales["product_id"]) if not sales.empty else set()
    return products[~products["product_id"].isin(sold)].reset_index(drop=True)
