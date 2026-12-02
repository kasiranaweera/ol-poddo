# OL-Poddo — AI-Powered O/L Mathematics Learning & Misconception Detection Platform
> **Document Type:** System Plan & Technical Architecture  
> **Last Updated:** 2026-12-02  
> **Project:** OL-Poddo  
> **Repository Root:** `ol-poddo/` (`backend/` + `frontend/`)  
> **Initial Target Market:** Sri Lankan G.C.E. O/L students  
> **Initial Subject Focus:** Mathematics  
> **Primary Research Focus:** Context-aware student misconception detection and personalized learning recovery  
> **Database Platform:** Supabase-hosted PostgreSQL (database only — see Section 7.4)

---

## 1. Executive Summary

OL-Poddo will evolve from a free educational resource-sharing and collaborative learning platform into an **AI-powered O/L Mathematics learning and diagnostic platform** for Sri Lankan students.

The existing platform provides the foundation for this evolution:
- Student authentication and profiles.
- Grade and subject taxonomy.
- Sharing and browsing past papers, model papers, textbooks and study notes.
- Google Drive-backed document storage.
- English and Sinhala interface foundations.
- Backend community modules for resources, notes, forums and questions.

The updated platform will preserve and extend these capabilities. Its central learning workflow will allow students to answer mathematics questions, submit their working steps, receive feedback, and have the system analyze likely errors and misconceptions. It will then recommend relevant learning materials, targeted practice and examination preparation activities.

### 1.1 Product Vision

Build an intelligent mathematics learning environment that does more than mark answers correct or incorrect. It should help students understand:
1. What they answered incorrectly.
2. Where their working first became incorrect.
3. Which misconception may explain the error.
4. Which prerequisite concept may need revision.
5. Which lesson or practice activity can help.
6. Whether they have improved after the intervention.

### 1.2 Core Product Capabilities

| Capability | Description | Priority |
|---|---|---|
| Student learning profile | Tracks topic-level progress, attempts and learning history | P0 |
| Mathematics curriculum map | Organizes O/L topics, subtopics, skills and prerequisites | P0 |
| Question bank and practice | Topic-based questions with answer and working submission | P0 |
| Misconception detection | Identifies likely error patterns from student responses | P0 |
| Personalized learning materials | Recommends approved lessons, notes and examples | P0 |
| Past paper library | Year, medium, paper and topic-based discovery | P1 |
| Model paper practice | Timed and untimed examination simulations | P1 |
| Student analytics | Shows progress, weaknesses and improvement | P1 |
| Teacher analytics | Shows class-level learning gaps and student support needs | P2 |
| Handwriting recognition | Extracts handwritten mathematical working from images | P2 |
| AI learning assistant | Answers questions using approved curriculum resources | P2 |
| Parent reports and notifications | Shares progress summaries with authorized guardians | P3 |

### 1.3 Target Audience and Scope

- Primary product audience: Sri Lankan G.C.E. O/L students.
- Initial academic focus: Mathematics.
- Initial grade focus: Grades 10 and 11, with the curriculum structure designed to support prerequisite concepts from earlier grades where required.
- Languages: English initially, with Sinhala and Tamil support planned.
- Other subjects: Out of the initial AI MVP scope. The platform's existing general resource-sharing capabilities may continue to support other subjects.

The official current O/L Mathematics syllabus, learning outcomes, terminology and examination structure must be used as the authoritative curriculum source. Curriculum content should be versioned so future syllabus changes can be managed.

---

## 2. Product Principles and Learning Workflow

### 2.1 Core Learning Cycle

```text
Student selects a topic or assessment
                 |
                 v
       Student answers a question
                 |
                 v
    Capture answer and working steps
                 |
                 v
       Validate mathematical answer
                 |
                 v
     Analyze the student's solution
                 |
                 v
   Detect error and possible misconception
                 |
                 v
     Check evidence and confidence level
                 |
                 v
   Identify prerequisite knowledge gaps
                 |
                 v
 Recommend lesson, example and practice
                 |
                 v
       Student completes intervention
                 |
                 v
      Diagnostic reassessment
                 |
                 v
       Update learning profile
                 |
                 +------> Next learning cycle
```

Past papers and model papers must connect to this same cycle. An examination attempt should generate question-level learning evidence, not only a final mark.

### 2.2 Important Educational Principles

1. **Do not equate an incorrect answer with a confirmed misconception.** A wrong answer may result from calculation slips, misunderstood wording, incomplete working, guessing or a conceptual misunderstanding.
2. **Use evidence from working steps and repeated attempts.** Where evidence is insufficient, ask a diagnostic follow-up question.
3. **Show uncertainty.** Present a likely misconception and confidence/evidence level rather than claiming certainty.
4. **Teach before revealing.** Learning mode should guide students through reasoning instead of immediately displaying complete answers.
5. **Use curriculum-aligned content.** Generated explanations and questions must be checked against trusted source materials and answer schemes.
6. **Measure learning improvement.** Model accuracy alone does not demonstrate educational effectiveness.
7. **Keep teachers in the loop.** Teachers should be able to review, correct and validate detected misconceptions.

---

## 3. Existing System Baseline

This section records the known existing implementation from the previous system audit. These are existing capabilities, not claims that the new AI features are already implemented.

### 3.1 Current Architecture

- Backend: FastAPI REST API, SQLAlchemy ORM, JWT authentication and Google OAuth2.
- Frontend: React 18 + Vite SPA, Tailwind CSS and Radix UI primitives.
- Storage: Google Drive API v3 integration for uploaded educational documents.
- Database: local SQLite in development; production persistence is currently a critical gap. The target production database is Supabase-hosted PostgreSQL (see Section 7.4).
- Deployment: Vercel configuration for frontend and Python serverless backend.
- UI language foundation: English and Sinhala.
- Existing document domains: papers, textbooks and study notes.
- Existing backend-only community domains: resources, notes, forum posts/comments and questions/answers.

### 3.2 Existing Implemented Areas

| Area | Current State |
|---|---|
| Authentication | Registration, login, email verification, password reset flow and Google OAuth routes exist; contract gaps require fixing |
| User profiles | Basic profile endpoints and account UI exist |
| Grades and subjects | Models, endpoints and starter seed data exist |
| Papers | Upload, browse and management APIs/UI exist |
| Textbooks | Models, endpoints and resource browsing exist |
| Study notes | Document model, endpoints and browsing exist |
| Google Drive | Service-account storage integration exists, with production configuration work required |
| Community | Backend routes/models exist; frontend integration is incomplete |
| AI misconception detection | Not implemented |
| Mathematics question bank | Not implemented as a structured diagnostic question system |
| Learning paths and knowledge tracing | Not implemented |
| Examination simulator | Not implemented as the planned integrated assessment workflow |

