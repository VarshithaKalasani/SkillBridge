import pandas as pd
import re


# --------------------------------
# Load skill vocabulary
# --------------------------------

master_skills = pd.read_csv(
    "datasets/master_skill_vocabulary.csv"
)

aliases = pd.read_csv(
    "datasets/skill_aliases.csv"
)


# --------------------------------
# Normalize text
# --------------------------------

def normalize(text):
    """
    Converts text into a standard format
    so that different spellings can be compared.
    """

    text = str(text).lower()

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


# --------------------------------
# Build skill dictionary
# --------------------------------

skill_lookup = {}


# --------------------------------
# Add original canonical skills
# FIRST
# --------------------------------

for skill in master_skills["canonical_skill"]:

    skill = str(skill).strip()

    if skill:

        skill_lookup[
            normalize(skill)
        ] = skill


# --------------------------------
# Add aliases
# AFTER canonical skills
#
# Aliases get priority
# --------------------------------

for _, row in aliases.iterrows():

    alias = normalize(
        row["alias"]
    )

    canonical_skill = str(
        row["canonical_skill"]
    ).strip()

    if alias:

        skill_lookup[
            alias
        ] = canonical_skill


# --------------------------------
# Extract skills
# --------------------------------

def extract_skills(resume_text):

    resume_text = normalize(
        resume_text
    )

    detected_skills = set()


    # --------------------------------
    # Longest skills first
    # --------------------------------

    candidates = sorted(
        skill_lookup.items(),
        key=lambda x: len(x[0]),
        reverse=True
    )


    for skill_name, canonical_skill in candidates:

        if not skill_name:
            continue


        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(skill_name)
            + r"(?![a-z0-9])"
        )


        if re.search(
            pattern,
            resume_text
        ):

            detected_skills.add(
                canonical_skill
            )


    return sorted(
        detected_skills,
        key=str.lower
    )


# --------------------------------
# Test
# --------------------------------

if __name__ == "__main__":

    sample_resume = """

    I am a Data Science enthusiast with
    experience in Python, Pandas, NumPy,
    Scikit-learn and SQL.

    I have worked with AWS, Git, Docker
    and Power BI.

    I also have experience with Machine
    Learning and Data Analysis.

    """

    skills = extract_skills(
        sample_resume
    )


    print(
        "\nSkills detected:\n"
    )


    for skill in skills:

        print(
            "✓",
            skill
        )