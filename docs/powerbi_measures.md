# Power BI DAX Measures

Assume the imported monthly trend table is named `MonthlyTrend`.

## Total Complaints

```DAX
Total Complaints =
SUM(MonthlyTrend[complaints])
```

## Latest Complete Month Complaints

```DAX
Latest Complete Month Complaints =
VAR LatestMonth =
    MAX(MonthlyTrend[month])
RETURN
    CALCULATE(
        SUM(MonthlyTrend[complaints]),
        MonthlyTrend[month] = LatestMonth
    )
```

## MoM Growth %

```DAX
MoM Growth % =
VAR LatestMonth =
    MAX(MonthlyTrend[month])
RETURN
    CALCULATE(
        MAX(MonthlyTrend[mom_growth_rate]),
        MonthlyTrend[month] = LatestMonth
    )
```

## YoY Growth %

```DAX
YoY Growth % =
VAR LatestMonth =
    MAX(MonthlyTrend[month])
RETURN
    CALCULATE(
        MAX(MonthlyTrend[yoy_growth_rate]),
        MonthlyTrend[month] = LatestMonth
    )
```

## Timely Response %

```DAX
Timely Response % =
AVERAGE(MonthlyTrend[timely_response_rate])
```

## Complaint Share %

For a product-family table named `ProductFamily`:

```DAX
Complaint Share % =
DIVIDE(
    SUM(ProductFamily[complaints]),
    CALCULATE(
        SUM(ProductFamily[complaints]),
        ALL(ProductFamily[product_family])
    )
)
```

## Complaints per 100k

For the state table:

```DAX
Complaints per 100k =
SUM(StatePopulation[complaints_per_100k_last_12m])
```
