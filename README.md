# GymSense AI – AI-Powered Personal Gym Coach

GymSense AI is an AI-powered personal fitness coaching application that combines computer vision, pose estimation, and intelligent assistance to support users in their fitness journey.

The application focuses on workout guidance, body movement analysis, and budget-friendly meal planning through an interactive interface.

## Features

- **AI Fitness Coach:** Provides interactive assistance for fitness and workout-related queries.
- **Pose Detection:** Uses computer vision and pose estimation to analyze body movements.
- **Workout Assistance:** Helps users with workout-related guidance and exercise support.
- **AI Budget Meal Planner:** Generates budget-conscious meal suggestions to support fitness goals.
- **Voice-Based Coaching:** Supports a more interactive fitness coaching experience.
- **Modular Architecture:** Organized components, services, utilities, and pages for maintainability.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Application Framework | Streamlit |
| Computer Vision | OpenCV |
| AI & Pose Estimation | Computer Vision and Pose Estimation |
| Frontend Interface | Streamlit |
| Dependencies | requirements.txt, packages.txt |

## Project Structure

```text
GymSense-AI/
│
├── components/       # Reusable UI components
├── config/           # Application configuration
├── core/             # Core application logic and pose detection
├── pages/            # Application pages
├── services/         # AI and application services
├── tests/            # Test files
├── utils/            # Helper utilities
│
├── app.py            # Main application entry point
├── requirements.txt  # Python dependencies
├── packages.txt      # System-level dependencies
├── .env.example      # Example environment configuration
└── README.md
```

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/yashkalbhor1300/GymSense-AI.git
```

### 2. Navigate to the Project

```bash
cd GymSense-AI
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows**
```bash
venv\Scripts\activate
```

**Linux / macOS**
```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

Install any additional system dependencies listed in `packages.txt` if required.

### 5. Configure Environment Variables

Create your local `.env` file using `.env.example` and configure the required values.

Keep API keys and credentials private. Never upload your `.env` file to GitHub.

### 6. Run the Application

```bash
streamlit run app.py
```

The application will be available at:

```text
http://localhost:8501
```

## Application Use Cases

1. Get assistance with fitness and workout-related questions.
2. Explore pose detection and movement analysis.
3. Get workout guidance.
4. Generate budget-friendly meal suggestions.
5. Interact with the fitness coaching features.

## Future Enhancements

- Personalized workout recommendations.
- Improved exercise tracking and feedback.
- Progress monitoring and fitness analytics.
- Expanded nutrition and meal-planning capabilities.
- Additional AI-powered coaching features.

## Author

**Yash Kalbhor**

- GitHub: https://github.com/yashkalbhor1300
- LinkedIn: https://www.linkedin.com/in/yash-kalbhor-419454297/
- Portfolio: https://yash-portfolio-phi-neon.vercel.app/

## License

This project is available for educational and demonstration purposes. Add a formal open-source license if you intend to distribute it under specific terms
