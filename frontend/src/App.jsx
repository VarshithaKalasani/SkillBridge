import { useEffect, useState } from "react";
import axios from "axios";
import * as pdfjsLib from "pdfjs-dist";
import mammoth from "mammoth";
import "./App.css";

pdfjsLib.GlobalWorkerOptions.workerSrc = new URL(
  "pdfjs-dist/build/pdf.worker.mjs",
  import.meta.url
).toString();

const API_URL = "http://127.0.0.1:5000";
// DONUT CHART COMPONENT
function DonutChart({ title, value, description }) {
  const percentage = Math.min(
    100,
    Math.max(0, Number(value) || 0)
  );

  const radius = 65;
  const circumference = 2 * Math.PI * radius;
  const progress = (percentage / 100) * circumference;

  return (
    <div className="summary-card donut-card">
      <p>{title}</p>

      <div className="donut-chart">
        <svg viewBox="0 0 160 160">
          <circle
            className="donut-track"
            cx="80"
            cy="80"
            r={radius}
          />

          <circle
            className="donut-progress"
            cx="80"
            cy="80"
            r={radius}
            strokeDasharray={`${progress} ${circumference}`}
          />
        </svg>

        <div className="donut-value">
          {percentage.toFixed(1)}%
        </div>
      </div>

      <div className="donut-legend">
        <span className="legend-dot achieved"></span>
        Achieved

        <span className="legend-dot remaining"></span>
        Remaining
      </div>

      <small className="donut-description">
        {description}
      </small>
    </div>
  );
}