### 3.3 Existing Repository Structure

The current repository is:

```text
ol-poddo/
├── README.md
├── SYSTEM_PLAN.md
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── vercel.json
│   ├── api/
│   ├── core/
│   ├── models/
│   ├── schemas/
│   ├── routes/
│   └── keys/
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── vercel.json
    └── src/
        ├── context/
        ├── services/
        ├── components/
        └── pages/
```

The current audit describes the detailed existing files, routes, frontend pages and known technical debt. Keep that audit history available in project documentation or version control when replacing this plan.

---

## 4. Updated System Architecture

### 4.1 Architecture Strategy

Keep the current decoupled frontend/backend architecture for the first implementation. Extend the existing FastAPI backend with clearly separated domain modules and an independently testable AI engine.

Do not introduce microservices, a message broker, a knowledge graph database or multiple model-serving services before the MVP requires them.

**Supabase usage decision:** Supabase is used **only as the managed PostgreSQL host**. The FastAPI backend remains the single authority for authentication, authorization, business logic and file storage. Supabase Auth, Supabase Storage, Realtime, Edge Functions and the Supabase client SDK are **not** used, and the frontend never connects to the database directly.

Recommended logical components:

1. Web application.
2. Core application API.
3. Learning and assessment domain.
4. AI inference and analysis module.
5. Background job processing for longer tasks.
6. Relational database.
7. Document and media storage.
8. Monitoring and evaluation.

### 4.2 High-Level Architecture

```mermaid
flowchart TB
    S["O/L Student"] --> FE["React / Vite Web Application"]
    T["Teacher / Content Admin"] --> FE
    FE --> API["FastAPI Application API"]

    API --> AUTH["Authentication & User Profiles"]
    API --> CURR["Curriculum & Question Bank"]
    API --> ASSESS["Practice & Examination Engine"]
    API --> CONTENT["Learning Materials & Paper Library"]
    API --> PROFILE["Student Learning Profile"]
    API --> AI["AI Analysis Interface"]

    AUTH --> DB[("PostgreSQL (Supabase-hosted)")]
    CURR --> DB
    ASSESS --> DB
    CONTENT --> DB
    PROFILE --> DB
    AI --> DB

    AI --> MATH["Math Answer / Working Analysis"]
    MATH --> DETECT["Misconception Detection"]
    DETECT --> ROOT["Prerequisite / Root-Cause Analysis"]
    ROOT --> TRACE["Knowledge Tracing"]
    TRACE --> REC["Learning Recommendation Engine"]
    REC --> CONTENT

    CONTENT --> STORE["Object / Document Storage"]
    API --> STORE
    AI --> JOBS["Background Worker (when required)"]
    JOBS --> AI
```

### 4.3 Recommended Technology Stack

| Layer | Initial Recommendation | Notes |
|---|---|---|
| Student and teacher frontend | Existing React 18 + Vite | Preserve existing application initially |
| UI | Existing Tailwind CSS + Radix UI | Extend current design system |
| Backend API | Existing FastAPI | Keep domain routers separated |
| ORM and validation | SQLAlchemy 2 + Pydantic 2 | Continue existing approach |
| Database | Supabase-hosted PostgreSQL (database only) | Replace production in-memory SQLite; connect from FastAPI via SQLAlchemy using the Supabase connection pooler/direct string |
| Migrations | Alembic | Required for schema evolution; run against Supabase's direct (or session-mode) connection, not the transaction pooler |
| AI/ML | Python, scikit-learn, PyTorch | Select model based on experiments |
| Mathematical parsing | SymPy + controlled expression parser | Use for symbolic validation where appropriate |
| OCR (future) | Evaluate TrOCR and math-specific recognition models | Do not assume general OCR can accurately parse mathematical notation |
| LLM (future) | Gemini or evaluated open-source model | Explanations only with curriculum-grounded context and validation |
| RAG (future) | pgvector (available as a PostgreSQL extension on Supabase) or a controlled retrieval pipeline | Use approved educational content |
| File storage | Google Drive (existing integration) | Supabase Storage is intentionally not used; evaluate S3-compatible storage later only if justified |
| Background jobs | Start with FastAPI background tasks for simple work; evaluate Celery + Redis for durable jobs | Do not add infrastructure without need |
| Deployment | Existing Vercel setup may remain for frontend; evaluate a persistent backend host | Database is hosted on Supabase; backend host must support reliable connections and background processing |
| Testing | pytest, HTTPX/TestClient, Vitest, React Testing Library | Add automated tests before major feature expansion |

---

## 5. Functional Modules

### 5.1 Module A — Authentication and Student Profiles

**Purpose:** Manage accounts and maintain a longitudinal learning profile.

Features:
- Email/password registration and login (handled by the FastAPI backend, not Supabase Auth).
- Google OAuth via the existing backend flow, after it is stabilized.
- Email verification and password recovery.
- Student profile and preferred language.
- Grade and examination information.
- Account privacy and consent settings.
- Role-based access for student, teacher, content manager and administrator.
- Parent/guardian access only where explicitly enabled and authorized.

Student profile data:
- Current grade and curriculum version.
- Preferred interface language.
- Topic and subtopic learning history.
- Assessment attempts and results.
- Detected and teacher-confirmed misconceptions.
- Completed learning activities.
- Current learning recommendations.

### 5.2 Module B — O/L Mathematics Curriculum Knowledge Map

**Purpose:** Represent the official curriculum as structured learning concepts.

Hierarchy:

```text
Curriculum Version
  └── Grade
       └── Subject: Mathematics
            └── Strand / Topic
                 └── Subtopic
                      └── Learning Outcome
                           ├── Required Skills
                           ├── Prerequisite Concepts
                           ├── Question Tags
                           ├── Misconception Tags
                           └── Learning Materials
```

Requirements:
- Import and maintain syllabus topics and learning outcomes.
- Store curriculum source, version and effective date.
- Define prerequisite relationships between concepts.
- Allow authorized content managers to update taxonomy.
- Link every question and learning material to one or more curriculum concepts.
- Support Sinhala, Tamil and English labels where available.

Do not invent the official syllabus taxonomy. Confirm it against the current official source before seeding production data.

### 5.3 Module C — Mathematics Question Bank

**Purpose:** Store reusable, curriculum-aligned questions and their expected solutions.

Question types:
- Multiple choice.
- Short answer.
- Numeric answer.
- Mathematical expression.
- Structured question with multiple parts.
- Step-by-step working submission.
- Diagram-based question (later phase).

Question metadata:
- Curriculum version.
- Topic and subtopic.
- Learning outcome.
- Question text and media.
- Language/medium.
- Difficulty level.
- Question type.
- Marks and marking criteria.
- Correct answer or accepted answer set.
- Expected solution steps.
- Misconception labels relevant to the question.
- Source and usage permissions.
- Review/approval status.

