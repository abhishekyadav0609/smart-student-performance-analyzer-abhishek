
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# -----------------------------
# TASK 1: DATA LOADING & CLEANING
# -----------------------------

try:
    df = pd.read_csv("data/student_scores.csv")
    print("File loaded successfully!\n")
except FileNotFoundError:
    print("Error: student_scores.csv not found in /data folder.")
    exit()

print("First 5 rows:")
print(df.head(), "\n")

print("Data Info:")
print(df.info(), "\n")

print("Description:")
print(df.describe(), "\n")

# Handling missing values
df = df.dropna()

# Convert columns to numeric
df["Marks"] = pd.to_numeric(df["Marks"], errors="coerce")
df["Attendance"] = pd.to_numeric(df["Attendance"], errors="coerce")

# Validate marks range
if (df["Marks"] < 0).any() or (df["Marks"] > 100).any():
    print("Warning: Some marks are out of range (0-100).")

df_students = df.copy()

# -----------------------------
# TASK 2: PROCESSING & ANALYSIS
# -----------------------------

# Average marks per student
avg_marks = df.groupby("Name")["Marks"].mean()

# Subject wise highest & lowest
subject_stats = df.groupby("Subject")["Marks"].agg(["min", "max"])

# Standard deviation
std_dev = np.std(df["Marks"])

# Identify top 3 & bottom 3
top_3 = avg_marks.sort_values(ascending=False).head(3)
bottom_3 = avg_marks.sort_values().head(3)

# Grade function
def grade(marks):
    if marks >= 85:
        return "A"
    elif marks >= 70:
        return "B"
    elif marks >= 50:
        return "C"
    else:
        return "Fail"

df["Grade"] = df.groupby("Name")["Marks"].transform(lambda x: grade(x.mean()))

print("\nStudent Averages:\n", avg_marks)
print("\nTop 3 Performers:\n", top_3)
print("\nBottom 3 Performers:\n", bottom_3)

# -----------------------------
# TASK 3: OOP IMPLEMENTATION
# -----------------------------

class Student:
    def __init__(self, name, roll_no, gender):
        self.name = name
        self.roll_no = roll_no
        self.gender = gender
        self.marks = []

    def add_marks(self, subject, marks):
        self.marks.append((subject, marks))

    def average(self):
        if len(self.marks) == 0:
            return 0
        return sum(m for _, m in self.marks) / len(self.marks)

class StudentManager:
    def __init__(self):
        self.students = {}

    def add_student(self, student):
        self.students[student.name] = student

    def save_report(self, file_path):
        with open(file_path, "w") as f:
            for name, student in self.students.items():
                f.write(f"{name} - Avg Marks: {student.average():.2f}\n")


# Build objects from dataframe
manager = StudentManager()
for name, group in df.groupby("Name"):
    student = Student(name, group["Roll_No"].iloc[0], group["Gender"].iloc[0])
    for idx, row in group.iterrows():
        student.add_marks(row["Subject"], row["Marks"])
    manager.add_student(student)

os.makedirs("output", exist_ok=True)
manager.save_report("output/performance_summary.txt")

# -----------------------------
# TASK 4: VISUALIZATION
# -----------------------------

plt.figure(figsize=(12, 10))
fig, axs = plt.subplots(2, 2, figsize=(12, 10))

# Bar Chart: Average marks
axs[0, 0].bar(avg_marks.index, avg_marks.values)
axs[0, 0].set_title("Average Marks by Student")
axs[0, 0].set_xticklabels(avg_marks.index, rotation=45)

# Pie Chart: Grade distribution
grade_counts = df["Grade"].value_counts()
axs[0, 1].pie(grade_counts, labels=grade_counts.index, autopct="%1.1f%%")
axs[0, 1].set_title("Grade Distribution")

# Line Chart: Subject-wise average trend
subject_avg = df.groupby("Subject")["Marks"].mean()
axs[1, 0].plot(subject_avg.index, subject_avg.values, marker='o')
axs[1, 0].set_title("Subject-wise Average Marks")

# Scatter Plot: Attendance vs Marks
axs[1, 1].scatter(df["Attendance"], df["Marks"])
axs[1, 1].set_title("Attendance vs Marks")
axs[1, 1].set_xlabel("Attendance")
axs[1, 1].set_ylabel("Marks")

plt.tight_layout()
plt.savefig("student_performance_dashboard.png")
print("\nDashboard saved as student_performance_dashboard.png")

# -----------------------------
# TASK 5: EXPORT CLEANED DATA
# -----------------------------

df_students.to_csv("output/cleaned_student_data.csv", index=False)
print("Cleaned data saved to output/cleaned_student_data.csv")