function App() {
  const [authMode, setAuthMode] = useState("login");
  const [user, setUser] = useState(null);

  const [token, setToken] = useState(
    localStorage.getItem("skillbridge_token") || ""
  );

  const [authForm, setAuthForm] = useState({
    name: "",
    email: "",
    password: "",
  });

  const [authLoading, setAuthLoading] = useState(false);
  const [authError, setAuthError] = useState("");

  const [resumeFile, setResumeFile] = useState(null);
  const [resumeText, setResumeText] = useState("");

  const [jobRole, setJobRole] = useState("");

  const [placementData, setPlacementData] = useState({
    CGPA: 8.5,
    Internships: 2,
    Projects: 3,
    "Workshops/Certifications": 2,
    AptitudeTestScore: 80,
    SoftSkillsRating: 4,
    ExtracurricularActivities: "Yes",
    PlacementTraining: "Yes",
    SSC_Marks: 85,
    HSC_Marks: 82,
  });

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const [history, setHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [historyError, setHistoryError] = useState("");

  // ============================================
  // CHECK EXISTING LOGIN
  // ============================================

  useEffect(() => {
    if (token) {
      getCurrentUser();
    }
  }, []);

  // ============================================
  // GET CURRENT USER
  // ============================================

  const getCurrentUser = async () => {
    try {
      const response = await axios.get(
        `${API_URL}/api/auth/me`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (response.data.status === "success") {
        setUser(response.data.user);
      }
    } catch (err) {
      localStorage.removeItem("skillbridge_token");
      setToken("");
      setUser(null);
    }
  };

  // ============================================
  // AUTH FORM CHANGE
  // ============================================

  const handleAuthChange = (e) => {
    setAuthForm({
      ...authForm,
      [e.target.name]: e.target.value,
    });
  };

  // ============================================
  // LOGIN / REGISTER
  // ============================================

  const handleAuthSubmit = async (e) => {
    e.preventDefault();

    setAuthLoading(true);
    setAuthError("");

    try {
      const endpoint =
        authMode === "login"
          ? "/api/auth/login"
          : "/api/auth/register";

      const payload =
        authMode === "login"
          ? {
              email: authForm.email,
              password: authForm.password,
            }
          : {
              name: authForm.name,
              email: authForm.email,
              password: authForm.password,
            };

      const response = await axios.post(
        `${API_URL}${endpoint}`,
        payload
      );

      if (response.data.status === "success") {
        const receivedToken = response.data.token;

        localStorage.setItem(
          "skillbridge_token",
          receivedToken
        );

        setToken(receivedToken);
        setUser(response.data.user);

        setAuthForm({
          name: "",
          email: "",
          password: "",
        });
      }
    } catch (err) {
      setAuthError(
        err.response?.data?.message ||
          "Unable to connect to the server."
      );
    } finally {
      setAuthLoading(false);
    }
  };

  // ============================================
  // LOGOUT
  // ============================================

  const logout = () => {
    localStorage.removeItem("skillbridge_token");

    setToken("");
    setUser(null);
    setResult(null);
    setHistory([]);

    setResumeFile(null);
    setResumeText("");
    setJobRole("");
  };

  // ============================================
  // EXTRACT TEXT FROM PDF
  // ============================================

  const extractPdfText = async (file) => {
    const arrayBuffer = await file.arrayBuffer();

    const pdf = await pdfjsLib.getDocument({
      data: arrayBuffer,
    }).promise;

    let text = "";

    for (
      let pageNumber = 1;
      pageNumber <= pdf.numPages;
      pageNumber++
    ) {
      const page = await pdf.getPage(pageNumber);

      const content = await page.getTextContent();

      const pageText = content.items
        .map((item) => item.str)
        .join(" ");

      text += pageText + "\n";
    }

    return text;
  };

  // ============================================
  // EXTRACT TEXT FROM DOCX
  // ============================================

  const extractDocxText = async (file) => {
    const arrayBuffer = await file.arrayBuffer();

    const result = await mammoth.extractRawText({
      arrayBuffer,
    });

    return result.value;
  };

  // ============================================
  // EXTRACT TEXT FROM TXT
  // ============================================

  const extractTxtText = async (file) => {
    return await file.text();
  };

  // ============================================
  // HANDLE RESUME UPLOAD
  // ============================================

  const handleResumeUpload = async (e) => {
    const file = e.target.files[0];

    if (!file) {
      return;
    }

    setError("");
    setResumeText("");
    setResumeFile(null);

    const allowedTypes = [
      "application/pdf",
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
      "text/plain",
    ];

    const extension = file.name
      .split(".")
      .pop()
      .toLowerCase();

    if (
      !allowedTypes.includes(file.type) &&
      !["pdf", "docx", "txt"].includes(extension)
    ) {
      setError(
        "Please upload a PDF, DOCX, or TXT resume."
      );

      return;
    }

    try {
      let extractedText = "";

      if (extension === "pdf") {
        extractedText = await extractPdfText(file);
      } else if (extension === "docx") {
        extractedText = await extractDocxText(file);
      } else {
        extractedText = await extractTxtText(file);
      }

      if (!extractedText.trim()) {
        setError(
          "Could not extract text from this resume. Please try another file."
        );

        return;
      }

      setResumeFile(file);
      setResumeText(extractedText);
    } catch (err) {
      console.error(err);

      setError(
        "Unable to read the resume file. Please try another PDF, DOCX, or TXT file."
      );
    }
  };

  // ============================================
  // UPDATE PLACEMENT DATA
  // ============================================

  const updatePlacementData = (field, value) => {
    setPlacementData({
      ...placementData,
      [field]: value,
    });
  };

  // ============================================
  // ANALYZE PLACEMENT
  // ============================================

  const analyzePlacement = async () => {
    setError("");
    setResult(null);

    if (!resumeFile || !resumeText.trim()) {
      setError("Please upload your resume first.");
      return;
    }

    if (!jobRole.trim()) {
      setError("Please enter a target job role.");
      return;
    }

    setLoading(true);

    try {
      const response = await axios.post(
        `${API_URL}/api/analyze`,
        {
          resume_text: resumeText,
          job_role: jobRole.trim(),
          placement_data: placementData,
        },
        {
          headers: {
            Authorization: `Bearer ${token}`,
            "Content-Type": "application/json",
          },
        }
      );

      if (response.data.status === "success") {
        setResult(response.data.data);

        setTimeout(() => {
          document
            .getElementById("results")
            ?.scrollIntoView({
              behavior: "smooth",
            });
        }, 200);

        // Refresh history after successful analysis
        loadHistory();
      }
    } catch (err) {
      console.error(err);

      if (err.response?.status === 401) {
        logout();

        setAuthError(
          "Your session has expired. Please login again."
        );

        return;
      }

      setError(
        err.response?.data?.message ||
          "Unable to analyze the placement information."
      );
    } finally {
      setLoading(false);
    }
  };

  // ============================================
  // LOAD HISTORY
  // ============================================

  const loadHistory = async () => {
    setHistoryLoading(true);
    setHistoryError("");

    try {
      const response = await axios.get(
        `${API_URL}/api/history`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (response.data.status === "success") {
        setHistory(response.data.history || []);
      }
    } catch (err) {
      console.error(err);

      if (err.response?.status === 401) {
        logout();
        return;
      }

      setHistoryError(
        err.response?.data?.message ||
          "Unable to load placement history."
      );
    } finally {
      setHistoryLoading(false);
    }
  };

  // ============================================
  // LOGIN / SIGNUP SCREEN
  // ============================================

  if (!user) {
    return (
      <div className="auth-page">

        <div className="auth-brand">
          Skill<span>Bridge</span>
        </div>

        <div className="auth-card">

          <div className="auth-header">

            <div className="auth-icon">
              SB
            </div>

            <h1>
              {authMode === "login"
                ? "Welcome Back"
                : "Create Your Account"}
            </h1>

            <p>
              {authMode === "login"
                ? "Login to continue with your placement analysis."
                : "Create an account to track your placement progress."}
            </p>

          </div>

          <form onSubmit={handleAuthSubmit}>

            {authMode === "register" && (
              <div className="form-field">

                <label>
                  Full Name
                </label>

                <input
                  type="text"
                  name="name"
                  value={authForm.name}
                  onChange={handleAuthChange}
                  placeholder="Enter your name"
                  required
                />

              </div>
            )}

            <div className="form-field">

              <label>
                Email Address
              </label>

              <input
                type="email"
                name="email"
                value={authForm.email}
                onChange={handleAuthChange}
                placeholder="Enter your email"
                required
              />

            </div>

            <div className="form-field">

              <label>
                Password
              </label>

              <input
                type="password"
                name="password"
                value={authForm.password}
                onChange={handleAuthChange}
                placeholder="Enter your password"
                required
              />

            </div>

            {authError && (
              <div className="auth-error">
                {authError}
              </div>
            )}

            <button
              type="submit"
              className="auth-button"
              disabled={authLoading}
            >
              {authLoading
                ? "Please wait..."
                : authMode === "login"
                ? "Login"
                : "Create Account"}
            </button>

          </form>

          <div className="auth-switch">

            {authMode === "login" ? (
              <>
                Don't have an account?

                <button
                  onClick={() => {
                    setAuthMode("register");
                    setAuthError("");
                  }}
                >
                  Sign Up
                </button>
              </>
            ) : (
              <>
                Already have an account?

                <button
                  onClick={() => {
                    setAuthMode("login");
                    setAuthError("");
                  }}
                >
                  Login
                </button>
              </>
            )}

          </div>

        </div>

        <p className="auth-footer">
          AI-powered placement readiness platform
        </p>

      </div>
    );
  }

  // ============================================
  // MAIN APPLICATION
  // ============================================

  return (
    <div className="app">

      {/* HEADER */}

      <header className="header">

        <div className="logo">
          Skill<span>Bridge</span>
        </div>

        <nav>

          <a href="#home">
            Home
          </a>

          <a href="#analysis">
            Placement Analysis
          </a>

          <a href="#results">
            Results
          </a>

          <a href="#history">
            History
          </a>

        </nav>

        <div className="user-area">

          <span className="user-name">
            {user.name}
          </span>

          <button
            className="logout-button"
            onClick={logout}
          >
            Logout
          </button>

        </div>

      </header>

      {/* HERO */}

      <section
        className="hero"
        id="home"
      >

        <div className="hero-content">

          <div className="badge">
            AI-Powered Placement Platform
          </div>

          <h1>
            Prepare Better.
            <br />
            <span>Get Placement Ready.</span>
          </h1>

          <p>
            Analyze your skills, identify important skill gaps,
            discover suitable projects, and understand your
            placement probability.
          </p>

          <a
            href="#analysis"
            className="hero-button"
          >
            Start Placement Analysis
          </a>

        </div>

      </section>

      {/* ANALYSIS */}

      <section
        className="analysis-section"
        id="analysis"
      >

        <div className="section-heading">

          <p className="small-title">
            PLACEMENT ANALYSIS
          </p>

          <h2>
            Check Your Placement Readiness
          </h2>

          <p>
            Upload your resume, enter your target role,
            and provide your placement information.
          </p>

        </div>

        <div className="analysis-card">

          {/* RESUME UPLOAD */}

          <div className="input-group">

            <label>
              Upload Resume
            </label>

            <div className="upload-box">

              <input
                type="file"
                accept=".pdf,.docx,.txt"
                onChange={handleResumeUpload}
              />

            </div>

            <p className="input-help">
              Supported formats: PDF, DOCX, TXT
            </p>

            {resumeFile && (
              <div className="uploaded-file">
                ✓ {resumeFile.name}
              </div>
            )}

            {resumeText && (
              <div className="resume-success">
                Resume text extracted successfully.
              </div>
            )}

          </div>

          {/* TARGET ROLE */}

          <div className="input-group">

            <label>
              Target Job Role
            </label>

            <input
              type="text"
              value={jobRole}
              onChange={(e) =>
                setJobRole(e.target.value)
              }
              placeholder="Example: Data Scientist"
            />

            <p className="input-help">
              Enter the role exactly as it appears in the role dataset.
            </p>

          </div>

          {/* PLACEMENT INFORMATION */}

          <div className="placement-inputs">

            <h3>
              Placement Information
            </h3>

            <div className="input-grid">

              <div className="field">

                <label>
                  CGPA
                </label>

                <input
                  type="number"
                  step="0.01"
                  min="0"
                  max="10"
                  value={placementData.CGPA}
                  onChange={(e) =>
                    updatePlacementData(
                      "CGPA",
                      Number(e.target.value)
                    )
                  }
                />

              </div>

              <div className="field">

                <label>
                  Internships
                </label>

                <input
                  type="number"
                  min="0"
                  value={placementData.Internships}
                  onChange={(e) =>
                    updatePlacementData(
                      "Internships",
                      Number(e.target.value)
                    )
                  }
                />

              </div>

              <div className="field">

                <label>
                  Projects
                </label>

                <input
                  type="number"
                  min="0"
                  value={placementData.Projects}
                  onChange={(e) =>
                    updatePlacementData(
                      "Projects",
                      Number(e.target.value)
                    )
                  }
                />

              </div>

              <div className="field">

                <label>
                  Aptitude Score
                </label>

                <input
                  type="number"
                  min="0"
                  max="100"
                  value={placementData.AptitudeTestScore}
                  onChange={(e) =>
                    updatePlacementData(
                      "AptitudeTestScore",
                      Number(e.target.value)
                    )
                  }
                />

              </div>

              <div className="field">

                <label>
                  Certifications / Workshops
                </label>

                <input
                  type="number"
                  min="0"
                  value={
                    placementData[
                      "Workshops/Certifications"
                    ]
                  }
                  onChange={(e) =>
                    updatePlacementData(
                      "Workshops/Certifications",
                      Number(e.target.value)
                    )
                  }
                />

              </div>

              <div className="field">

                <label>
                  Soft Skills Rating
                </label>

                <input
                  type="number"
                  min="1"
                  max="5"
                  value={placementData.SoftSkillsRating}
                  onChange={(e) =>
                    updatePlacementData(
                      "SoftSkillsRating",
                      Number(e.target.value)
                    )
                  }
                />

              </div>

              <div className="field">

                <label>
                  SSC Marks
                </label>

                <input
                  type="number"
                  min="0"
                  max="100"
                  value={placementData.SSC_Marks}
                  onChange={(e) =>
                    updatePlacementData(
                      "SSC_Marks",
                      Number(e.target.value)
                    )
                  }
                />

              </div>

              <div className="field">

                <label>
                  HSC Marks
                </label>

                <input
                  type="number"
                  min="0"
                  max="100"
                  value={placementData.HSC_Marks}
                  onChange={(e) =>
                    updatePlacementData(
                      "HSC_Marks",
                      Number(e.target.value)
                    )
                  }
                />

              </div>

              <div className="field">

                <label>
                  Extracurricular Activities
                </label>

                <select
                  value={
                    placementData.ExtracurricularActivities
                  }
                  onChange={(e) =>
                    updatePlacementData(
                      "ExtracurricularActivities",
                      e.target.value
                    )
                  }
                >

                  <option value="Yes">
                    Yes
                  </option>

                  <option value="No">
                    No
                  </option>

                </select>

              </div>

              <div className="field">

                <label>
                  Placement Training
                </label>

                <select
                  value={
                    placementData.PlacementTraining
                  }
                  onChange={(e) =>
                    updatePlacementData(
                      "PlacementTraining",
                      e.target.value
                    )
                  }
                >

                  <option value="Yes">
                    Yes
                  </option>

                  <option value="No">
                    No
                  </option>

                </select>

              </div>

            </div>

          </div>

          {/* ERROR */}

          {error && (
            <div className="error">
              {error}
            </div>
          )}

          {/* ANALYZE */}

          <button
            className="analyze-button"
            onClick={analyzePlacement}
            disabled={loading}
          >
            {loading
              ? "Analyzing Placement..."
              : "Analyze My Placement"}
          </button>

        </div>

      </section>

      {/* RESULTS */}

      {result && (
        <section
          className="results-section"
          id="results"
        >

          <div className="section-heading">

            <p className="small-title">
              ANALYSIS RESULTS
            </p>

            <h2>
              Placement Readiness Report
            </h2>

          </div>

          {/* SUMMARY */}


<div className="summary-grid">

  <DonutChart
    title="Skill Match"
    value={result.skill_gap.match_percentage}
    description="Your skills matched with the target job role."
  />

  <DonutChart
    title="Placement Probability"
    value={result.placement.probability}
    description="Your estimated probability of getting placed."
  />

  <div className="summary-card readiness-card">
    <p>Readiness</p>

    <div className="readiness-indicator">
      <span className="readiness-dot"></span>

      <h3>{result.skill_gap.readiness}</h3>
    </div>

    <small>
      Your current placement preparation level.
    </small>
  </div>

</div>
          {/* DETECTED SKILLS */}

          <div className="result-card">

            <h3>
              Skills Detected
            </h3>

            <div className="detected-skills">

              {result.student_skills.map(
                (skill) => (
                  <span
                    key={skill}
                    className="skill-tag"
                  >
                    {skill}
                  </span>
                )
              )}

            </div>

          </div>

          {/* TOP SKILLS */}

          <div className="result-card">

            <h3>
              Top 5 Skills to Improve
            </h3>

            <div className="skill-list">

              {result.skill_gap.recommended_skills.map(
                (skill, index) => (
                  <div
                    className="skill-item"
                    key={skill}
                  >

                    <span>
                      {index + 1}
                    </span>

                    <strong>
                      {skill}
                    </strong>

                  </div>
                )
              )}

            </div>

          </div>

          {/* PROJECTS */}

          <div
            className="result-card"
            id="projects"
          >

            <div className="project-heading">

              <div>

                <p className="small-title">
                  BUILD & IMPROVE
                </p>

                <h3>
                  Recommended Projects for Placement
                </h3>

                <p>
                  These projects are selected based on
                  your top skill gaps and target role.
                </p>

              </div>

            </div>

            <div className="project-grid">

              {result.projects.map(
                (project, index) => (
                  <div
                    className="project-card"
                    key={project.project_id}
                  >

                    <div className="project-top">

                      <span className="project-number">
                        {String(index + 1).padStart(
                          2,
                          "0"
                        )}
                      </span>

                      <span className="difficulty">
                        {project.difficulty}
                      </span>

                    </div>

                    <h4>
                      {project.project_title}
                    </h4>

                    <p>
                      {project.description}
                    </p>

                    <div className="project-skills">

                      {project.matched_skills?.map(
                        (skill) => (
                          <span
                            key={skill}
                          >
                            {skill}
                          </span>
                        )
                      )}

                    </div>

                    <div className="project-stats">

                      <div>

                        <span>
                          SKILLS
                        </span>

                        <strong>
                          {project.skill_match_count}
                        </strong>

                      </div>

                      <div>

                        <span>
                          SCORE
                        </span>

                        <strong>
                          {project.score}
                        </strong>

                      </div>

                      <div>

                        <span>
                          TIME
                        </span>

                        <strong>
                          {project.est_time_weeks} weeks
                        </strong>

                      </div>

                    </div>

                  </div>
                )
              )}

            </div>

          </div>

          {/* PLACEMENT RESULT */}

         {/* PLACEMENT RESULT */}

<div className="placement-result">

  <div className="placement-result-content">

    <p className="small-title">
      PLACEMENT PREDICTION
    </p>

    <h3>
      Your Placement Probability
    </h3>

    <DonutChart
      title="Placement Probability"
      value={result.placement.probability}
      description="Your estimated probability of getting placed."
    />

    <div className="prediction-badge">
      {result.placement.prediction}
    </div>

    <p className="prediction-text">
      This prediction is based on the
      academic and placement information
      provided during the analysis.
    </p>

  </div>

</div>
        </section>
      )}

      {/* HISTORY */}

      <section
        className="history-section"
        id="history"
      >

        <div className="section-heading">

          <p className="small-title">
            PLACEMENT HISTORY
          </p>

          <h2>
            Previous Placement Analyses
          </h2>

          <p>
            View your previous placement analysis results.
          </p>

        </div>

        <div className="history-card">

          <button
            className="history-button"
            onClick={loadHistory}
            disabled={historyLoading}
          >
            {historyLoading
              ? "Loading History..."
              : "Load Placement History"}
          </button>

          {historyError && (
            <div className="history-error">
              {historyError}
            </div>
          )}

          {history.length === 0 &&
            !historyLoading &&
            !historyError && (
              <div className="empty-history">

                <div className="empty-icon">
                  ↗
                </div>

                <h3>
                  No Previous Analyses
                </h3>

                <p>
                  Your completed placement analyses
                  will appear here.
                </p>

              </div>
            )}

          {history.length > 0 && (
            <div className="history-list">

              {history.map((item) => (
                <div
                  className="history-item"
                  key={item.id}
                >

                  <div className="history-main">

                    <span className="history-role">
                      {item.job_role}
                    </span>

                  </div>

                  <div className="history-stat">

                    <span>
                      Skill Match
                    </span>

                    <strong>
                      {item.skill_match}%
                    </strong>

                  </div>

                  <div className="history-stat">

                    <span>
                      Placement
                    </span>

                    <strong>
                      {item.placement_probability}%
                    </strong>

                  </div>

                  <div className="history-stat">

                    <span>
                      Readiness
                    </span>

                    <strong>
                      {item.readiness}
                    </strong>

                  </div>

                </div>
              ))}

            </div>
          )}

        </div>

      </section>

      {/* FOOTER */}

      <footer>

        <p>
          © 2026 SkillBridge
        </p>

        <p>
          AI-powered placement guidance
        </p>

      </footer>

    </div>
  );
}

export default App;