Question authoring requirements:
- Support mathematical notation rendering (e.g. KaTeX or MathJax).
- Keep question content separate from answer keys.
- Version questions and marking schemes.
- Support teacher/content-manager review.
- Record provenance for imported past-paper questions.

### 5.4 Module D — Practice and Assessment Engine

**Purpose:** Deliver structured learning practice and examinations.

Modes:

| Mode | Behaviour |
|---|---|
| Learning Mode | Untimed practice with hints and guided feedback |
| Practice Mode | Independent practice with feedback after submission |
| Examination Mode | Timed assessment with examination-style navigation and submission |

Features:
- Topic and subtopic selection.
- Difficulty selection.
- Question sets and quizzes.
- Answer and working-step submission.
- Auto-marking for supported objective/numeric question types.
- Teacher-reviewed marking for complex responses where necessary.
- Attempt history.
- Partial marks and marking criteria.
- Assessment timer and autosave.
- Question-level results.
- Misconception analysis after submission.
- Retake and targeted practice.

For structured Paper II-style responses, do not promise fully automated marking until the system has been validated against expert marking. Support teacher review and transparent marking criteria.

### 5.5 Module E — Student Misconception Detection Engine (Core AI Module)

**Purpose:** Identify likely mathematical misconceptions from answer content, working steps and student history.

#### Processing Pipeline

1. Receive question, curriculum tags and student response.
2. Normalize the input and parse mathematical expressions where possible.
3. Validate the final answer using deterministic mathematical checks when feasible.
4. Analyze working steps against valid solution paths.
5. Identify candidate error patterns.
6. Use a trained classifier or hybrid rules/model approach to rank likely misconceptions.
7. Check prior evidence and prerequisite knowledge.
8. Calculate confidence and determine whether more evidence is required.
9. Store prediction, evidence and model version.
10. Return student-appropriate feedback and recommended next action.

#### Misconception Taxonomy

Start with a controlled taxonomy. Example categories (to be validated by mathematics teachers):

| Topic | Candidate Misconception / Error |
|---|---|
| Fractions | Adding numerator and denominator directly |
| Fractions | Incorrect equivalent fraction construction |
| Fractions | Incorrect simplification |
| Integers | Incorrect sign handling |
| Algebra | Incorrect inverse operation |
| Algebra | Incorrect expansion of brackets |
| Algebra | Incorrect collection of like terms |
| Equations | Invalid transformation that does not preserve equality |
| Percentages | Confusing percentage amount with final value |
| Geometry | Incorrect use of angle relationships |
| Indices | Incorrect application of index laws |
| Statistics | Confusing mean, median and mode |

This is an initial taxonomy, not a claim that every category has been validated. Teachers and subject experts must review definitions, examples and labels.

#### Detection Output Contract

```json
{
  "question_id": "question-id",
  "attempt_id": "attempt-id",
  "analysis_status": "completed",
  "answer_status": "incorrect",
  "candidate_errors": [
    {
      "misconception_code": "ALG-INVERSE-OP",
      "label": "Incorrect application of inverse operations",
      "confidence": 0.82,
      "evidence": [
        "The constant term was moved without changing the operation."
      ],
      "requires_confirmation": true
    }
  ],
  "recommended_next_action": {
    "type": "diagnostic_question",
    "target_concept": "inverse_operations"
  },
  "model_version": "misconception-model-version"
}
```

The values are illustrative. The production API must use validated schemas and calibrated confidence values.

#### Important Safeguards

- A wrong final answer alone is insufficient to confirm a misconception.
- Separate arithmetic slips, transcription issues, incomplete answers and conceptual errors.
- Use an `unknown` or `insufficient_evidence` result when appropriate.
- Ask a follow-up diagnostic question when multiple causes are plausible.
- Retain the evidence that supports a prediction.
- Allow teacher correction and use reviewed labels for future model improvement.
- Do not expose internal model confidence as a definitive statement about a student's ability.

### 5.6 Module F — Root Cause and Prerequisite Analysis

**Purpose:** Identify whether a detected error may be connected to a prerequisite concept.

Example:

```text
Algebraic Equations
       |
       v
Inverse Operations
       |
       v
Integer Operations
       |
       v
Negative Number Understanding
```

If repeated evidence suggests difficulty with negative numbers, the system may recommend revising integer operations before continuing with more complex equations.

Implementation:
- Begin with curriculum prerequisite relationships stored in Supabase PostgreSQL.
- Use teacher-reviewed directed relationships.
- Traverse prerequisite links to identify possible foundational gaps.
- Combine graph evidence with assessment history.
- Do not infer a root cause solely from one downstream error.
- Consider Neo4j only if relationship queries become too complex for the relational model.

### 5.7 Module G — Knowledge Tracing and Student Mastery

**Purpose:** Estimate how a student's knowledge of a topic changes over multiple attempts.

Initial approach:
- Begin with transparent topic-level metrics and a Bayesian Knowledge Tracing (BKT) baseline.
- Evaluate Deep Knowledge Tracing (DKT), AKT or other models only when sufficient sequential student data is available.
- Track performance by learning outcome, not only broad topic.
- Consider question difficulty, attempt history and hints used.
- Keep mastery estimates separate from raw marks.

Possible student progress fields:
- Concept identifier.
- Estimated mastery.
- Evidence count.
- Last assessed date.
- Recent performance trend.
- Model/version used.
- Confidence or uncertainty.

Do not show arbitrary percentages as scientifically validated mastery. Define and validate how scores are calculated.

### 5.8 Module H — Personalized Learning Materials and Recovery

**Purpose:** Recommend suitable learning content based on identified knowledge gaps.

Content types:
- Structured text lessons.
- Worked examples.
- Revision notes.
- Formula sheets.
- Diagrams and illustrations.
- Teacher-approved videos.
- Interactive exercises.
- Diagnostic quizzes.

Recommendation sequence:
1. Identify target misconception or weak concept.
2. Check prerequisite concepts.
3. Select an approved lesson or worked example.
4. Provide a short guided explanation.
5. Assign targeted practice.
6. Conduct a diagnostic reassessment.
7. Update the student's learning profile.
8. Recommend the next activity.

Content management requirements:
- Link materials to curriculum concepts.
- Support English, Sinhala and Tamil metadata/content.
- Record content author, source and review status.
- Allow teachers to approve or withdraw material.
- Track student completion and feedback.

AI-generated explanations must be grounded in approved content, mathematically validated where possible, and clearly distinguished from teacher-approved materials.

### 5.9 Module I — Past Papers and Model Papers

