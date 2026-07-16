import pandas as pd
import numpy as np

def analyze_data(df: pd.DataFrame) -> dict:
    """
    Runs stats on a dataframe — missing values, duplicates, outliers (IQR),
    correlation, quality score, risk score, and basic recommendations.
    """
    rows = int(df.shape[0])
    cols = int(df.shape[1])
    col_names = list(df.columns)
    
    # 1. Data Types
    data_types = df.dtypes.astype(str).to_dict()
    
    # 2. Missing Values
    missing_dict = df.isnull().sum().to_dict()
    missing_values = {col: int(val) for col, val in missing_dict.items()}
    total_missing = int(sum(missing_values.values()))
    
    # 3. Duplicate Rows
    duplicate_rows = int(df.duplicated().sum())
    
    # 4. Numeric Columns
    numeric_df = df.select_dtypes(include=[np.number])
    numeric_cols = list(numeric_df.columns)
    
    # 5. Correlation Matrix
    correlation_matrix = {}
    if len(numeric_cols) > 1:
        corr_df = numeric_df.corr().fillna(0)
        correlation_matrix = {col: corr_df[col].to_dict() for col in corr_df.columns}
        
    # 6. Summary Statistics
    summary_stats = {}
    for col in df.columns:
        if col in numeric_cols:
            desc = df[col].describe()
            summary_stats[col] = {
                "mean": float(desc.get("mean", 0.0)) if not np.isnan(desc.get("mean")) else 0.0,
                "std": float(desc.get("std", 0.0)) if not np.isnan(desc.get("std")) else 0.0,
                "min": float(desc.get("min", 0.0)) if not np.isnan(desc.get("min")) else 0.0,
                "25%": float(desc.get("25%", 0.0)) if not np.isnan(desc.get("25%")) else 0.0,
                "50%": float(desc.get("50%", 0.0)) if not np.isnan(desc.get("50%")) else 0.0,
                "75%": float(desc.get("75%", 0.0)) if not np.isnan(desc.get("75%")) else 0.0,
                "max": float(desc.get("max", 0.0)) if not np.isnan(desc.get("max")) else 0.0
            }
        else:
            desc = df[col].astype(str).describe()
            summary_stats[col] = {
                "unique": int(desc.get("unique", 0)),
                "top": str(desc.get("top", "Unknown")),
                "freq": int(desc.get("freq", 0))
            }
            
    # 7. Outliers (IQR Method)
    outliers = {}
    total_outliers = 0
    for col in numeric_cols:
        col_data = df[col].dropna()
        if len(col_data) > 0:
            q1 = col_data.quantile(0.25)
            q3 = col_data.quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            col_outliers = col_data[(col_data < lower_bound) | (col_data > upper_bound)]
            outliers[col] = {
                "count": int(len(col_outliers)),
                "percentage": float(round((len(col_outliers) / len(col_data)) * 100, 2)) if len(col_data) > 0 else 0.0
            }
            total_outliers += len(col_outliers)
        else:
            outliers[col] = {"count": 0, "percentage": 0.0}
            
    # 8. Quality & Risk Scores
    missing_pct = (total_missing / (rows * cols)) * 100 if rows > 0 and cols > 0 else 0.0
    duplicate_pct = (duplicate_rows / rows) * 100 if rows > 0 else 0.0
    outlier_pct = (total_outliers / (len(numeric_cols) * rows)) * 100 if len(numeric_cols) > 0 and rows > 0 else 0.0
    
    quality_score = max(0.0, 100.0 - (missing_pct * 1.5) - (duplicate_pct * 1.0) - (outlier_pct * 0.5))
    risk_score = min(100.0, (missing_pct * 1.0) + (duplicate_pct * 0.8) + (outlier_pct * 1.2))
    
    # 9. Auto Recommendations
    recommendations = []
    if missing_pct > 5:
        recommendations.append(f"Impute or drop missing data. The dataset has {missing_pct:.2f}% missing cells.")
    if duplicate_pct > 2:
        recommendations.append(f"Remove duplicate records. Found {duplicate_rows} duplicate rows ({duplicate_pct:.2f}%).")
    for col, data in outliers.items():
        if data["percentage"] > 5:
            recommendations.append(f"Column '{col}' has high outlier percentage ({data['percentage']:.2f}%). Review data entry or apply scaling.")
            
    if not recommendations:
        recommendations.append("Data quality looks strong. No immediate cleanup actions recommended.")
        
    return {
        "rows": rows,
        "columns": cols,
        "column_names": col_names,
        "data_types": data_types,
        "missing_values": missing_values,
        "duplicate_rows": duplicate_rows,
        "quality_score": round(quality_score, 2),
        "risk_score": round(risk_score, 2),
        "summary_stats": summary_stats,
        "outliers": outliers,
        "correlation_matrix": correlation_matrix,
        "recommendations": recommendations
    }