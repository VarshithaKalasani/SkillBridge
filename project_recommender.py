import pandas as pd
import re

from skill_gap import calculate_skill_gap
from skill_extractor import extract_skills


# =======================================
# LOAD DATASETS
# =======================================

PROJECT_FILE = (
    "datasets/project_skill_mapping_master.csv"
)

MASTER_FILE = (
    "datasets/master_skill_vocabulary.csv"
)

ALIASES_FILE = (
    "datasets/skill_aliases.csv"
)


projects_df = pd.read_csv(PROJECT_FILE)
master_skills = pd.read_csv(MASTER_FILE)
aliases = pd.read_csv(ALIASES_FILE)


# =======================================
# PRIORITY WEIGHTS
# =======================================

PRIORITY_WEIGHTS = {
    "High": 3,
    "Medium": 2,
    "Low": 1
}


# =======================================
# NORMALIZE TEXT
# =======================================

def normalize(text):

    text = str(text).lower().strip()

    text = re.sub(
        r"[^a-z0-9+#./-]+",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# =======================================
# BUILD SKILL LOOKUP
# =======================================

skill_lookup = {}


# Add aliases

for _, row in aliases.iterrows():

    alias = normalize(
        row["alias"]
    )

    canonical = str(
        row["canonical_skill"]
    ).strip()

    if alias:

        skill_lookup[alias] = canonical


# Add canonical skills

for skill in master_skills[
    "canonical_skill"
]:

    skill = str(skill).strip()

    skill_lookup[
        normalize(skill)
    ] = skill


# =======================================
# CANONICALIZE SKILL
# =======================================

def canonicalize_skill(skill):

    normalized = normalize(skill)

    # Exact match
    if normalized in skill_lookup:

        return skill_lookup[
            normalized
        ]


    # Partial match
    candidates = sorted(
        skill_lookup.items(),
        key=lambda x: len(x[0]),
        reverse=True
    )


    for alias, canonical in candidates:

        if len(alias) < 3:
            continue

        if alias in normalized:

            return canonical


    return str(skill).strip()


# =======================================
# GET PROJECT SKILLS
# =======================================

def get_project_skills(skill_text):

    if pd.isna(skill_text):

        return []


    # Project dataset uses ;
    raw_skills = str(
        skill_text
    ).split(";")


    canonical_skills = []


    for skill in raw_skills:

        skill = skill.strip()

        if not skill:
            continue

        canonical = canonicalize_skill(
            skill
        )

        if canonical not in canonical_skills:

            canonical_skills.append(
                canonical
            )


    return canonical_skills


# =======================================
# RECOMMEND PROJECTS
# =======================================

def recommend_projects(
    missing_skills,
    required_df,
    job_role,
    top_n=3
):

    recommendations = []


    # -----------------------------------
    # Create priority dictionary
    # -----------------------------------

    skill_priority = {}


    for _, row in required_df.iterrows():

        canonical_skill = str(
            row["canonical_skill"]
        ).strip()

        skill_priority[
            canonical_skill.lower()
        ] = row["priority"]


    # -----------------------------------
    # Canonical missing skills
    # -----------------------------------

    missing_canonical = []

    for skill in missing_skills:

        canonical = canonicalize_skill(
            skill
        )

        if canonical not in missing_canonical:

            missing_canonical.append(
                canonical
            )


    # -----------------------------------
    # Check every project
    # -----------------------------------

    for _, project in projects_df.iterrows():

        project_skills = get_project_skills(
            project["skills_taught"]
        )


        # --------------------------------
        # Find missing skills covered
        # by this project
        # --------------------------------

        matched_skills = []


        for missing_skill in missing_canonical:

            for project_skill in project_skills:

                if normalize(
                    missing_skill
                ) == normalize(
                    project_skill
                ):

                    if missing_skill not in matched_skills:

                        matched_skills.append(
                            missing_skill
                        )

                    break


        # --------------------------------
        # Ignore projects that don't
        # cover any missing skill
        # --------------------------------

        if not matched_skills:

            continue


        # =================================
        # CALCULATE SCORE
        # =================================

        score = 0


        # ---------------------------------
        # Skill priority score
        # ---------------------------------

        priority_score = 0


        for skill in matched_skills:

            priority = skill_priority.get(
                skill.lower(),
                "Low"
            )

            priority_score += (
                PRIORITY_WEIGHTS.get(
                    priority,
                    1
                )
            )


        score += priority_score * 10


        # ---------------------------------
        # Number of skills covered
        # ---------------------------------

        coverage_score = (
            len(matched_skills) * 5
        )

        score += coverage_score


        # ---------------------------------
        # Job role match
        # ---------------------------------

        target_roles = normalize(
            project["target_roles"]
        )

        normalized_role = normalize(
            job_role
        )

        if normalized_role in target_roles:

            score += 15

            role_match = True

        else:

            role_match = False


        # ---------------------------------
        # Difficulty
        # ---------------------------------

        difficulty = str(
            project["difficulty"]
        ).lower()


        # Advanced projects get a small
        # bonus because they cover deeper
        # skills.

        if difficulty == "advanced":

            score += 3

        elif difficulty == "intermediate":

            score += 2

        else:

            score += 1


        # ---------------------------------
        # Store recommendation
        # ---------------------------------

        recommendations.append({

            "project_id":
                project["project_id"],

            "project_title":
                project["project_title"],

            "description":
                project["description"],

            "matched_skills":
                matched_skills,

            "skill_match_count":
                len(matched_skills),

            "target_roles":
                project["target_roles"],

            "role_match":
                role_match,

            "difficulty":
                project["difficulty"],

            "est_time_weeks":
                project["est_time_weeks"],

            "score":
                score

        })


    # ===================================
    # SORT
    # ===================================

    recommendations.sort(

        key=lambda x: (
            x["score"],
            x["skill_match_count"]
        ),

        reverse=True

    )


    # ===================================
    # RETURN TOP N
    # ===================================

    return recommendations[:top_n]


# =======================================
# TEST
# =======================================

if __name__ == "__main__":

    # -----------------------------------
    # Temporary resume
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
    # Extract skills
    # -----------------------------------

    student_skills = extract_skills(
        resume_text
    )


    # -----------------------------------
    # Job role
    # -----------------------------------

    job_role = "Data Scientist"


    # -----------------------------------
    # Calculate skill gap
    # -----------------------------------

    gap_result = calculate_skill_gap(
        student_skills,
        job_role
    )


    if gap_result is None:

        print(
            "Unable to calculate skill gap."
        )

        exit()


    # -----------------------------------
    # Get required skills dataframe
    # -----------------------------------

    required_df = (
        __import__(
            "role_requirements"
        )
        .get_required_skills(
            job_role
        )
    )


    # -----------------------------------
    # Top 5 missing skills
    # -----------------------------------

    top_missing_skills = (
        gap_result[
            "recommended_skills"
        ]
    )


    print(
        "\n================================"
    )

    print(
        "       PROJECT RECOMMENDATION"
    )

    print(
        "================================"
    )


    print(
        f"\nTarget Role: {job_role}"
    )


    print(
        "\nTop Skills You Should Improve:"
    )


    for index, skill in enumerate(
        top_missing_skills,
        start=1
    ):

        print(
            f"{index}. {skill}"
        )


    # -----------------------------------
    # Recommend projects
    # -----------------------------------

    recommendations = recommend_projects(

        top_missing_skills,

        required_df,

        job_role,

        top_n=3
    )


    print(
        "\n--------------------------------"
    )

    print(
        "Recommended Projects:"
    )

    print(
        "--------------------------------"
    )


    if not recommendations:

        print(
            "No matching projects found."
        )

    else:

        for index, project in enumerate(
            recommendations,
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
                f"   Skills Covered: "
                f"{', '.join(project['matched_skills'])}"
            )

            print(
                f"   Skill Coverage: "
                f"{project['skill_match_count']}/"
                f"{len(top_missing_skills)}"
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