**Purpose:** Provide examination preparation integrated with the diagnostic learning cycle.

Paper categories:
- Official past papers.
- School papers.
- Institution papers.
- Teacher-created model papers.
- Platform-generated practice papers (future phase).

Filters:
- Year.
- Medium.
- Paper number/type.
- Topic.
- Difficulty.
- Source.
- Availability of marking scheme.

Capabilities:
- Online paper attempt.
- Download/preview where permitted.
- Timed examination simulation.
- Autosave and submission.
- Marking scheme and worked solutions.
- Question-level topic mapping.
- Question-level marks and feedback.
- Misconception analysis from supported responses.
- Revision recommendations after completion.

Important:
- Preserve the existing document library and Google Drive integration initially.
- Add structured question records for papers that need online marking and analysis.
- A PDF-only paper cannot automatically provide reliable question-level diagnostics unless its questions, answer scheme and curriculum tags are structured.
- Verify copyright, licensing and permission before hosting or redistributing papers, model papers, marking schemes or third-party learning materials.

### 5.10 Module J — Model Paper and Adaptive Question Generation

**Purpose:** Generate practice sets that match curriculum coverage and student needs.

MVP:
- Select existing reviewed questions from the question bank.
- Apply topic, difficulty, marks and learning-outcome constraints.
- Create a balanced practice set using configurable rules.

Future AI generation:
- Generate candidate questions using an LLM or templates.
- Validate mathematical correctness with deterministic checks and test cases.
- Validate syllabus alignment.
- Generate and verify marking schemes.
- Require teacher/content-manager approval before publication.
- Record model version and generation provenance.

Do not publish unreviewed AI-generated examination questions as official or authoritative papers.

### 5.11 Module K — Student Analytics

Student dashboard:
- Overall activity summary.
- Topic/subtopic progress.
- Strong and developing concepts.
- Likely misconceptions and evidence.
- Recent assessment results.
- Learning path and next recommended action.
- Past-paper practice history.
- Improvement over time.

Analytics must explain the difference between:
- Raw assessment marks.
- Correctness rate.
- Estimated concept mastery.
- Confirmed or teacher-reviewed misconception.
- Model-predicted misconception.

### 5.12 Module L — Teacher and Content Administration

Teacher capabilities (later MVP expansion):
- View assigned students/classes.
- Review student attempts and working.
- Confirm or correct misconception labels.
- Assign topics, lessons and practice.
- View class-level misconception patterns.
- Track progress after interventions.

Content administrator capabilities:
- Manage curriculum versions and topic taxonomy.
- Manage questions and answer schemes.
- Manage misconception taxonomy.
- Manage learning materials.
- Review past-paper metadata and permissions.
- Approve generated questions and content.
- Manage user roles and audit logs.

---

## 6. AI/ML Strategy and Research Plan

### 6.1 Recommended Hybrid Approach

Do not rely on a single LLM to perform every task. Use deterministic mathematics tools, rules and trained models for their appropriate roles.

| Component | MVP Approach | Research / Advanced Approach |
|---|---|---|
| Expression validation | SymPy and controlled parser | More robust mathematical expression parsing |
| Step analysis | Expected-step patterns and teacher-authored rules | Sequence/transformer-based solution analysis |
| Misconception classification | Baseline rules + Random Forest/XGBoost | Fine-tuned Transformer or hybrid classifier |
| Knowledge tracing | BKT baseline | DKT, AKT or suitable sequential model |
| Prerequisite analysis | Curriculum graph in PostgreSQL | Probabilistic graph/advanced graph methods |
| Recommendation | Rules and content tags | Hybrid recommendation model |
| Explanation | Approved templates and lesson retrieval | RAG-grounded LLM explanation |
| Handwriting | Manual typed steps initially | Evaluate math OCR and handwriting models |

### 6.2 Model Development Sequence

1. Define a teacher-reviewed misconception taxonomy.
2. Build a question and solution-step dataset.
3. Collect student responses with appropriate consent and privacy safeguards.
4. Annotate error types and likely misconceptions with subject experts.
5. Measure inter-annotator agreement and resolve ambiguous labels.
6. Build rule-based and traditional ML baselines.
7. Train and evaluate candidate classifiers.
8. Calibrate confidence and define abstention thresholds.
9. Integrate the model behind a versioned API.
10. Run a controlled educational intervention study.

### 6.3 Research Contribution

Primary proposed research direction:

**Context-Aware Student Misconception Detection and Personalized Learning Recovery for O/L Mathematics.**

Potential research questions:
- Can question context and working steps improve misconception classification compared with final-answer-only approaches?
- Can the system distinguish conceptual misconceptions from arithmetic and procedural slips?
- Can prerequisite relationships improve identification of possible root causes?
- Can confidence-aware follow-up questions reduce false misconception predictions?
- Do misconception-specific interventions improve students' subsequent assessment performance compared with generic correctness feedback?

Potential contributions:
- Expert-reviewed O/L mathematics misconception taxonomy.
- Annotated student-response dataset (subject to consent and data governance).
- Context-aware misconception classification method.
- Evidence-aware root-cause analysis.
- Personalized intervention and reassessment workflow.
- Empirical evaluation of learning improvement.

Do not claim novelty until a literature review compares the proposed method with existing intelligent tutoring, error diagnosis, knowledge tracing and automated assessment research.

### 6.4 Dataset Design

Recommended dataset record:

| Field | Example |
|---|---|
| question_id | MATH-ALG-001 |
| curriculum_version | Approved syllabus version |
| topic_id | Algebra |
| subtopic_id | Linear equations |
| question_text | 2x + 5 = 15 |
| expected_answer | x = 5 |
| expected_steps | Structured expected solution |
| student_response | Student's submitted answer |
| student_steps | Submitted working steps |
| error_type | Procedural / arithmetic / conceptual / unknown |
| misconception_code | ALG-INVERSE-OP |
| annotation_status | Pending / reviewed / agreed |
| annotator_role | Mathematics teacher / expert |
| attempt_number | 1 |
| intervention_id | Lesson or exercise assigned |
| post_intervention_result | Subsequent assessment evidence |

Dataset requirements:
- Separate personal identifiers from research data.
- Use pseudonymous student IDs.
- Obtain required student/parental and institutional consent.
- Define retention and deletion policies.
- Keep train/validation/test splits student-independent where appropriate to prevent leakage.
- Preserve annotation provenance and disagreement.
- Do not treat synthetic or LLM-generated labels as expert ground truth.

### 6.5 Evaluation Metrics

**Model evaluation**
- Precision, recall and macro F1 per misconception category.
- Confusion matrix.
- Top-k candidate accuracy where multiple causes are plausible.
- Calibration metrics such as Expected Calibration Error.
- Abstention/unknown rate and false-positive rate.
- Performance by topic and language.

