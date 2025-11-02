import os
from dotenv import load_dotenv  # <-- ADD THIS
import google.generativeai as genai
from PIL import Image
import mimetypes

# --- Configuration ---

# --- ADD THESE 5 LINES ---
current_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(current_dir, '.env')
load_dotenv(dotenv_path=env_path)
# --- END OF ADDED LINES ---

try:
    genai.configure(api_key=os.environ["GEMINI_API_KEY"])
except KeyError:
    raise EnvironmentError("GEMINI_API_KEY not found. Make sure it's in a .env file inside the 'src' folder.")

# Set up the models based on your dashboard
# We use 'generation_config' to ensure we only get one, clean plaintext response.
default_config = genai.GenerationConfig(
    temperature=0.2,  # Lower temperature for more predictable, less "creative" output
    top_p=0.9,
    top_k=40,
    candidate_count=1  # We only want one response
)

# Model for fast, simple tasks (General, Prescription)
model_flash = genai.GenerativeModel(
    model_name="gemini-2.5-flash-lite",
    generation_config=default_config,
)

# Model for complex reasoning tasks (Exam Grader)
model_pro = genai.GenerativeModel(
    model_name="gemini-2.5-pro",
    generation_config=default_config,
)

# --- Helper Function ---

def _convert_to_pil_image(image_file):
    """
    Converts a Streamlit UploadedFile or camera input into a PIL Image.
    PIL Image is the format the genai library understands for images.
    """
    if image_file is None:
        return None
        
    try:
        # Open the image file using PIL
        img = Image.open(image_file)
        
        # Get the MIME type (e.g., 'image/jpeg', 'image/png')
        # We need this to tell the API what kind of image it is.
        mime_type, _ = mimetypes.guess_type(getattr(image_file, 'name', 'default.jpg'))
        
        # Fallback if mime type isn't guessed correctly (e.g., from camera)
        if mime_type is None or not mime_type.startswith('image/'):
            if img.format == 'PNG':
                mime_type = 'image/png'
            else:
                mime_type = 'image/jpeg' # Default to JPEG
                
        # Return the PIL Image and its MIME type
        return img, mime_type
        
    except Exception as e:
        print(f"Error converting image: {e}")
        return None, None

# --- Module 1: General Handwriting ---

def get_general_handwriting(image_file):
    """
    Takes an image file (from Streamlit) and returns the extracted text.
    Uses the fast 'flash-lite' model.
    """
    img, mime_type = _convert_to_pil_image(image_file)
    if img is None:
        return "Error: Could not process image."

    prompt = "Extract all handwritten text from this image. Return only the digitized text. Do not add any conversational text or formatting."
    
    try:
        # The 'contents' list can hold both text and images
        response = model_flash.generate_content([prompt, img])
        return response.text
    except Exception as e:
        return f"An error occurred with the Gemini API: {str(e)}"

# --- Module 2: Doctor's Prescription ---

def get_prescription_analysis(image_file):
    """
    Takes a prescription image file and returns a simple plaintext analysis.
    Uses the fast 'flash-lite' model.
    """
    img, mime_type = _convert_to_pil_image(image_file)
    if img is None:
        return "Error: Could not process image."

    prompt = """
    You are a medical text parser. Analyze this handwritten prescription.
    Extract the following information:
    1.  Medicines (with strength, if mentioned)
    2.  Dosage (e.g., '1-0-1', 'twice a day')
    3.  Duration (e.g., '5 days', 'as needed')
    4.  Probable diagnosis or symptoms mentioned.

    Return the result as a simple, human-readable list. Do not add any conversational text.
    Example:
    * MEDICINE: Paracetamol 500mg, DOSAGE: 1-0-1, DURATION: 3 days
    * MEDICINE: Azithromycin 250mg, DOSAGE: 1-0-0, DURATION: 5 days
    * DIAGNOSIS: Viral Fever
    """
    
    try:
        response = model_flash.generate_content([prompt, img])
        return response.text
    except Exception as e:
        return f"An error occurred with the Gemini API: {str(e)}"

# --- Module 3: Exam Grader ---

def get_exam_grade(question_paper_file, answer_sheet_file, questions_text):
    """
    Takes a question paper image, an answer sheet image, and a string of questions.
    Returns a plaintext grading report.
    Uses the powerful 'pro' model due to the complexity.
    """
    # Process both images
    q_img, q_mime = _convert_to_pil_image(question_paper_file)
    a_img, a_mime = _convert_to_pil_image(answer_sheet_file)

    if q_img is None or a_img is None:
        return "Error: Could not process one or both images. Please upload both files."
        
    if not questions_text:
        return "Error: Please enter the questions you want to grade."

    prompt = f"""
    You are an expert teacher and examiner. Your task is to grade a student's answer sheet based on a question paper.

    Here are the files:
    1.  **Question Paper:** [IMAGE 1]
    2.  **Student's Answer Sheet:** [IMAGE 2]

    Here are the **Questions to Grade**:
    ---
    {questions_text}
    ---

    Please perform the following steps:
    1.  For each question in the list, find the corresponding question on the **Question Paper** [IMAGE 1].
    2.  Then, find the student's handwritten answer for that specific question on the **Answer Sheet** [IMAGE 2].
    3.  Digitize the student's answer.
    4.  Evaluate the digitized answer based on the question and the maximum marks provided in the list.
    5.  Assign a fair score and write a brief justification for the marks.

    Return this as a single, clean plaintext **'Grading Report'**.
    Do not use JSON. Do not add any conversational text.

    **Example Output Format:**

    GRADING REPORT
    ---
    **Q1: Explain photosynthesis (10 marks)**
    * **Student's Answer:** "Photosynthesis is the process by which plants use sunlight, water, and carbon dioxide to create their own food."
    * **Evaluation:** The answer is correct and covers the main points.
    * **Score:** 10 / 10

    **Q4a: Solve for x (5 marks)**
    * **Student's Answer:** "x = 3"
    * **Evaluation:** The student's final answer is incorrect. The correct answer is x = 4. They seem to have made a calculation error in the final step.
    * **Score:** 2 / 5
    ---
    **Total Score:** 12 / 15
    """
    
    try:
        # Pass the prompt and *both* images in the correct order
        # [IMAGE 1] in the prompt maps to q_img
        # [IMAGE 2] in the prompt maps to a_img
        response = model_pro.generate_content([prompt, q_img, a_img])
        return response.text
    except Exception as e:
        # This will catch the rate limit errors from your dashboard (e.g., 2 RPM)
        if "rate limit" in str(e).lower():
            return "Error: Rate limit exceeded. The 'Pro' model is limited to 2 requests per minute. Please wait 30 seconds and try again."
        return f"An error occurred with the Gemini API: {str(e)}"