#models.py
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class QuestionBank(db.Model):
    __tablename__ = 'question_bank'
    id = db.Column(db.Integer, primary_key=True)
    chroma_id = db.Column(db.String(100), unique=True)
    topic = db.Column(db.String(200), nullable=False)
    subtopic = db.Column(db.String(200), nullable=False)
    question_type = db.Column(db.String(20), nullable=False)
    question = db.Column(db.Text, nullable=False)
    reference_answer = db.Column(db.Text, nullable=False)
    context = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Assessment(db.Model):
    __tablename__ = 'assessment'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    questions = db.relationship(
        'AssessmentQuestion', backref='assessment', lazy=True,
        cascade='all, delete-orphan', order_by='AssessmentQuestion.order_num'
    )
    submissions = db.relationship('Submission', backref='assessment', lazy=True,
                                  cascade='all, delete-orphan')
    creator = db.relationship('User', backref='assessments')


class AssessmentQuestion(db.Model):
    __tablename__ = 'assessment_question'
    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey('assessment.id'), nullable=False)
    question_bank_id = db.Column(db.Integer, db.ForeignKey('question_bank.id'), nullable=False)
    max_marks = db.Column(db.Float, nullable=False, default=10.0)
    order_num = db.Column(db.Integer, default=0)
    question_ref = db.relationship('QuestionBank')


class Submission(db.Model):
    __tablename__ = 'submission'
    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey('assessment.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    total_score = db.Column(db.Float, default=0.0)
    total_marks = db.Column(db.Float, default=0.0)
    percentage = db.Column(db.Float, default=0.0)
    overall_feedback = db.Column(db.Text)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    answers = db.relationship('SubmissionAnswer', backref='submission', lazy=True,
                              cascade='all, delete-orphan')
    student = db.relationship('User', backref='submissions')


class SubmissionAnswer(db.Model):
    __tablename__ = 'submission_answer'
    id = db.Column(db.Integer, primary_key=True)
    submission_id = db.Column(db.Integer, db.ForeignKey('submission.id'), nullable=False)
    assessment_question_id = db.Column(db.Integer, db.ForeignKey('assessment_question.id'), nullable=False)
    student_answer = db.Column(db.Text)
    similarity_score = db.Column(db.Float, default=0.0)
    marks_awarded = db.Column(db.Float, default=0.0)
    feedback = db.Column(db.Text)
    assessment_question = db.relationship('AssessmentQuestion')


class FeedbackEvaluation(db.Model):
    """Stores one row per question-answer pair where Qwen feedback was successfully
    generated. Intended for future RAGAS evaluation — not exposed in any UI."""
    __tablename__ = 'feedback_evaluation'
    id = db.Column(db.Integer, primary_key=True)
    assessment_name = db.Column(db.String(200))
    topic = db.Column(db.String(200))
    subtopic = db.Column(db.String(200))
    question = db.Column(db.Text)
    student_answer = db.Column(db.Text)
    reference_answer = db.Column(db.Text)
    retrieved_context = db.Column(db.Text)
    explanation = db.Column(db.Text)
    additional_learning = db.Column(db.Text)
    generated_feedback = db.Column(db.Text)
    score = db.Column(db.Float)
    max_marks = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
