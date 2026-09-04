from skill_extractor import extract_skills
from skill_gap import calculate_skill_gap
from role_requirements import get_required_skills
from project_recommender import recommend_projects
from placement_predictor import predict_placement


# ============================================
# COMPLETE CAREER ANALYSIS
# ============================================

def analyze_student(resume_text, job_role, placement_data):

    # ----------------------------------------
    # 1. Extract skills from resume
    # ----------------------------------------

    student_skills = extract_skills(
        resume_text
    )

    # ----------------------------------------
    # 2. Skill gap analysis
    # ----------------------------------------

    skill_gap = calculate_skill_gap(
        student_skills,
        job_role
    )

    if skill_gap is None:
        return None

    # ----------------------------------------
    # 3. Get required skills for job role
    # ----------------------------------------

    required_df = get_required_skills(
        job_role
    )

    if required_df is None:
        return None

    # ----------------------------------------
    # 4. Project recommendations
    # ----------------------------------------

    projects = recommend_projects(
        skill_gap["recommended_skills"],
        required_df,
        job_role,
        top_n=3
    )

    # ----------------------------------------
    # 5. Placement prediction
    # ----------------------------------------

    placement = predict_placement(
        placement_data
    )

    # ----------------------------------------
    # Final result
    # ----------------------------------------

    return {

        "student_skills": student_skills,

        "skill_gap": skill_gap,

        "projects": projects,

        "placement": placement
    }


# ============================================
# TEST
# ============================================

if __name__ == "__main__":

    # ----------------------------------------
    # Sample Resume
    # ----------------------------------------

    resume_text = """

    I am a Data Science enthusiast with experience
    in Python, Pandas, NumPy, Scikit-learn and SQL.

    I have worked with AWS, Git, Docker and Power BI.

    I also have experience with Machine Learning
    and Data Analysis.

    """


    # ----------------------------------------
    # Target Job Role
    # ----------------------------------------

    job_role = "Data Scientist"


    # ----------------------------------------
    # Placement Information
    # ----------------------------------------

    placement_data = {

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


    # ----------------------------------------
    # Run Complete Analysis
    # ----------------------------------------

    result = analyze_student(

        resume_text,

        job_role,

        placement_data
    )


    # ----------------------------------------
    # Check Result
    # ----------------------------------------

    if result is None:

        print(
            "\nUnable to complete career analysis."
        )

        exit()


    # ========================================
    # DISPLAY CAREER READINESS REPORT
    # ========================================

    print("\n")
    print("========================================")
    print("        CAREER READINESS REPORT")
    print("========================================")


    # ----------------------------------------
    # Target Role
    # ----------------------------------------

    print(
        f"\nTarget Role: "
        f"{job_role}"
    )


    # ========================================
    # SKILLS DETECTED
    # ========================================

    print("\n----------------------------------------")
    print("SKILLS DETECTED FROM RESUME")
    print("----------------------------------------")

    for skill in result["student_skills"]:

        print(
            f"✓ {skill}"
        )


    # ========================================
    # SKILL GAP ANALYSIS
    # ========================================

    gap = result["skill_gap"]

    print("\n----------------------------------------")
    print("SKILL GAP ANALYSIS")
    print("----------------------------------------")

    print(
        f"\nSkill Match: "
        f"{gap['match_percentage']}%"
    )

    print(
        f"Readiness: "
        f"{gap['readiness']}"
    )


    # ----------------------------------------
    # Skills Already Have
    # ----------------------------------------

    print("\nSkills You Already Have:")

    for item in gap["matched_skills"]:

        print(
            f"✓ {item['skill']} "
            f"({item['priority']})"
        )


    # ----------------------------------------
    # Critical Skill Gaps
    # ----------------------------------------

    print("\nCritical Skill Gaps:")

    for skill in gap["missing_high"]:

        print(
            f"🔴 {skill}"
        )


    # ========================================
    # TOP 5 SKILLS
    # ========================================

    print("\n----------------------------------------")
    print("TOP 5 SKILLS TO IMPROVE")
    print("----------------------------------------")

    for index, skill in enumerate(

        gap["recommended_skills"],

        start=1

    ):

        print(
            f"{index}. {skill}"
        )


    # ========================================
    # PROJECT RECOMMENDATIONS
    # ========================================

    print("\n----------------------------------------")
    print("PROJECT RECOMMENDATIONS")
    print("----------------------------------------")


    projects = result["projects"]


    if not projects:

        print(
            "\nNo matching projects found."
        )

    else:

        for index, project in enumerate(

            projects,

            start=1

        ):

            print(
                f"\n{index}. "
                f"{project['project_title']}"
            )

            print(
                f"   Project ID: "
                f"{project['project_id']}"
            )

            print(
                f"   Description: "
                f"{project['description']}"
            )

            print(
                f"   Skills Covered: "
                f"{', '.join(project['matched_skills'])}"
            )

            print(
                f"   Skill Coverage: "
                f"{project['skill_match_count']}/"
                f"{len(gap['recommended_skills'])}"
            )

            print(
                f"   Recommendation Score: "
                f"{project['score']}"
            )

            print(
                f"   Difficulty: "
                f"{project['difficulty']}"
            )

            print(
                f"   Estimated Time: "
                f"{project['est_time_weeks']} week(s)"
            )

            print(
                f"   Target Roles: "
                f"{project['target_roles']}"
            )


    # ========================================
    # PLACEMENT PREDICTION
    # ========================================

    placement = result["placement"]

    print("\n----------------------------------------")
    print("PLACEMENT PREDICTION")
    print("----------------------------------------")

    print(
        f"\nPlacement Probability: "
        f"{placement['probability']}%"
    )

    print(
        f"Prediction: "
        f"{placement['prediction']}"
    )


    # ========================================
    # COMPLETED
    # ========================================

    print("\n========================================")
    print("          ANALYSIS COMPLETED")
    print("========================================")