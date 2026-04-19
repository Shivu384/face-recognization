#!/usr/bin/env python3
"""
Script to add comprehensive FAQs to the chatbot system
Run this script to populate the chatbot with more questions and answers
"""

import sys
import os

# Add the backend directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '.'))

from sqlalchemy.orm import Session
from app.config import settings
from app.models.chat_session import ChatbotFAQ
from app.services.chatbot_service import create_faq
from app.database import SessionLocal

def create_comprehensive_faqs():
    """Create a comprehensive set of FAQs for the attendance system"""
    
    faqs = [
        # Attendance Related
        {
            "question": "How do I mark my attendance?",
            "answer": "You can mark your attendance using the face recognition feature. Simply go to the attendance page, position your face in front of the camera, and the system will automatically mark your attendance when a face is recognized.",
            "category": "attendance",
            "keywords": "mark attendance, face recognition, check in, present"
        },
        {
            "question": "What if my face is not recognized?",
            "answer": "If your face is not recognized, try the following: 1) Ensure good lighting conditions, 2) Position your face clearly in the camera frame, 3) Remove glasses or accessories if you wore them during registration, 4) Contact your administrator to re-register your face if the problem persists.",
            "category": "attendance",
            "keywords": "face not recognized, failed recognition, camera issue, problem"
        },
        {
            "question": "How often can I mark attendance?",
            "answer": "You can mark attendance once every 30 minutes for the same session. This prevents duplicate attendance entries. If you need to mark attendance for a different session, you can do so immediately.",
            "category": "attendance",
            "keywords": "frequency, interval, time limit, duplicate, 30 minutes"
        },
        {
            "question": "Can I mark attendance manually?",
            "answer": "Currently, attendance is marked automatically through face recognition. Manual attendance marking is not available to ensure accuracy and prevent fraudulent attendance records.",
            "category": "attendance",
            "keywords": "manual, override, hand mark, alternative"
        },
        
        # Technical Issues
        {
            "question": "Why is the camera not working?",
            "answer": "Camera issues can be caused by: 1) Browser permissions - ensure you've allowed camera access, 2) Hardware issues - check if your camera is connected and working, 3) Browser compatibility - try using Chrome or Firefox, 4) HTTPS requirement - ensure you're accessing the site via HTTPS.",
            "category": "technical",
            "keywords": "camera, not working, permissions, browser, hardware"
        },
        {
            "question": "What browsers are supported?",
            "answer": "The system works best on modern browsers like Chrome, Firefox, Safari, and Edge. Make sure your browser is updated to the latest version for optimal performance.",
            "category": "technical",
            "keywords": "browser, support, chrome, firefox, safari, edge"
        },
        {
            "question": "How do I enable camera permissions?",
            "answer": "To enable camera permissions: 1) Click the lock/icon in your browser's address bar, 2) Find camera permissions in the dropdown, 3) Select 'Allow' for camera access, 4) Refresh the page if needed.",
            "category": "technical",
            "keywords": "permissions, camera, allow, enable, browser settings"
        },
        
        # Account & Profile
        {
            "question": "How do I change my password?",
            "answer": "To change your password: 1) Go to your profile settings, 2) Click on 'Change Password', 3) Enter your current password and new password, 4) Confirm the new password and save. If you forgot your password, contact your administrator.",
            "category": "account",
            "keywords": "password, change, reset, update, security"
        },
        {
            "question": "How do I update my profile information?",
            "answer": "Currently, profile information is managed by administrators. Contact your admin if you need to update your email or other personal information.",
            "category": "account",
            "keywords": "profile, update, edit, information, details"
        },
        {
            "question": "What roles are available in the system?",
            "answer": "The system has three main roles: 1) Student - can mark attendance and view own records, 2) Teacher - can manage classes and view student attendance, 3) Admin - has full system access and can manage all aspects.",
            "category": "account",
            "keywords": "roles, permissions, student, teacher, admin"
        },
        
        # Classes & Sessions
        {
            "question": "How do I enroll in a class?",
            "answer": "Class enrollment is typically managed by teachers or administrators. Contact your teacher to be enrolled in a class. Once enrolled, you'll be able to mark attendance for that class's sessions.",
            "category": "classes",
            "keywords": "enroll, enrollment, join class, register, add"
        },
        {
            "question": "What is the difference between a class and a session?",
            "answer": "A class is a long-term course or subject (like 'Mathematics 101'), while a session is a specific occurrence of that class (like 'Math lecture on April 19'). You enroll in classes and mark attendance for individual sessions.",
            "category": "classes",
            "keywords": "class, session, difference, course, lecture"
        },
        {
            "question": "How can I view my class schedule?",
            "answer": "You can view your enrolled classes in the chatbot by asking about your schedule, or check the main dashboard for upcoming sessions. Contact your teacher for specific timing information.",
            "category": "classes",
            "keywords": "schedule, timetable, upcoming, class time"
        },
        
        # Reports & Analytics
        {
            "question": "How do I check my attendance percentage?",
            "answer": "You can check your attendance percentage by asking 'What is my attendance?' in the chatbot, or view the Analytics dashboard for detailed attendance statistics and trends.",
            "category": "reports",
            "keywords": "attendance percentage, rate, statistics, analytics"
        },
        {
            "question": "Can I download my attendance report?",
            "answer": "Students can view their attendance on the dashboard. Teachers and admins can generate and download detailed CSV reports from the Reports page with various filters.",
            "category": "reports",
            "keywords": "download, export, report, CSV, save"
        },
        {
            "question": "What attendance data is available?",
            "answer": "The system tracks: attendance dates/times, session information, class details, and attendance rates. Historical data and trends are available in the Analytics section.",
            "category": "reports",
            "keywords": "data, information, statistics, history, trends"
        },
        
        # Face Recognition
        {
            "question": "How does face recognition work?",
            "answer": "The system uses facial recognition technology to identify you. During registration, your face is scanned and stored as a mathematical representation. When marking attendance, the camera captures your face and compares it with stored data to identify you.",
            "category": "face_recognition",
            "keywords": "face recognition, how it works, technology, scanning"
        },
        {
            "question": "Is my face data secure?",
            "answer": "Yes, your face data is stored as encrypted mathematical representations, not actual photos. The data is used only for attendance identification and is protected with security measures.",
            "category": "face_recognition",
            "keywords": "security, privacy, data protection, encryption"
        },
        {
            "question": "Can I register multiple faces?",
            "answer": "Currently, the system registers one primary face per user. If you need to update your face registration due to significant appearance changes, contact your administrator.",
            "category": "face_recognition",
            "keywords": "register, multiple faces, update, re-register"
        },
        
        # System Features
        {
            "question": "What is the attendance policy?",
            "answer": "Attendance policies vary by institution. Generally, you're expected to maintain a minimum attendance percentage (often 75-80%). Check with your institution for specific requirements.",
            "category": "policy",
            "keywords": "policy, rules, requirements, minimum attendance"
        },
        {
            "question": "How do I report a technical issue?",
            "answer": "For technical issues: 1) Try refreshing the page, 2) Check your browser permissions, 3) Contact your system administrator with details about the problem, 4) Include screenshots if possible.",
            "category": "support",
            "keywords": "issue, problem, help, support, contact, report"
        },
        {
            "question": "Is there a mobile app?",
            "answer": "Currently, the system is web-based and works on mobile browsers. A dedicated mobile app may be available in the future. The web interface is mobile-responsive.",
            "category": "features",
            "keywords": "mobile, app, phone, tablet, responsive"
        },
        
        # Troubleshooting
        {
            "question": "Why am I getting 'Already marked in last 30 minutes'?",
            "answer": "This message appears when you try to mark attendance again within 30 minutes of your last successful mark. This prevents duplicate entries. Wait 30 minutes before trying again for the same session.",
            "category": "troubleshooting",
            "keywords": "already marked, 30 minutes, duplicate, error message"
        },
        {
            "question": "What should I do if the system is slow?",
            "answer": "If the system is slow: 1) Check your internet connection, 2) Clear browser cache, 3) Try a different browser, 4) Close other tabs, 5) Contact your admin if the problem persists.",
            "category": "troubleshooting",
            "keywords": "slow, performance, lag, speed, loading"
        },
        {
            "question": "How do I logout?",
            "answer": "You can logout by clicking the logout button usually found in the top-right corner of the screen or in the user menu. This securely ends your session.",
            "category": "troubleshooting",
            "keywords": "logout, sign out, exit, session end"
        }
    ]
    
    db = SessionLocal()
    try:
        print(f"Adding {len(faqs)} FAQs to the chatbot system...")
        
        for faq_data in faqs:
            # Check if FAQ already exists
            existing = db.query(ChatbotFAQ).filter(
                ChatbotFAQ.question == faq_data["question"]
            ).first()
            
            if existing:
                print(f"FAQ already exists: '{faq_data['question']}'")
                continue
            
            # Create new FAQ
            faq = create_faq(
                db=db,
                question=faq_data["question"],
                answer=faq_data["answer"],
                category=faq_data["category"],
                keywords=faq_data["keywords"]
            )
            print(f"Added FAQ: '{faq_data['question']}' (ID: {faq.id})")
        
        print(f"\nSuccessfully added {len(faqs)} FAQs!")
        
        # Show summary
        total_faqs = db.query(ChatbotFAQ).filter(ChatbotFAQ.is_active == True).count()
        print(f"Total active FAQs in system: {total_faqs}")
        
    except Exception as e:
        print(f"Error adding FAQs: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_comprehensive_faqs()
