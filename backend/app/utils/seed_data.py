from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models.user import User
from app.models.profile import LearnerProfile
from app.models.course import Course
from app.models.lesson import Lesson
from app.models.notification import Notification
from app.models.score import PerformanceScore
from app.models.assessment import Assessment
from app.security import hash_password


def seed_database():
    """Seeds initial platform database tables if not already populated."""
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()

    # 1. Seed Users (Roles: Learner, Instructor, Accessibility Trainer, Administrator)
    users_to_seed = [
        {
            "full_name": "Sarah Miller",
            "email": "learner@mira.ai",
            "password": "Password123!",
            "role": "Learner"
        },
        {
            "full_name": "Prof. David Clark",
            "email": "instructor@mira.ai",
            "password": "Password123!",
            "role": "Instructor"
        },
        {
            "full_name": "Elena Rostova",
            "email": "trainer@mira.ai",
            "password": "Password123!",
            "role": "Accessibility Trainer"
        },
        {
            "full_name": "System Admin",
            "email": "admin@mira.ai",
            "password": "Password123!",
            "role": "Administrator"
        },
        {
            "full_name": "Alex Morgan",
            "email": "learner@signai.com",
            "password": "learner123",
            "role": "Learner"
        },
        {
            "full_name": "Prof. Sarah Jenkins",
            "email": "instructor@signai.com",
            "password": "instructor123",
            "role": "Instructor"
        },
        {
            "full_name": "Marcus Vance",
            "email": "trainer@signai.com",
            "password": "trainer123",
            "role": "Accessibility Trainer"
        },
        {
            "full_name": "Elena Rostova",
            "email": "admin@signai.com",
            "password": "admin123",
            "role": "Administrator"
        }
    ]

    created_users = {}
    for u in users_to_seed:
        try:
            existing = db.query(User).filter(User.email == u["email"]).first()
            if not existing:
                user_obj = User(
                    full_name=u["full_name"],
                    email=u["email"],
                    hashed_password=hash_password(u["password"]),
                    role=u["role"]
                )
                db.add(user_obj)
                db.commit()
                db.refresh(user_obj)
                created_users.setdefault(u["role"], user_obj)
            else:
                created_users.setdefault(u["role"], existing)
        except Exception:
            db.rollback()

    # 2. Seed Learner Profile
    learner = created_users.get("Learner") or db.query(User).filter(User.role == "Learner").first()
    if learner:
        try:
            profile = db.query(LearnerProfile).filter(LearnerProfile.user_id == learner.id).first()
            if not profile:
                db_profile = LearnerProfile(
                    user_id=learner.id,
                    learning_level="Intermediate",
                    preferred_language="American Sign Language (ASL)",
                    learning_goal="Achieve ASL Professional Certification & Fluency"
                )
                db.add(db_profile)
                db.commit()
        except Exception:
            db.rollback()

    # 3. Seed Courses (All 6 Course Categories)
    courses_to_seed = [
        {
            "title": "Beginner ASL Alphabet & Numbers",
            "description": "Learn basic American Sign Language alphabet finger-spelling, hand shapes, and numbers 1-20.",
            "category": "Beginner Sign Language",
            "level": "Beginner"
        },
        {
            "title": "Intermediate Conversation & Family Signs",
            "description": "Expand vocabulary for family members, emotions, questions, and daily conversational dialogue.",
            "category": "Intermediate Sign Language",
            "level": "Intermediate"
        },
        {
            "title": "Advanced Dynamic Syntax & Storytelling",
            "description": "Master continuous dynamic signing, spatial referencing, facial grammar, and complex expressions.",
            "category": "Advanced Sign Language",
            "level": "Advanced"
        },
        {
            "title": "Everyday Communication & Social Greetings",
            "description": "Essential signs for ordering food, shopping, navigating public transport, and making friends.",
            "category": "Everyday Communication",
            "level": "Beginner"
        },
        {
            "title": "Educational & Academic Vocabulary",
            "description": "Sign language terminology for STEM subjects, classroom interactions, and literature.",
            "category": "Educational Vocabulary",
            "level": "Intermediate"
        },
        {
            "title": "Professional & Workplace Communication",
            "description": "Business, legal, medical, and office communication signs for professional accessibility.",
            "category": "Professional Communication",
            "level": "Advanced"
        }
    ]

    for c_data in courses_to_seed:
        try:
            existing_course = db.query(Course).filter(Course.title == c_data["title"]).first()
            if not existing_course:
                course = Course(
                    title=c_data["title"],
                    category=c_data["category"],
                    description=c_data["description"],
                    level=c_data["level"]
                )
                db.add(course)
                db.commit()
                db.refresh(course)

                # Add sample lessons for the course with real educational ASL video URLs
                lessons = [
                    Lesson(
                        course_id=course.id,
                        title="Module 1: Fundamental Hand Shapes & Posture",
                        content="Learn foundational hand positions A through E with posture guide.",
                        video_url="https://www.youtube.com/embed/v1desDduz5M"
                    ),
                    Lesson(
                        course_id=course.id,
                        title="Module 2: Motion Control & Spatial Alignment",
                        content="Practice smooth transitions and correct hand trajectory in 3D signing space.",
                        video_url="https://www.youtube.com/embed/0FcwzMq4iWg"
                    ),
                    Lesson(
                        course_id=course.id,
                        title="Module 3: Interactive Practice & AI Evaluation",
                        content="Test your signing in real time with AI computer vision feedback.",
                        video_url="https://www.youtube.com/embed/ianCxy7VAC8"
                    )
                ]
                db.add_all(lessons)
                db.commit()
        except Exception:
            db.rollback()

    # 4. Seed Performance Score & Assessments for Learner
    if learner:
        try:
            score = db.query(PerformanceScore).filter(PerformanceScore.user_id == learner.id).first()
            if not score:
                db_score = PerformanceScore(
                    user_id=learner.id,
                    gesture_accuracy=92.5,
                    assessment_score=88.0,
                    lesson_completion=85.0,
                    practice_consistency=90.0,
                    improvement_rate=86.0,
                    overall_score=89.6,
                    mastery_level="Advanced"
                )
                db.add(db_score)
                db.commit()
        except Exception:
            db.rollback()

        try:
            assessments_count = db.query(Assessment).filter(Assessment.user_id == learner.id).count()
            if assessments_count == 0:
                sample_assessments = [
                    Assessment(user_id=learner.id, gesture_name="HELLO", hand_shape_accuracy=94.0, motion_accuracy=90.0, timing_accuracy=92.0, position_accuracy=95.0, overall_accuracy=92.75),
                    Assessment(user_id=learner.id, gesture_name="THANK YOU", hand_shape_accuracy=90.0, motion_accuracy=88.0, timing_accuracy=85.0, position_accuracy=92.0, overall_accuracy=88.75),
                    Assessment(user_id=learner.id, gesture_name="A", hand_shape_accuracy=98.0, motion_accuracy=95.0, timing_accuracy=96.0, position_accuracy=95.0, overall_accuracy=96.0),
                    Assessment(user_id=learner.id, gesture_name="B", hand_shape_accuracy=92.0, motion_accuracy=90.0, timing_accuracy=88.0, position_accuracy=90.0, overall_accuracy=90.0)
                ]
                db.add_all(sample_assessments)
                db.commit()
        except Exception:
            db.rollback()

        # 5. Seed Notifications
        try:
            notif_count = db.query(Notification).filter(Notification.user_id == learner.id).count()
            if notif_count == 0:
                notifs = [
                    Notification(user_id=learner.id, message="🎯 Daily Goal: Practice 5 minutes of ASL fingerspelling today!"),
                    Notification(user_id=learner.id, message="🏆 Certificate unlocked: Intermediate ASL milestone completed."),
                    Notification(user_id=learner.id, message="📊 New assessment report generated with 92.8% average accuracy.")
                ]
                db.add_all(notifs)
                db.commit()
        except Exception:
            db.rollback()

    db.close()
