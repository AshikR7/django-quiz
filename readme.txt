Step 1: Register Admin User
Request:

Method: POST
URL: {{base_url}}/auth/register/
Headers: Content-Type: application/json
Body (raw JSON):

json{
    "username": "admin_user",
    "email": "admin@example.com",
    "password": "admin123456",
    "confirm_password": "admin123456",
    "user_type": "admin",
    "first_name": "Admin",
    "last_name": "User"
}
Expected Response (201 Created):
json{
    "id": 1,
    "username": "admin_user",
    "email": "admin@example.com",
    "user_type": "admin",
    "first_name": "Admin",
    "last_name": "User"
}
Step 2: Login as Admin
Request:

Method: POST
URL: {{base_url}}/auth/login/
Headers: Content-Type: application/json
Body (raw JSON):

json{
    "username": "admin_user",
    "password": "admin123456"
}
Expected Response (200 OK):
json{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "user": {
        "id": 1,
        "username": "admin_user",
        "email": "admin@example.com",
        "user_type": "admin",
        "first_name": "Admin",
        "last_name": "User"
    }
}
Post-request Script (Tests tab):
javascriptif (pm.response.code === 200) {
    const response = pm.response.json();
    pm.environment.set("admin_token", response.access);
    pm.environment.set("access_token", response.access);
}
Step 3: Create Category (Admin Only)
Request:

Method: POST
URL: {{base_url}}/categories/
Headers:

Content-Type: application/json
Authorization: Bearer {{access_token}}


Body (raw JSON):

json{
    "name": "Science",
    "description": "Science related quizzes",
    "is_active": true
}

Step 4: Create Quiz (Admin Only)
Request:

Method: POST
URL: {{base_url}}/quizzes/
Headers:

Content-Type: application/json
Authorization: Bearer {{access_token}}


Body (raw JSON):

json{
    "title": "Basic Science Quiz",
    "description": "Test your basic science knowledge",
    "category": {{category_id}},
    "time_limit": 30,
    "is_active": true
}
Step 5: Add Questions to Quiz (Admin Only)
Request 1:

Method: POST
URL: {{base_url}}/quizzes/{{quiz_id}}/questions/
Headers:

Content-Type: application/json
Authorization: Bearer {{access_token}}


Body (raw JSON):

json{
    "question_text": "What is the chemical symbol for water?",
    "option_1": "H2O",
    "option_2": "CO2",
    "option_3": "NaCl",
    "option_4": "O2",
    "correct_option": 1,
    "is_active": true
}
Request 2:
json{
    "question_text": "What is the speed of light in vacuum?",
    "option_1": "300,000 km/s",
    "option_2": "150,000 km/s",
    "option_3": "299,792,458 m/s",
    "option_4": "500,000 km/s",
    "correct_option": 3,
    "is_active": true
}
Request 3:
json{
    "question_text": "Which planet is known as the Red Planet?",
    "option_1": "Venus",
    "option_2": "Mars",
    "option_3": "Jupiter",
    "option_4": "Saturn",
    "correct_option": 2,
    "is_active": true
}
Step 6: Register Normal User
Request:

Method: POST
URL: {{base_url}}/auth/register/
Headers: Content-Type: application/json
Body (raw JSON):

json{
    "username": "normal_user",
    "email": "user@example.com",
    "password": "user123456",
    "confirm_password": "user123456",
    "user_type": "user",
    "first_name": "Normal",
    "last_name": "User"
}
Step 7: Login as Normal User
Request:

Method: POST
URL: {{base_url}}/auth/login/
Headers: Content-Type: application/json
Body (raw JSON):

json{
    "username": "normal_user",
    "password": "user123456"
}
Step 8: View Available Quizzes (Normal User)
Request:

Method: GET
URL: {{base_url}}/quizzes/
Headers: Authorization: Bearer {{access_token}}

Expected Response:
json[
    {
        "id": 1,
        "title": "Basic Science Quiz",
        "description": "Test your basic science knowledge",
        "category": 1,
        "category_name": "Science",
        "is_active": true,
        "time_limit": 30,
        "total_marks": 3,
        "questions_count": 3,
        "created_at": "2024-01-01T10:00:00Z"
    }
]
Step 9: Get Quiz Details for Taking
Request:

Method: GET
URL: {{base_url}}/quizzes/{{quiz_id}}/take/
Headers: Authorization: Bearer {{access_token}}

Expected Response:
json{
    "id": 1,
    "title": "Basic Science Quiz",
    "description": "Test your basic science knowledge",
    "category_name": "Science",
    "time_limit": 30,
    "total_marks": 3,
    "questions": [
        {
            "id": 1,
            "question_text": "What is the chemical symbol for water?",
            "option_1": "H2O",
            "option_2": "CO2",
            "option_3": "NaCl",
            "option_4": "O2",
            "is_active": true
        },
        {
            "id": 2,
            "question_text": "What is the speed of light in vacuum?",
            "option_1": "300,000 km/s",
            "option_2": "150,000 km/s",
            "option_3": "299,792,458 m/s",
            "option_4": "500,000 km/s",
            "is_active": true
        },
        {
            "id": 3,
            "question_text": "Which planet is known as the Red Planet?",
            "option_1": "Venus",
            "option_2": "Mars",
            "option_3": "Jupiter",
            "option_4": "Saturn",
            "is_active": true
        }
    ]
}
Step 10: Submit Quiz Answers
Request:

Method: POST
URL: {{base_url}}/submit-quiz/
Headers:

Content-Type: application/json
Authorization: Bearer {{access_token}}


Body (raw JSON):

json{
    "quiz_id": {{quiz_id}},
    "answers": [
        {
            "question_id": 1,
            "selected_option": 1
        },
        {
            "question_id": 2,
            "selected_option": 3
        },
        {
            "question_id": 3,
            "selected_option": 2
        }
    ]
}
Expected Response:
json{
    "message": "Quiz submitted successfully",
    "score": 3,
    "total_questions": 3,
    "percentage": 100.0
}
Step 11: View User's Submission History
Request:

Method: GET
URL: {{base_url}}/my-submissions/
Headers: Authorization: Bearer {{access_token}}

Step 12: View All Submissions (Admin Only)
Request:

Method: GET
URL: {{base_url}}/all-submissions/
Headers: Authorization: Bearer {{admin_token}}