**Learning effectiveness**
- Pre-test/post-test score change.
- Misconception correction rate using validated reassessment.
- Retention after a defined interval.
- Improvement by topic and learning outcome.
- Comparison with generic feedback or conventional practice.
- Student and teacher usability feedback.

**System performance**
- API latency.
- AI inference latency.
- Assessment submission reliability.
- Background job success/failure.
- Storage and database availability.

---

## 7. Updated Database Design

Use PostgreSQL, hosted on Supabase, as the production database. Introduce new models through Alembic migrations; do not rely on `create_all()` as the production schema migration strategy.

### 7.1 Existing Domains to Preserve

- Users and authentication tokens.
- Grades and subjects.
- Papers, textbooks and study notes.
- Resources, likes and comments.
- Notes and study materials.
- Forum posts and comments.
- Questions and answers.

Review and consolidate overlapping document/resource models before adding more content entities.

### 7.2 New Learning Domain Entities

| Entity / Table | Purpose |
|---|---|
| `curriculum_versions` | Versioned official curriculum |
| `curriculum_topics` | Topic and subtopic hierarchy |
| `learning_outcomes` | Curriculum outcomes/skills |
| `concept_prerequisites` | Directed prerequisite relationships |
| `question_bank` | Structured mathematics questions |
| `question_parts` | Multi-part question structure |
| `question_steps` | Expected solution steps |
| `question_tags` | Topic, skill and misconception mapping |
| `misconception_taxonomy` | Reviewed misconception definitions |
| `student_attempts` | Assessment and practice attempts |
| `student_responses` | Final answers and submitted working |
| `response_analysis` | Versioned analysis output and evidence |
| `detected_misconceptions` | Candidate and reviewed student misconceptions |
| `learning_materials` | Lessons, notes, examples and videos |
| `learning_material_concepts` | Link materials to concepts |
| `learning_paths` | Personalized learning sequences |
| `learning_path_items` | Activities within a learning path |
| `student_concept_mastery` | Estimated knowledge/mastery state |
| `assessments` | Quizzes, practice sets and examinations |
| `assessment_questions` | Questions assigned to an assessment |
| `assessment_results` | Overall assessment result |
| `past_papers` | Paper metadata and document reference |
| `model_papers` | Model paper metadata |
| `marking_schemes` | Structured marking criteria |
| `teacher_reviews` | Human review and correction of AI analysis |
| `model_versions` | AI model metadata and deployment version |
| `audit_logs` | Important administrative and review actions |

### 7.3 Data Relationship Principles

- Every question should reference a curriculum version and relevant concepts.
- Every response should reference the question, student and attempt.
- Every analysis should reference the exact response and model version.
- A detected misconception should retain evidence and confidence.
- Teacher-confirmed labels must be distinguishable from model predictions.
- Learning activities should be linked to the concept or misconception they address.
- Mastery estimates should retain update timestamps and model/calculation version.
- Past-paper documents and structured online questions should be linked but stored as distinct entities.

### 7.4 Supabase PostgreSQL Usage Policy

Supabase is used purely as a managed PostgreSQL provider.

**Used:**
- Hosted PostgreSQL database, backups and dashboard/SQL tooling.
- PostgreSQL extensions as needed (e.g. `pgvector` for future RAG).
- Connection pooling provided with the project.

**Not used:**
- Supabase Auth (authentication stays in the FastAPI backend with JWT/Google OAuth).
- Supabase Storage (documents stay in Google Drive).
- Supabase Realtime, Edge Functions and the `supabase-js` client.
- Direct database access from the frontend.

**Connection rules:**
- Backend connects with SQLAlchemy using `DATABASE_URL` from environment variables, with SSL required.
- Use the **direct or session-mode connection** for Alembic migrations.
- Use the **pooler connection** for the running API, especially on serverless hosts. In transaction-pooling mode, disable prepared statements and use conservative pool settings (e.g. `NullPool` or a small pool) for serverless deployments.
- Use a dedicated, least-privilege database role for the application where practical; do not use the project's owner credentials in the running API.
- Never expose the database password, service-role key or connection string to the frontend.

**Security rules:**
- Supabase exposes a Data API (PostgREST) over the `public` schema by default. Because all access goes through FastAPI, either disable the Data API for this project or enable Row Level Security on every table with no permissive anon/authenticated policies, so tables cannot be read through the Supabase API keys.
- Student answers, working steps and learning profiles are sensitive data about minors; apply the privacy and retention rules in Section 10.
- Choose the Supabase project region with latency to users and data-governance requirements in mind, and verify it before storing real student data.

**Operational rules:**
- Confirm the plan's backup, point-in-time recovery, connection limit and pausing/inactivity behaviour before production. Free-tier projects may have limits that are unsuitable for a live student platform; verify current Supabase terms.
- Keep separate Supabase projects (or databases) for development, staging and production.
- Keep Alembic migrations as the only way schema changes reach staging and production; avoid ad-hoc edits in the Supabase dashboard.

---

## 8. Proposed API Structure

Keep the existing `/api` base prefix and use versioned route groups where practical. Avoid duplicate route ownership and ambiguous overlapping endpoints.

Example target API groups:

| Domain | Example Routes |
|---|---|
| Auth | `/api/auth/*` |
| User profile | `/api/users/*` |
| Curriculum | `/api/curriculum/versions`, `/api/curriculum/topics` |
| Questions | `/api/questions`, `/api/questions/{id}` |
| Practice | `/api/practice/sessions`, `/api/practice/attempts` |
| Assessments | `/api/assessments`, `/api/assessments/{id}/submit` |
| Analysis | `/api/ai/attempts/{id}/analysis` |
| Misconceptions | `/api/students/me/misconceptions` |
| Learning materials | `/api/learning-materials` |
| Learning paths | `/api/students/me/learning-path` |
| Progress | `/api/students/me/progress` |
| Past papers | `/api/past-papers` |
| Model papers | `/api/model-papers` |
| Teacher review | `/api/teacher/reviews/*` |
| Admin content | `/api/admin/curriculum/*`, `/api/admin/questions/*` |

API design requirements:
- Use Pydantic request/response schemas.
- Enforce ownership and role-based authorization.
- Paginate question, paper and attempt history endpoints.
- Validate uploaded file type and size.
- Use idempotency or safe retry patterns for assessment submission.
- Keep AI inference endpoints separate from normal CRUD endpoints.
- Do not expose answer keys before assessment submission where prohibited.
- Record model version and analysis status.

---

## 9. Frontend Application Structure

Preserve the current React/Vite application initially and organize new features by domain.

Proposed routes:

