# Online Learning Platform Analyzer

An interactive learning analytics dashboard built using Python and Streamlit to analyze student performance, course engagement, assessment results, and identify students who may be at risk of failing.

## Features

- **Dashboard:** Overview of courses, enrollments, student activity, and academic outcomes.
- **Course Insights:** Analyze course popularity and student performance across course presentations.
- **Student Performance:** Explore student results and assessment performance.
- **Engagement Analytics:** Analyze student interactions and daily learning activity.
- **At-Risk Monitoring:** Identify students who may require additional academic support.
- **Data Explorer:** Explore the available dataset through interactive tables and visualizations.

## Technologies Used

- Python
- Pandas
- NumPy
- Streamlit
- Plotly
- Matplotlib
- Scikit-learn

## Dataset

This project uses the **Open University Learning Analytics Dataset (OULAD)**.

The dataset contains information about:
- Courses and presentations
- Student demographics and registrations
- Assessments and student results
- Virtual Learning Environment (VLE) interactions

Dataset source: [Open University Learning Analytics Dataset](https://analyse.kmi.open.ac.uk/open_dataset)

## Project Structure

```text
OnlineLearningPlatformAnalyzer/
│
├── app.py
├── main.py
├── data/
│   ├── raw/
│   └── processed/
├── modules/
├── outputs/
├── tests/
├── logs/
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/thanuja1906/Online-Learning-Platform-Analyzer.git
```

2. Navigate to the project directory:

```bash
cd Online-Learning-Platform-Analyzer
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Download the OULAD dataset and place the CSV files inside `data/raw/`.

5. Run the application:

```bash
streamlit run app.py
```

## Objective

To transform educational data into meaningful insights that help understand student learning patterns, monitor engagement, evaluate academic performance, and identify students who may need timely intervention.

## Author

**Thanuja Apuri**

GitHub: [thanuja1906](https://github.com/thanuja1906)