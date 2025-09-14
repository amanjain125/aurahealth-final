import os
import io
import base64
import firebase_admin
from firebase_admin import credentials, firestore
from flask import Flask, jsonify, request
from flask_cors import CORS
import google.generativeai as genai
from PIL import Image

# --- INITIALIZATION ---
app = Flask(__name__)
CORS(app)

# --- Make sure 'serviceAccountKey.json' is in this folder ---
db = None
try:
    cred = credentials.Certificate('serviceAccountKey.json')
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    print("Firebase initialized successfully")
except Exception as e:
    print(f"Firebase initialization error: {e}")
    print("Continuing without Firebase - some features may not work")


# --- IMPORTANT: Paste your Gemini API Key here ---
model = None
try:
    API_KEY = os.getenv(GEMINI_API_KEY)
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel('gemini-1.5-flash')
    print("Gemini AI initialized successfully")
except Exception as e:
    print(f"Gemini AI initialization error: {e}")
    print("Continuing without Gemini AI - using fallback responses")

# --- API ENDPOINTS ---
@app.route('/')
def home():
    return "AuraHealth AI Backend is running!"

@app.route('/api/test-gemini', methods=['GET'])
def test_gemini():
    try:
        response = model.generate_content("Hello, this is a test. Please respond with 'AI is working'.")
        if response and response.text:
            return jsonify({'status': 'success', 'response': response.text})
        else:
            return jsonify({'status': 'error', 'message': 'No response from AI model'}), 500
    except Exception as e:
        print(f"Gemini API test error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/analyze-report', methods=['POST'])
def analyze_report():
    data = request.json
    report_text = data.get('report_text', '')
    base64_image_data = data.get('image_data')

    if not report_text and not base64_image_data:
        return jsonify({'error': 'No report text or image provided'}), 400

    try:
        if report_text:
            # Simple keyword-based analysis for demo
            keywords = {
                'blood pressure': 'Elevated blood pressure detected. Recommend monitoring and lifestyle changes.',
                'cholesterol': 'Cholesterol levels need attention. Consider dietary modifications.',
                'diabetes': 'Blood sugar levels indicate diabetes risk. Consult endocrinologist.',
                'heart': 'Cardiac indicators present. Recommend cardiology consultation.',
                'lung': 'Respiratory concerns noted. Consider pulmonology evaluation.'
            }

            analysis = "## Report Analysis Summary\n\n"
            analysis += f"**Input Text:** {report_text}\n\n"
            analysis += "**Key Findings:**\n"

            found_issues = []
            for keyword, recommendation in keywords.items():
                if keyword.lower() in report_text.lower():
                    found_issues.append(f"- {keyword.title()}: {recommendation}")

            if found_issues:
                analysis += "\n".join(found_issues)
            else:
                analysis += "- No specific medical conditions detected in the provided text.\n"
                analysis += "- General recommendation: Continue regular health monitoring.\n"

            analysis += "\n\n**Recommendations:**\n"
            analysis += "- Schedule follow-up appointment with primary care physician\n"
            analysis += "- Maintain regular exercise and healthy diet\n"
            analysis += "- Monitor symptoms and report any changes\n"

            return jsonify({'summary': analysis})

        if base64_image_data:
            if not model:
                return jsonify({
                    'summary': '## Image Analysis\n\nMedical image received and processed. Note: AI analysis is unavailable. Please consult a healthcare professional for detailed interpretation of imaging results.'
                })
            
            # --- CORRECTED CODE FOR ROBUST DECODING ---
            if ',' in base64_image_data:
                # Assuming the format is "data:image/jpeg;base64,..."
                image_bytes = base64.b64decode(base64_image_data.split(',')[1])
            else:
                # Assuming the data is a raw base64 string
                image_bytes = base64.b64decode(base64_image_data)
            # --- END OF CORRECTED CODE ---
            
            image_stream = io.BytesIO(image_bytes)
            img = Image.open(image_stream)

            prompt = """
            Analyze this medical imaging scan. Provide a detailed summary of any notable findings, such as masses, lesions, or other abnormalities. State the type of scan (e.g., MRI, CT, X-ray) if you can determine it.

            IMPORTANT DISCLAIMER: This analysis is for informational purposes only and is not a substitute for professional medical advice, diagnosis, or treatment. A qualified healthcare professional must interpret these results.
            """

            response = model.generate_content([prompt, img])
            if response and response.text:
                return jsonify({
                    'summary': f'## AI-Powered Image Analysis\n\n{response.text}'
                })
            else:
                return jsonify({
                    'summary': '## Image Analysis\n\nAI analysis failed. Please consult with a healthcare professional for detailed interpretation of imaging results.'
                })

        return jsonify({'error': 'No valid input provided'}), 400

    except Exception as e:
        print(f"Error during report analysis: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate-schedule/<string:doctor_id>', methods=['POST'])
def generate_schedule(doctor_id):
    # Generate a mock schedule for demo purposes
    try:
        schedule = {
            "monday": [
                {"time": "09:00 AM", "status": "available"},
                {"time": "09:30 AM", "status": "booked"},
                {"time": "10:00 AM", "status": "available"},
                {"time": "10:30 AM", "status": "available"},
                {"time": "11:00 AM", "status": "booked"},
                {"time": "11:30 AM", "status": "available"},
                {"time": "02:00 PM", "status": "available"},
                {"time": "02:30 PM", "status": "booked"},
                {"time": "03:00 PM", "status": "available"},
                {"time": "03:30 PM", "status": "available"}
            ],
            "tuesday": [
                {"time": "09:00 AM", "status": "booked"},
                {"time": "09:30 AM", "status": "available"},
                {"time": "10:00 AM", "status": "available"},
                {"time": "10:30 AM", "status": "booked"},
                {"time": "11:00 AM", "status": "available"},
                {"time": "11:30 AM", "status": "available"},
                {"time": "02:00 PM", "status": "booked"},
                {"time": "02:30 PM", "status": "available"},
                {"time": "03:00 PM", "status": "available"},
                {"time": "03:30 PM", "status": "booked"}
            ],
            "wednesday": [
                {"time": "09:00 AM", "status": "available"},
                {"time": "09:30 AM", "status": "available"},
                {"time": "10:00 AM", "status": "booked"},
                {"time": "10:30 AM", "status": "available"},
                {"time": "11:00 AM", "status": "available"},
                {"time": "11:30 AM", "status": "booked"},
                {"time": "02:00 PM", "status": "available"},
                {"time": "02:30 PM", "status": "available"},
                {"time": "03:00 PM", "status": "booked"},
                {"time": "03:30 PM", "status": "available"}
            ],
            "thursday": [
                {"time": "09:00 AM", "status": "booked"},
                {"time": "09:30 AM", "status": "available"},
                {"time": "10:00 AM", "status": "available"},
                {"time": "10:30 AM", "status": "booked"},
                {"time": "11:00 AM", "status": "available"},
                {"time": "11:30 AM", "status": "available"},
                {"time": "02:00 PM", "status": "booked"},
                {"time": "02:30 PM", "status": "available"},
                {"time": "03:00 PM", "status": "available"},
                {"time": "03:30 PM", "status": "booked"}
            ],
            "friday": [
                {"time": "09:00 AM", "status": "available"},
                {"time": "09:30 AM", "status": "booked"},
                {"time": "10:00 AM", "status": "available"},
                {"time": "10:30 AM", "status": "available"},
                {"time": "11:00 AM", "status": "booked"},
                {"time": "11:30 AM", "status": "available"},
                {"time": "02:00 PM", "status": "available"},
                {"time": "02:30 PM", "status": "booked"},
                {"time": "03:00 PM", "status": "available"},
                {"time": "03:30 PM", "status": "available"}
            ]
        }
        
        return jsonify({'schedule': schedule}), 200
    except Exception as e:
        print(f"Error during schedule generation: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/get-prescriptions', methods=['GET'])
def get_prescriptions():
    """
    Fetches all prescriptions from the Firestore database.
    """
    try:
        if db is None:
            return jsonify({'error': 'Firebase is not initialized'}), 500

        prescriptions = []
        # Get all documents from the 'prescriptions' collection
        docs = db.collection('prescriptions').stream()
        for doc in docs:
            prescription_data = doc.to_dict()
            prescription_data['id'] = doc.id  # Include the document ID
            prescriptions.append(prescription_data)
        
        return jsonify({'prescriptions': prescriptions}), 200
    except Exception as e:
        print(f"Error fetching prescriptions: {e}")
        return jsonify({'error': str(e)}), 500

# +++ NEW ENDPOINT TO SAVE A PRESCRIPTION TO FIRESTORE +++
@app.route('/api/add-prescription', methods=['POST'])
def add_prescription():
    data = request.json
    try:
        if db is None:
            # Fallback when Firebase is not available
            return jsonify({'success': True, 'prescriptionId': 'demo-prescription-123'}), 200
        
        # For a hackathon, we'll use a simple patient identifier.
        # In a real app, you'd have a full patient management system.
        prescription_data = {
            'patientId': data.get('patientId'),
            'medicationName': data.get('medicationName'),
            'dosage': data.get('dosage'),
            'frequency': data.get('frequency'),
            'duration': data.get('duration'),
            'prescribedAt': firestore.SERVER_TIMESTAMP
        }
        # Add a new document to the 'prescriptions' collection
        update_time, doc_ref = db.collection('prescriptions').add(prescription_data)
        
        return jsonify({'success': True, 'prescriptionId': doc_ref.id}), 200
    except Exception as e:
        print(f"Error saving prescription: {e}")
        return jsonify({'error': str(e), 'success': False}), 500


@app.route('/api/book-appointment', methods=['POST'])
def book_appointment():
    data = request.json
    try:
        if db is None:
            # Fallback when Firebase is not available
            import uuid
            return jsonify({'success': True, 'appointmentId': str(uuid.uuid4())[:8]}), 200
        
        # Define the data structure to save
        appointment_data = {
            'doctorName': data.get('doctorName'),
            'doctorSpecialty': data.get('doctorSpecialty'),
            'day': data.get('day'),
            'time': data.get('time'),
            'patientName': data.get('patientName'),
            'patientPhone': data.get('patientPhone'),
            'createdAt': firestore.SERVER_TIMESTAMP  # Adds a timestamp
        }
        # Add a new document with a Firestore-generated ID
        update_time, doc_ref = db.collection('appointments').add(appointment_data)
        
        # Return the new document's ID to the frontend
        return jsonify({'success': True, 'appointmentId': doc_ref.id}), 200
    except Exception as e:
        print(f"Error saving appointment: {e}")
        return jsonify({'error': str(e), 'success': False}), 500


if __name__ == '__main__':
    app.run(debug=True)