| Route | Access | Purpose |
|---|---|---|
| `/` | Public | Platform landing page |
| `/resources` | Public | Existing resource library |
| `/resources/papers/:id` | Public | Paper detail/preview |
| `/login` | Public | Login |
| `/register` | Public | Registration |
| `/dashboard` | Student | Learning overview |
| `/learn/mathematics` | Student | Mathematics topic map |
| `/learn/mathematics/:topicId` | Student | Topic and learning materials |
| `/practice` | Student | Practice selection |
| `/practice/session/:id` | Student | Answer questions |
| `/assessments` | Student | Available assessments |
| `/assessments/:id` | Student | Assessment instructions |
| `/assessments/:id/attempt` | Student | Examination interface |
| `/results/:attemptId` | Student | Results and feedback |
| `/misconceptions` | Student | Learning issues and explanations |
| `/learning-path` | Student | Personalized learning path |
| `/past-papers` | Student/Public as configured | Past-paper library |
| `/model-papers` | Student | Model paper library |
| `/progress` | Student | Learning analytics |
| `/teacher/dashboard` | Teacher | Class overview |
| `/teacher/students/:id` | Teacher | Student learning profile |
| `/teacher/reviews` | Teacher | Review AI analysis |
| `/admin/curriculum` | Admin/Content Manager | Curriculum management |
| `/admin/questions` | Admin/Content Manager | Question bank management |
| `/admin/content` | Admin/Content Manager | Learning material management |

Route names are proposed. Reconcile them with the existing router and current UI before implementation.

### 9.1 Student Dashboard

Show:
- Continue learning.
- Current learning path.
- Topic progress.
- Recommended practice.
- Recent assessments.
- Past-paper practice.
- Learning activity summary.

### 9.2 Topic Learning Page

Show:
- Topic overview and learning outcomes.
- Prerequisite concepts.
- Lessons and worked examples.
- Practice questions.
- Topic assessment.
- Progress and identified learning gaps.

### 9.3 Answer Submission Experience

For MVP:
- Render mathematical notation.
- Support numeric, text and structured answer input.
- Allow students to enter solution steps in separate fields.
- Save draft responses where appropriate.
- Display hints and feedback according to learning mode.

Future:
- Upload handwritten answer image.
- Crop/rotate and confirm extracted expressions.
- Allow student correction of OCR output before analysis.

---

## 10. Security, Privacy and Responsible AI

The platform serves school-age learners. Privacy and safety must be part of the initial design.

Requirements:
- Use secure password hashing and short-lived access tokens with refresh-token rotation/revocation.
- Enforce role-based permissions and resource ownership.
- Restrict administrative routes.
- Validate and scan uploaded files.
- Store secrets only in environment/secret management services.
- Use HTTPS in production.
- Apply rate limits to authentication, upload and AI endpoints.
- Keep audit logs for content approvals and teacher review.
- Collect only student information required for the service.
- Use pseudonymous identifiers for research datasets.
- Define consent, retention, export and deletion workflows.
- Do not use identifiable student data for model training without an appropriate legal basis and explicit required consent.
- Avoid public leaderboards that expose sensitive academic performance.
- Ensure AI feedback is respectful and does not label students as unintelligent or incapable.
- Provide a way to report incorrect AI feedback.
- Make teacher review available for uncertain or high-impact decisions.

---

## 11. Production Readiness and Existing Technical Debt

The existing audit identified critical issues that must be resolved before relying on the current platform for student data and AI features.

### 11.1 P0 — Resolve Before New Production Learning Features

1. Replace production in-memory SQLite with Supabase-hosted persistent PostgreSQL.
2. Read `DATABASE_URL` and other configuration from environment variables.
3. Add Alembic migrations (run against the Supabase direct/session connection).
4. Fix document upload stream exhaustion and missing `medium` form field.
5. Consolidate duplicate paper/textbook routes and broken Google Drive URL helper calls.
6. Align account, password-reset and token-refresh frontend/backend contracts.
7. Fix document detail routing for papers, textbooks and study notes.
8. Add ownership and permission rules for uploaded documents.
9. Fix Vercel SPA deep-link routing if Vercel remains the frontend host.
10. Remove unauthenticated curriculum taxonomy mutations.
11. Configure production secrets and Google Drive credentials safely.
12. Add automated backend and frontend tests.

### 11.2 P1 — Resolve During Core Platform Stabilization

- Fix nested forms and upload error handling.
- Correct static and unwired navigation.
- Replace hardcoded resource counts and recent uploads with API data.
- Complete English/Sinhala language coverage and plan Tamil support.
- Add pagination and filtering for document discovery.
- Standardize API error contracts and frontend API clients.
- Replace print diagnostics with structured logging.
- Add rate limiting and upload validation.
- Review unused and legacy code.

Do not build the AI learning platform on top of unresolved persistence, authentication, upload and authorization defects.

---

## 12. Phased Implementation Roadmap

### Phase 0 — Existing Platform Stabilization

**Goal:** Make the current OL-Poddo foundation reliable.

Tasks:
- Fix P0 API/frontend integration bugs.
- Provision Supabase PostgreSQL (database only) and connect the backend via environment-based `DATABASE_URL`.
- Configure pooled runtime connections and direct connections for migrations.
- Disable the Supabase Data API or enable Row Level Security on all tables.
- Add Alembic.
- Fix file upload and Google Drive integration.
- Align authentication and account APIs.
- Add authorization and role checks.
- Add backend and frontend automated tests.
- Verify deployment and environment configuration.

Deliverables:
- Stable authentication.
- Reliable persistent database.
- Working resource library and uploads.
- Tested API contracts.
- Deployment baseline.

### Phase 1 — O/L Mathematics Curriculum and Content Foundation

**Goal:** Create the trusted academic foundation.

Tasks:
- Obtain and review the current official O/L Mathematics syllabus.
- Define curriculum version, topics, subtopics and learning outcomes.
- Map prerequisite concepts with mathematics teachers.
- Define the initial misconception taxonomy.
- Design question and solution-step schema.
- Create content authoring and review workflow.
- Import a small, reviewed initial question set.
- Map approved learning materials to concepts.

Deliverables:
- Versioned curriculum knowledge map.
- Teacher-reviewed misconception taxonomy.
- Structured question bank.
- Initial approved learning materials.

### Phase 2 — Student Learning and Assessment MVP

**Goal:** Allow students to learn, answer and track progress.

Tasks:
- Student dashboard and learning profile.
- Mathematics topic navigation.
- Learning material pages.
- Question bank browsing.
- Learning, practice and examination modes.
- Text/numeric/structured answer submission.
- Attempt history and basic marking.
- Topic-level performance metrics.

Deliverables:
- Working O/L Mathematics learning platform.
- Question practice workflow.
- Student progress tracking.

### Phase 3 — Misconception Detection Research MVP

