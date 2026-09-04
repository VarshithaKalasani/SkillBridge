import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score
)

from xgboost import XGBClassifier


# ============================================
# LOAD DATASET
# ============================================

DATA_PATH = "datasets/placementdata.csv"

df = pd.read_csv(DATA_PATH)

print("\n================================")
print("     PLACEMENT MODEL TRAINING")
print("================================")

print(f"\nDataset Shape: {df.shape}")

print("\nPlacement Distribution:")
print(df["PlacementStatus"].value_counts())


# ============================================
# REMOVE ID COLUMN
# ============================================

df = df.drop(columns=["StudentID"])


# ============================================
# TARGET
# ============================================

X = df.drop(columns=["PlacementStatus"])

y = df["PlacementStatus"].map({
    "Placed": 1,
    "NotPlaced": 0
})


# ============================================
# CATEGORICAL AND NUMERICAL FEATURES
# ============================================

categorical_features = [
    "ExtracurricularActivities",
    "PlacementTraining"
]

numerical_features = [
    "CGPA",
    "Internships",
    "Projects",
    "Workshops/Certifications",
    "AptitudeTestScore",
    "SoftSkillsRating",
    "SSC_Marks",
    "HSC_Marks"
]


# ============================================
# PREPROCESSING
# ============================================

preprocessor = ColumnTransformer(

    transformers=[

        (
            "num",

            StandardScaler(),

            numerical_features
        ),

        (
            "cat",

            OneHotEncoder(
                handle_unknown="ignore"
            ),

            categorical_features
        )
    ]
)


# ============================================
# TRAIN / TEST SPLIT
# ============================================

X_train, X_test, y_train, y_test = train_test_split(

    X,
    y,

    test_size=0.20,

    random_state=42,

    stratify=y
)


print("\nTraining Set:", X_train.shape)
print("Testing Set :", X_test.shape)


# ============================================
# MODELS
# ============================================

models = {

    "Logistic Regression":

        LogisticRegression(
            max_iter=1000
        ),


    "Random Forest":

        RandomForestClassifier(
            n_estimators=300,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42
        ),


    "XGBoost":

        XGBClassifier(
            n_estimators=300,
            max_depth=4,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            eval_metric="logloss",
            random_state=42
        )
}


# ============================================
# TRAIN AND COMPARE
# ============================================

results = {}

trained_models = {}


for name, model in models.items():

    print("\n--------------------------------")
    print(f"Training: {name}")
    print("--------------------------------")

    pipeline = Pipeline(

        steps=[

            (
                "preprocessor",
                preprocessor
            ),

            (
                "model",
                model
            )
        ]
    )

    pipeline.fit(
        X_train,
        y_train
    )

    # Predictions

    y_pred = pipeline.predict(
        X_test
    )

    y_probability = pipeline.predict_proba(
        X_test
    )[:, 1]


    # Metrics

    accuracy = accuracy_score(
        y_test,
        y_pred
    )

    precision = precision_score(
        y_test,
        y_pred,
        zero_division=0
    )

    recall = recall_score(
        y_test,
        y_pred,
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        y_pred,
        zero_division=0
    )

    roc_auc = roc_auc_score(
        y_test,
        y_probability
    )


    results[name] = {

        "Accuracy": accuracy,

        "Precision": precision,

        "Recall": recall,

        "F1": f1,

        "ROC-AUC": roc_auc
    }


    trained_models[name] = pipeline


# ============================================
# DISPLAY RESULTS
# ============================================

print("\n\n================================")
print("       MODEL COMPARISON")
print("================================")

for name, metrics in results.items():

    print(f"\n{name}")

    print(
        f"Accuracy  : {metrics['Accuracy']:.4f}"
    )

    print(
        f"Precision : {metrics['Precision']:.4f}"
    )

    print(
        f"Recall    : {metrics['Recall']:.4f}"
    )

    print(
        f"F1 Score  : {metrics['F1']:.4f}"
    )

    print(
        f"ROC-AUC   : {metrics['ROC-AUC']:.4f}"
    )


# ============================================
# SELECT BEST MODEL
# ============================================

best_model_name = max(

    results,

    key=lambda name:
        results[name]["ROC-AUC"]
)


best_model = trained_models[
    best_model_name
]


print("\n================================")
print("       BEST MODEL")
print("================================")

print(
    f"\nSelected Model: {best_model_name}"
)

print(
    f"ROC-AUC: "
    f"{results[best_model_name]['ROC-AUC']:.4f}"
)

print(
    f"F1 Score: "
    f"{results[best_model_name]['F1']:.4f}"
)


# ============================================
# SAVE MODEL
# ============================================

joblib.dump(
    best_model,
    "placement_model.pkl"
)


# Save feature information

joblib.dump(
    {
        "numerical_features": numerical_features,
        "categorical_features": categorical_features
    },
    "feature_columns.pkl"
)


print("\n================================")
print("       MODEL SAVED")
print("================================")

print("\n✓ placement_model.pkl")
print("✓ feature_columns.pkl")

print("\nTraining completed successfully.")