from flask import Flask, request, jsonify
from flask_cors import CORS

from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity
)

from career_analysis import analyze_student
from role_requirements import get_required_skills

from database import (
    init_database,
    create_user,
    get_user_by_email,
    get_user_by_id,
    verify_password,
    save_analysis,
    get_user_analyses
)


# ============================================
# APP CONFIGURATION
# ============================================

app = Flask(__name__)

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": "http://localhost:5173"
        }
    }
)

app.config["JWT_SECRET_KEY"] = "skillbridge-secret-key-change-this"

jwt = JWTManager(app)


# ============================================
# INITIALIZE DATABASE
# ============================================

init_database()


# ============================================
# CHECK ROLE
# ============================================

def role_exists(job_role):

    required_df = get_required_skills(job_role)

    return (
        required_df is not None
        and not required_df.empty
    )


# ============================================
# HOME
# ============================================

@app.route("/", methods=["GET"])
def home():

    return jsonify({

        "status": "success",

        "message":
            "SkillBridge Placement API is running",

        "endpoint":
            "/api/analyze"

    })


# ============================================
# SIGN UP
# ============================================

@app.route(
    "/api/auth/register",
    methods=["POST"]
)
def register():

    try:

        data = request.get_json()

        name = data.get(
            "name",
            ""
        ).strip()

        email = data.get(
            "email",
            ""
        ).strip().lower()

        password = data.get(
            "password",
            ""
        )

        # ------------------------------------
        # Validation
        # ------------------------------------

        if not name:

            return jsonify({
                "status": "error",
                "message": "Name is required."
            }), 400

        if not email:

            return jsonify({
                "status": "error",
                "message": "Email is required."
            }), 400

        if not password:

            return jsonify({
                "status": "error",
                "message": "Password is required."
            }), 400

        if len(password) < 6:

            return jsonify({
                "status": "error",
                "message":
                    "Password must contain at least 6 characters."
            }), 400

        # ------------------------------------
        # Check existing user
        # ------------------------------------

        existing_user = get_user_by_email(email)

        if existing_user:

            return jsonify({
                "status": "error",
                "message":
                    "An account with this email already exists."
            }), 409

        # ------------------------------------
        # Create user
        # ------------------------------------

        user_id = create_user(
            name,
            email,
            password
        )

        if user_id is None:

            return jsonify({
                "status": "error",
                "message":
                    "Unable to create account."
            }), 500

        # ------------------------------------
        # Create JWT
        # ------------------------------------

        access_token = create_access_token(
            identity=str(user_id)
        )

        return jsonify({

            "status": "success",

            "message":
                "Account created successfully.",

            "token":
                access_token,

            "user": {

                "id": user_id,

                "name": name,

                "email": email

            }

        }), 201

    except Exception as e:

        print("REGISTER ERROR:", str(e))

        return jsonify({

            "status": "error",

            "message": str(e)

        }), 500


# ============================================
# LOGIN
# ============================================

@app.route(
    "/api/auth/login",
    methods=["POST"]
)
def login():

    try:

        data = request.get_json()

        email = data.get(
            "email",
            ""
        ).strip().lower()

        password = data.get(
            "password",
            ""
        )

        if not email or not password:

            return jsonify({

                "status": "error",

                "message":
                    "Email and password are required."

            }), 400

        # ------------------------------------
        # Find user
        # ------------------------------------

        user = get_user_by_email(email)

        if user is None:

            return jsonify({

                "status": "error",

                "message":
                    "Invalid email or password."

            }), 401

        # ------------------------------------
        # Verify password
        # ------------------------------------

        if not verify_password(
            password,
            user["password"]
        ):

            return jsonify({

                "status": "error",

                "message":
                    "Invalid email or password."

            }), 401

        # ------------------------------------
        # Create token
        # ------------------------------------

        access_token = create_access_token(
            identity=str(user["id"])
        )

        return jsonify({

            "status": "success",

            "message":
                "Login successful.",

            "token":
                access_token,

            "user": {

                "id":
                    user["id"],

                "name":
                    user["name"],

                "email":
                    user["email"]

            }

        })

    except Exception as e:

        print("LOGIN ERROR:", str(e))

        return jsonify({

            "status": "error",

            "message": str(e)

        }), 500


# ============================================
# CURRENT USER
# ============================================