**Goal:** Develop and validate the core research model.

Tasks:
- Build annotated response dataset.
- Define annotation guidelines.
- Obtain teacher/expert labels.
- Implement deterministic mathematical validation.
- Build rule-based baseline.
- Train and evaluate traditional ML baselines.
- Evaluate context-aware and step-aware model approaches.
- Add confidence calibration and unknown/abstention handling.
- Build versioned inference API.
- Store evidence and model version for each prediction.
- Add teacher review and correction.

Deliverables:
- Initial misconception detection model.
- Evaluation report and baseline comparisons.
- Versioned AI analysis API.
- Teacher-reviewed prediction workflow.

### Phase 4 — Personalized Learning Recovery

**Goal:** Connect diagnosis to measurable learning improvement.

Tasks:
- Implement prerequisite graph in PostgreSQL.
- Build topic mastery estimation baseline.
- Recommend approved lessons and worked examples.
- Generate targeted practice sets from reviewed questions.
- Add diagnostic follow-up questions.
- Reassess after interventions.
- Update student learning profile.
- Track misconception recurrence and correction.

Deliverables:
- Personalized learning paths.
- Evidence-aware root-cause suggestions.
- Reassessment and improvement tracking.

### Phase 5 — Past Papers and Model Paper Experience

**Goal:** Make examination preparation part of the diagnostic workflow.

Tasks:
- Improve past-paper metadata and filters.
- Store year, medium, paper type and source.
- Add marking-scheme records.
- Structure selected papers into question-level records.
- Build timed examination interface.
- Add autosave and submission.
- Map questions to curriculum topics.
- Show question-level performance.
- Generate revision recommendations from paper results.
- Add reviewed model-paper sets.

Deliverables:
- Past-paper library.
- Online examination simulator.
- Question-level diagnostics.
- Model-paper practice.

### Phase 6 — Advanced AI and Teacher Platform

**Goal:** Improve accessibility, model capability and classroom use.

Tasks:
- Evaluate handwriting and mathematical OCR.
- Add student correction of extracted expressions.
- Add Sinhala/Tamil educational content and response support.
- Add RAG-based learning assistant grounded in approved content.
- Evaluate advanced knowledge tracing.
- Add teacher class dashboard and review workflows.
- Add AI-assisted question generation with mandatory validation.
- Add parent reports if justified and consented.

Deliverables:
- Advanced multimodal answer input.
- Multilingual learning support.
- Teacher analytics.
- Advanced AI learning assistant.

### Phase 7 — Educational Evaluation and Scale

Tasks:
- Conduct usability testing with students and teachers.
- Run a controlled pre-test/post-test study.
- Compare personalized feedback with generic feedback.
- Evaluate misconception correction and retention.
- Review bias and performance across topics and languages.
- Optimize API and inference latency.
- Add monitoring, backups and disaster recovery.
- Prepare research paper and product launch readiness review.

Deliverables:
- Educational effectiveness report.
- Research paper results.
- Production readiness assessment.
- Scalable release.

---

## 13. MVP Definition and Scope Control

### 13.1 MVP Target

- Target: Sri Lankan G.C.E. O/L students.
- Initial grades: 10–11, with prerequisite concepts included where needed.
- Subject: Mathematics.
- Input: Typed answers and structured working steps.
- Language: English-first MVP; Sinhala/Tamil support designed into data models and UI.
- Content: Teacher-reviewed lessons and questions.
- AI: Rule-based and baseline ML misconception analysis.
- Platform: Responsive web application.

### 13.2 MVP Features

| Feature | MVP Status |
|---|---|
| Registration and login | Required |
| Student profile | Required |
| O/L Mathematics curriculum map | Required |
| Topic/subtopic learning pages | Required |
| Structured question bank | Required |
| Text and numeric answers | Required |
| Step-by-step working input | Required |
| Basic marking and validation | Required |
| Initial misconception categories | Required |
| Evidence/confidence-aware feedback | Required |
| Learning material recommendations | Required |
| Topic practice | Required |
| Attempt history | Required |
| Basic topic progress | Required |
| Past-paper document library | Existing foundation; stabilize |
| Structured online past-paper examination | Later MVP increment |
| Model-paper generator | Future |
| Handwriting OCR | Future |
| Full AI chatbot | Future |
| Teacher analytics | Future increment |

### 13.3 Explicitly Out of Initial MVP Scope

- All-subject misconception detection.
- Fully automated marking of every structured examination answer.
- Guaranteed root-cause identification from a single response.
- Automatic publication of AI-generated model papers.
- Real-time handwriting recognition.
- Advanced knowledge tracing without sufficient data.
- Parent portal and mobile applications.
- Complex microservices or a separate graph database.

---

## 14. Testing and Quality Assurance

### Backend
- Authentication and authorization tests.
- Curriculum and question CRUD tests.
- Attempt creation/submission tests.
- Marking and scoring tests.
- AI analysis contract tests.
- Ownership and teacher-review permission tests.
- Upload and document access tests.
- Database migration tests.

### AI/ML
- Unit tests for mathematical validators.
- Dataset schema and label validation.
- Student-independent data split checks.
- Baseline comparison tests.
- Per-category precision/recall/F1.
- Calibration and abstention tests.
- Regression test set for known misconception examples.
- Teacher review of false positives and false negatives.
- Model version compatibility tests.

### Frontend
- Authentication flow tests.
- Topic navigation tests.
- Question rendering and mathematical notation tests.
- Answer submission and autosave tests.
- Assessment timer/submission tests.
- Feedback and learning-path tests.
- Responsive and accessibility tests.
- English/Sinhala/Tamil localization tests as supported.

### End-to-End
- Student registers and selects Mathematics.
- Student completes a diagnostic assessment.
- System analyzes answers.
- Student receives a recommended lesson.
- Student completes targeted practice.
- System reassesses and updates progress.
- Student completes a past-paper/model-paper attempt.
- Teacher reviews an uncertain AI prediction.

---

## 15. Monitoring and Operational Requirements

Monitor:
- API availability and latency.
- Database connections and query performance.
- Upload failures and storage usage.
- Assessment submission failures.
- AI inference latency and error rates.
- Model prediction distribution and unknown rate.
- Misconception correction and teacher override rates.
- Background job failures.
- Security and authorization events.

Operational requirements:
- Automated database backups and restore tests (verify Supabase backup/PITR capability for the chosen plan).
- Structured logs with request and attempt correlation IDs.
- No sensitive student answer content in unrestricted logs.
- Model registry/version tracking.
- Rollback capability for model deployments.
- Separate development, staging and production environments.
- Data retention and deletion procedures.

---

## 16. Environment Configuration

Use environment-specific configuration and never commit secrets.

