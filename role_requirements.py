import pandas as pd
import re


# ---------------------------------------
# Load datasets
# ---------------------------------------

role_skills = pd.read_csv(
    "datasets/role_skill_requirements.csv"
)

master_skills = pd.read_csv(
    "datasets/master_skill_vocabulary.csv"
)

aliases = pd.read_csv(
    "datasets/skill_aliases.csv"
)


# ---------------------------------------
# Normalize text
# ---------------------------------------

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


# ---------------------------------------
# Load canonical skills
# ---------------------------------------

canonical_skills = []

for skill in master_skills["canonical_skill"]:

    skill = str(skill).strip()

    if skill:
        canonical_skills.append(skill)


canonical_by_norm = {
    normalize(skill): skill
    for skill in canonical_skills
}


# ---------------------------------------
# Create skill lookup
# ---------------------------------------

skill_lookup = {}


# IMPORTANT:
# Load master skills FIRST
for skill in canonical_skills:

    normalized = normalize(skill)

    skill_lookup[normalized] = skill


# IMPORTANT:
# Load aliases AFTER master skills.
# This means aliases OVERRIDE the O*NET/master names.
for _, row in aliases.iterrows():

    alias = normalize(row["alias"])

    canonical = str(
        row["canonical_skill"]
    ).strip()

    skill_lookup[alias] = canonical


# ---------------------------------------
# Convert O*NET skill → canonical skill
# ---------------------------------------

def canonicalize_skill(skill):

    normalized = normalize(skill)


    # -----------------------------------
    # 1. Exact alias/canonical match
    # -----------------------------------

    if normalized in skill_lookup:

        return skill_lookup[normalized]


    # -----------------------------------
    # 2. Search aliases inside
    #    longer O*NET names
    # -----------------------------------

    for alias, canonical in sorted(
        skill_lookup.items(),
        key=lambda x: len(x[0]),
        reverse=True
    ):

        if len(alias) < 3:
            continue

        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(alias)
            + r"(?![a-z0-9])"
        )

        if re.search(
            pattern,
            normalized
        ):

            return canonical


    # -----------------------------------
    # 3. Search canonical skills
    #    inside longer names
    # -----------------------------------

    for canonical in sorted(
        canonical_skills,
        key=lambda x: len(
            normalize(x)
        ),
        reverse=True
    ):

        canonical_normalized = normalize(
            canonical
        )

        if len(canonical_normalized) < 3:
            continue

        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(canonical_normalized)
            + r"(?![a-z0-9])"
        )

        if re.search(
            pattern,
            normalized
        ):

            return canonical


    # -----------------------------------
    # 4. No mapping found
    # -----------------------------------

    return skill


# ---------------------------------------
# Get required skills
# ---------------------------------------

def get_required_skills(job_role):

    result = role_skills[
        role_skills["job_role"]
        .str.lower()
        == job_role.lower()
    ].copy()


    if result.empty:

        print(
            "Job role not found."
        )

        return None


    # Convert O*NET names
    # to canonical names
    result["canonical_skill"] = (
        result["skill"]
        .apply(canonicalize_skill)
    )


    # Remove duplicate skills
    result = result.drop_duplicates(
        subset=["canonical_skill"]
    )


    # Sort by priority score
    result = result.sort_values(
        by="priority_score",
        ascending=False
    )


    return result


# ---------------------------------------
# Test
# ---------------------------------------

if __name__ == "__main__":

    job_role = "Data Scientist"


    required = get_required_skills(
        job_role
    )


    if required is not None:

        print(
            "\nTarget Job Role:"
        )

        print(
            job_role
        )


        print(
            "\nRequired Skills:\n"
        )


        for _, row in required.iterrows():

            print(
                f"✓ {row['canonical_skill']} "
                f"({row['priority']})"
            )