@app.route(
    "/api/auth/me",
    methods=["GET"]
)
@jwt_required()
def current_user():

    try:

        user_id = get_jwt_identity()

        user = get_user_by_id(
            int(user_id)
        )

        if user is None:

            return jsonify({

                "status": "error",

                "message":
                    "User not found."

            }), 404

        return jsonify({

            "status": "success",

            "user": {

                "id":
                    user["id"],

                "name":
                    user["name"],

                "email":
                    user["email"]

            }

        })

    except Exception as e:

        return jsonify({

            "status": "error",

            "message": str(e)

        }), 500


# ============================================
# ANALYZE PLACEMENT
# ============================================

@app.route(
    "/api/analyze",
    methods=["POST"]
)
@jwt_required()
def analyze():

    try:

        user_id = get_jwt_identity()

        data = request.get_json()

        if not data:

            return jsonify({

                "status": "error",

                "message":
                    "No data received."

            }), 400

        # ------------------------------------
        # Input
        # ------------------------------------

        resume_text = data.get(
            "resume_text",
            ""
        ).strip()

        job_role = data.get(
            "job_role",
            ""
        ).strip()

        placement_data = data.get(
            "placement_data",
            {}
        )

        # ------------------------------------
        # Resume validation
        # ------------------------------------

        if not resume_text:

            return jsonify({

                "status": "error",

                "message":
                    "Please provide resume information."

            }), 400

        # ------------------------------------
        # Role validation
        # ------------------------------------

        if not job_role:

            return jsonify({

                "status": "error",

                "message":
                    "Please enter a target job role."

            }), 400

        # ------------------------------------
        # Check role
        # ------------------------------------

        if not role_exists(job_role):

            return jsonify({

                "status": "error",

                "message":
                    f"Job role '{job_role}' was not found "
                    "in the available role dataset."

            }), 404

        # ------------------------------------
        # Complete analysis
        # ------------------------------------

        result = analyze_student(

            resume_text,

            job_role,

            placement_data

        )

        if result is None:

            return jsonify({

                "status": "error",

                "message":
                    "Unable to analyze the information."

            }), 500

        # ------------------------------------
        # Extract values
        # ------------------------------------

        skill_gap = result["skill_gap"]

        placement = result["placement"]

        # ------------------------------------
        # Save analysis
        # ------------------------------------

        save_analysis(

            user_id=int(user_id),

            job_role=job_role,

            skill_match=
                skill_gap["match_percentage"],

            placement_probability=
                placement["probability"],

            readiness=
                skill_gap["readiness"],

            recommended_skills=
                ", ".join(
                    skill_gap["recommended_skills"]
                ),

            projects=
                ", ".join(
                    project["project_title"]
                    for project in result["projects"]
                )

        )

        # ------------------------------------
        # Return result
        # ------------------------------------

        return jsonify({

            "status": "success",

            "data": result

        })

    except Exception as e:

        print("ANALYSIS ERROR:", str(e))

        return jsonify({

            "status": "error",

            "message": str(e)

        }), 500


# ============================================
# ANALYSIS HISTORY
# ============================================

@app.route(
    "/api/history",
    methods=["GET"]
)
@jwt_required()
def history():

    try:

        user_id = get_jwt_identity()

        analyses = get_user_analyses(
            int(user_id)
        )

        history_data = []

        for analysis in analyses:

            history_data.append({

                "id":
                    analysis["id"],

                "job_role":
                    analysis["job_role"],

                "skill_match":
                    analysis["skill_match"],

                "placement_probability":
                    analysis["placement_probability"],

                "readiness":
                    analysis["readiness"],

                "recommended_skills":
                    analysis["recommended_skills"],

                "projects":
                    analysis["projects"],

                "created_at":
                    analysis["created_at"]

            })

        return jsonify({

            "status": "success",

            "history":
                history_data

        })

    except Exception as e:

        return jsonify({

            "status": "error",

            "message": str(e)

        }), 500


# ============================================
# RUN SERVER
# ============================================

if __name__ == "__main__":

    print("\n================================")
    print("       SKILLBRIDGE API")
    print("================================")

    print("\nServer starting...")

    print(
        "API: http://127.0.0.1:5000"
    )

    print(
        "Analysis: http://127.0.0.1:5000/api/analyze"
    )

    print(
        "History: http://127.0.0.1:5000/api/history"
    )

    app.run(

        debug=True,

        port=5000

    )