### Backend (`backend/.env` — illustrative)

```env
ENVIRONMENT=development
# Local development
DATABASE_URL=sqlite:///./ol_poddo.db
# Production / staging (Supabase PostgreSQL) — runtime via pooler:
# DATABASE_URL=postgresql+psycopg://<user>:<password>@<pooler-host>:6543/postgres?sslmode=require
# Migrations (Alembic) via direct or session-mode connection:
# MIGRATION_DATABASE_URL=postgresql+psycopg://<user>:<password>@<direct-or-session-host>:5432/postgres?sslmode=require
SECRET_KEY=replace-with-secure-secret
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
CORS_ORIGINS=http://localhost:5173
FRONTEND_URL=http://localhost:5173

SMTP_SERVER=
SMTP_PORT=
SMTP_USER=
SMTP_PASSWORD=

GOOGLE_SERVICE_ACCOUNT_JSON=
GOOGLE_DRIVE_PAPERS_FOLDER_ID=
GOOGLE_DRIVE_TEXTBOOKS_FOLDER_ID=
GOOGLE_DRIVE_NOTES_FOLDER_ID=

AI_ANALYSIS_ENABLED=false
AI_MODEL_VERSION=
```

Production must use Supabase PostgreSQL and secret management. The local SQLite URL above is for local development only. Do not add Supabase API keys (`anon` or `service_role`) to the backend or frontend, because the Supabase API is not used.

### Frontend (`frontend/.env` — illustrative)

```env
VITE_API_URL=http://localhost:8000/api
```

Use separate production build configuration. Never place private API keys or service-account credentials in frontend environment variables.

---

## 17. Suggested Repository Evolution

Preserve the current repository while organizing new code by domain.

```text
ol-poddo/
├── README.md
├── SYSTEM_PLAN.md
├── docs/
│   ├── architecture/
│   ├── api/
│   ├── curriculum/
│   ├── research/
│   ├── dataset/
│   └── decisions/
├── backend/
│   ├── main.py
│   ├── api/
│   ├── core/
│   ├── models/
│   │   ├── user.py
│   │   ├── document.py
│   │   ├── curriculum.py
│   │   ├── question.py
│   │   ├── assessment.py
│   │   ├── response.py
│   │   ├── misconception.py
│   │   ├── learning.py
│   │   └── analytics.py
│   ├── schemas/
│   ├── routes/
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── documents.py
│   │   ├── curriculum.py
│   │   ├── questions.py
│   │   ├── practice.py
│   │   ├── assessments.py
│   │   ├── analysis.py
│   │   ├── learning.py
│   │   ├── progress.py
│   │   └── teacher.py
│   ├── services/
│   │   ├── assessment_service.py
│   │   ├── marking_service.py
│   │   ├── learning_path_service.py
│   │   └── recommendation_service.py
│   ├── ai/
│   │   ├── math_parser/
│   │   ├── validators/
│   │   ├── misconception/
│   │   ├── knowledge_tracing/
│   │   └── evaluation/
│   ├── migrations/
│   └── tests/
└── frontend/
    └── src/
        ├── context/
        ├── services/
        ├── components/
        ├── features/
        │   ├── student/
        │   ├── curriculum/
        │   ├── practice/
        │   ├── assessments/
        │   ├── misconceptions/
        │   ├── learning/
        │   ├── papers/
        │   └── teacher/
        └── pages/
```

This is a target organization, not a requirement to move every existing file immediately. Refactor incrementally and preserve working routes and integrations.

---

## 18. Key Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Insufficient labeled misconception data | Poor model reliability | Build expert-reviewed dataset and begin with a narrow topic scope |
| Ambiguous student working | Incorrect diagnosis | Ask diagnostic follow-up questions and allow unknown results |
| Mathematical OCR errors | Incorrect analysis | Start with typed/structured input; let students verify OCR later |
| LLM mathematical hallucinations | Incorrect learning guidance | Ground explanations in approved content and validate calculations |
| Outdated or incorrect learning materials | Student confusion | Curriculum versioning and teacher approval |
| Copyright restrictions on papers | Legal/content risk | Verify permissions and retain source/provenance |
| Low student adoption | Limited product impact | Usability testing with students and teachers |
| Privacy risks involving minors | High trust and compliance risk | Data minimization, consent, access controls and retention policies |
| Supabase free-tier limits, pausing or connection limits | Downtime or failed requests | Use an appropriate paid plan for production, pooled connections and health monitoring |
| Database exposed via Supabase Data API | Student data leak | Disable Data API or enforce RLS on all tables; keep keys out of clients |
| Over-engineering | Slow delivery and maintenance burden | Modular monolith first; add infrastructure only when justified |
| Weak evidence of learning improvement | Research contribution weakened | Pre/post testing and comparison with baseline feedback |

---

## 19. Initial Project Milestones

The first implementation milestones should be:

| Milestone | Completion Criteria |
|---|---|
| M1 — Platform Stabilization | Existing auth, Supabase PostgreSQL database, document upload and deployment are reliable |
| M2 — Curriculum Foundation | Reviewed O/L Mathematics topics, outcomes and prerequisite map exist |
| M3 — Question Bank | Initial teacher-reviewed questions and solution steps are available |
| M4 — Student Practice | Students can answer questions and view results |
| M5 — Misconception Baseline | Initial rules/ML baseline detects selected error categories |
| M6 — Personalized Recovery | Detected issues lead to approved lessons and targeted practice |
| M7 — Reassessment | Platform measures whether students improve after intervention |
| M8 — Examination Practice | Past/model paper attempts connect to question-level learning analytics |
| M9 — Research Evaluation | Dataset, model comparisons and educational evaluation are documented |

---

## 20. Immediate Next Actions

Recommended order:

1. Audit the current repository against the existing system baseline and confirm which listed issues remain.
2. Stabilize production persistence, authentication, uploads and permissions.
3. Obtain the current official O/L Mathematics syllabus and confirm curriculum structure.
4. Meet mathematics teachers/subject experts to define an initial topic and misconception taxonomy.
5. Select one narrow pilot area (for example, fractions or linear equations).
6. Create a small expert-reviewed question and misconception dataset for that area.
7. Build the question-answer-working workflow.
8. Implement a deterministic/rule-based baseline before training a complex model.
9. Evaluate false positives and false negatives with teachers.
10. Connect validated feedback to learning materials and reassessment.

### Final Product Definition

**OL-Poddo is an AI-powered O/L Mathematics learning and diagnostic platform that helps students understand their mistakes, identify potential mathematical misconceptions, access curriculum-aligned learning materials, practice past and model papers, and improve through personalized learning and continuous assessment.**

The central product loop is:

**Assess → Analyze → Diagnose → Learn → Practice → Reassess → Improve.**
