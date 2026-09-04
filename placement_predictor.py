import pandas as pd
import joblib


# ============================================
# LOAD TRAINED MODEL
# ============================================

model = joblib.load(
    "placement_model.pkl"
)


# ============================================
# PREDICT PLACEMENT
# ============================================

def predict_placement(student_data):

    # Convert input into DataFrame
    student_df = pd.DataFrame(
        [student_data]
    )

    # Get probability
    probability = model.predict_proba(
        student_df
    )[0][1]

    # Prediction
    prediction = model.predict(
        student_df
    )[0]

    return {
        "probability": round(
            probability * 100,
            2
        ),

        "prediction": (
            "Likely to be Placed"
            if prediction == 1
            else "Needs Improvement"
        )
    }


# ============================================
# TEST
# ============================================

if __name__ == "__main__":

    # Sample student
    student = {

        "CGPA": 8.5,

        "Internships": 2,

        "Projects": 3,

        "Workshops/Certifications": 2,

        "AptitudeTestScore": 80,

        "SoftSkillsRating": 4,

        "ExtracurricularActivities": "Yes",

        "PlacementTraining": "Yes",

        "SSC_Marks": 85,

        "HSC_Marks": 82
    }


    result = predict_placement(
        student
    )


    print("\n================================")
    print("      PLACEMENT PREDICTION")
    print("================================")


    print(
        f"\nPlacement Probability: "
        f"{result['probability']}%"
    )


    print(
        f"\nPrediction: "
        f"{result['prediction']}"
    )