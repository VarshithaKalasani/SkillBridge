from skill_extractor import extract_skills
from role_requirements import get_required_skills


# ---------------------------------------
# Priority weights
# ---------------------------------------

PRIORITY_WEIGHTS = {
    "High": 3,
    "Medium": 2,
    "Low": 1
}


# ---------------------------------------
# Calculate Skill Gap
# ---------------------------------------

def calculate_skill_gap(student_skills, job_role):

    required_df = get_required_skills(job_role)

    if required_df is None:
        return None

    # -----------------------------------
    # Normalize student skills
    # -----------------------------------

    student_skills_normalized = {
        str(skill).strip().lower()
        for skill in student_skills
    }

    matched_skills = []
    missing_skills = []

    # -----------------------------------
    # Compare student skills
    # with required skills
    # -----------------------------------

    for _, row in required_df.iterrows():

        skill = row["canonical_skill"]
        priority = row["priority"]

        weight = PRIORITY_WEIGHTS.get(
            priority,
            1
        )

        if skill.strip().lower() in student_skills_normalized:

            matched_skills.append({
                "skill": skill,
                "priority": priority,
                "weight": weight
            })

        else:

            missing_skills.append({
                "skill": skill,
                "priority": priority,
                "weight": weight
            })


    # -----------------------------------
    # Calculate weighted score
    # -----------------------------------

    total_weight = (
        sum(
            item["weight"]
            for item in matched_skills
        )
        +
        sum(
            item["weight"]
            for item in missing_skills
        )
    )

    matched_weight = sum(
        item["weight"]
        for item in matched_skills
    )

    if total_weight > 0:

        match_percentage = (
            matched_weight / total_weight
        ) * 100

    else:

        match_percentage = 0


    # -----------------------------------
    # Missing skills by priority
    # -----------------------------------

    missing_high = [
        item["skill"]
        for item in missing_skills
        if item["priority"] == "High"
    ]

    missing_medium = [
        item["skill"]
        for item in missing_skills
        if item["priority"] == "Medium"
    ]

    missing_low = [
        item["skill"]
        for item in missing_skills
        if item["priority"] == "Low"
    ]


    # -----------------------------------
    # TOP 5 RECOMMENDED SKILLS
    # -----------------------------------
    #
    # High-priority missing skills are
    # considered first.
    #
    # If fewer than 5 High-priority
    # skills are available, Medium
    # priority skills fill the remaining
    # positions.
    # -----------------------------------

    recommended_skills = []

    # First: High priority
    for item in missing_skills:

        if item["priority"] == "High":

            recommended_skills.append(
                item["skill"]
            )

            if len(recommended_skills) == 5:
                break


    # Second: Medium priority
    if len(recommended_skills) < 5:

        for item in missing_skills:

            if item["priority"] == "Medium":

                if item["skill"] not in recommended_skills:

                    recommended_skills.append(
                        item["skill"]
                    )

                if len(recommended_skills) == 5:
                    break


    # -----------------------------------
    # Calculate readiness level
    # -----------------------------------

    if match_percentage >= 75:

        readiness = "Excellent"

    elif match_percentage >= 50:

        readiness = "Good"

    elif match_percentage >= 30:

        readiness = "Moderate"

    else:

        readiness = "Needs Improvement"


    # -----------------------------------
    # Return result
    # -----------------------------------

    return {

        "job_role": job_role,

        "student_skills": sorted(
            student_skills,
            key=str.lower
        ),

        "matched_skills": matched_skills,

        "missing_high": missing_high,

        "missing_medium": missing_medium,

        "missing_low": missing_low,

        "recommended_skills": recommended_skills,

        "match_percentage": round(
            match_percentage,
            2
        ),

        "readiness": readiness
    }


# =======================================
# TEST
# =======================================

if __name__ == "__main__":

    # -----------------------------------
    # Temporary resume text
    # -----------------------------------
    #
    # Later this will come from an actual
    # PDF/DOCX resume uploaded by the user.
    # -----------------------------------

    resume_text = """
    I am a Data Science enthusiast with
    experience in Python, Pandas, NumPy,
    Scikit-learn and SQL.

    I have worked with AWS, Git, Docker
    and Power BI.

    I also have experience with Machine
    Learning and Data Analysis.
    """


    # -----------------------------------
    # Extract skills from resume
    # -----------------------------------

    student_skills = extract_skills(
        resume_text
    )


    print(
        "\nSkills extracted from resume:\n"
    )

    for skill in student_skills:

        print(
            f"✓ {skill}"
        )


    # -----------------------------------
    # Target job role
    # -----------------------------------

    job_role = "Data Scientist"


    # -----------------------------------
    # Calculate skill gap
    # -----------------------------------

    result = calculate_skill_gap(
        student_skills,
        job_role
    )


    if result:

        print(
            "\n================================"
        )

        print(
            "       SKILL GAP ANALYSIS"
        )

        print(
            "================================"
        )


        print(
            f"\nTarget Role: "
            f"{result['job_role']}"
        )


        print(
            f"Skill Match: "
            f"{result['match_percentage']}%"
        )


        print(
            f"Readiness: "
            f"{result['readiness']}"
        )


        # --------------------------------
        # Skills already have
        # --------------------------------

        print(
            "\n--------------------------------"
        )

        print(
            "Skills You Already Have:"
        )

        print(
            "--------------------------------"
        )

        for item in result[
            "matched_skills"
        ]:

            print(
                f"✓ {item['skill']} "
                f"({item['priority']})"
            )


        # --------------------------------
        # Critical skill gaps
        # --------------------------------

        print(
            "\n--------------------------------"
        )

        print(
            "Critical Skill Gaps:"
        )

        print(
            "--------------------------------"
        )

        for skill in result[
            "missing_high"
        ]:

            print(
                f"🔴 {skill}"
            )


        # --------------------------------
        # TOP 5 recommendations
        # --------------------------------

        print(
            "\n--------------------------------"
        )

        print(
            "Top 5 Skills to Improve:"
        )

        print(
            "--------------------------------"
        )

        for index, skill in enumerate(
            result["recommended_skills"],
            start=1
        ):

            print(
                f"{index}. {skill}"
            )


        # --------------------------------
        # Optional / Advanced skills
        # --------------------------------

        print(
            "\n--------------------------------"
        )

        print(
            "Optional / Advanced Skills:"
        )

        print(
            "--------------------------------"
        )

        for skill in result[
            "missing_low"
        ][:5]:

            print(
                f"○ {skill}"
            )