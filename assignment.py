import json
import os

import utils.transport
import utils.session
# --- Section A: Class Design and Implementation ---

class Person:
    def __init__(self, name, age, address):
        self.name = name
        self.age = age
        self.address = address

    def display_person_info(self):
        print(f"Name: {self.name}")
        print(f"Age: {self.age}")
        print(f"Address: {self.address}")

class Student(Person):
    def __init__(self, name, age, address, student_id):
        super().__init__(name, age, address)
        self.student_id = student_id
        self.grades = {}  # e.g., {'PHY101': 'A'}
        self.courses = [] # List of enrolled Course objects

    def enroll_course(self, course):
        if course not in self.courses:
            self.courses.append(course)

    def add_grade(self, course_code, grade):
        self.grades[course_code] = grade

    def display_student_info(self):
        print("\nStudent Information:")
        super().display_person_info()
        print(f"ID: {self.student_id}")
        enrolled_courses = [course.course_name for course in self.courses]
        print(f"Enrolled Courses: {', '.join(enrolled_courses) if enrolled_courses else 'None'}")
        
        grades_display = {}
        for course in self.courses:
            if course.course_code in self.grades:
                grades_display[course.course_name] = self.grades[course.course_code]
        print(f"Grades: {grades_display if grades_display else '{}'}")


class Course:
    def __init__(self, course_name, course_code, instructor):
        self.course_name = course_name
        self.course_code = course_code
        self.instructor = instructor
        self.students = [] 

    def add_student(self, student):
        if student not in self.students:
            self.students.append(student)

    def display_course_info(self):
        print("\nCourse Information:")
        print(f"Course Name: {self.course_name}")
        print(f"Code: {self.course_code}")
        print(f"Instructor: {self.instructor}")
        enrolled_students = [student.name for student in self.students]
        print(f"Enrolled Students: {', '.join(enrolled_students) if enrolled_students else 'None'}")



DATA_FILE = "student_data.json"
students = {}
courses = {}
def add_new_student():
    name = input("Enter Name: ")
    try:
        age = int(input("Enter Age: "))
    except ValueError:
        print("Invalid age. Please enter a number.")
        return
    address = input("Enter Address: ")
    student_id = input("Enter Student ID: ")

    if student_id in students:
        print(f"Error: Student with id {student_id} already exists.")
        return

    new_student = Student(name, age, address, student_id)
    students[student_id] = new_student
    print(f"Student {name} (id: {student_id}) added successfully.")

def add_new_course():
    course_name = input("Enter Course Name: ")
    course_code = input("Enter Course Code: ")
    instructor = input("Enter Instructor: ")

    if course_code in courses:
        print(f"Error: Course with code {course_code} already exists.")
        return

    new_course = Course(course_name, course_code, instructor)
    courses[course_code] = new_course
    print(f"Course {course_name} (Code: {course_code}) added successfully.")

def enroll_student_in_course():
    student_id = input("Enter Student ID: ")
    course_code = input("Enter Course Code: ")

    if student_id not in students:
        print(f"Error: Student with ID {student_id} not found.")
        return
    if course_code not in courses:
        print(f"Error: Course with code {course_code} not found.")
        return

    student = students[student_id]
    course = courses[course_code]

    student.enroll_course(course)
    course.add_student(student)

    print(f"Student {student.name} (ID: {student_id}) enrolled in {course.course_name} (Code: {course_code}).")

def add_grade_for_student():
    student_id = input("Enter Student ID: ")
    course_code = input("Enter Course Code: ")
    
    if student_id not in students:
        print(f"Error: Student with ID {student_id} not found.")
        return
    if course_code not in courses:
        print(f"Error: Course with code {course_code} not found.")
        return

    student = students[student_id]
    course = courses[course_code]

    enrolled_course_codes = [c.course_code for c in student.courses]
    if course_code not in enrolled_course_codes:
        print(f"Error: Student {student.name} is not enrolled in {course.course_name}.")
        return
        
    grade = input("Enter Grade: ")
    student.add_grade(course_code, grade)
    print(f"Grade {grade} added for {student.name} in {course.course_name}.")

def display_student_details():
    student_id = input("Enter Student ID: ")
    if student_id in students:
        students[student_id].display_student_info()
    else:
        print(f"Error: Student with ID {student_id} not found.")

def display_course_details():
    course_code = input("Enter Course Code: ")
    if course_code in courses:
        courses[course_code].display_course_info()
    else:
        print(f"Error: Course with code {course_code} not found.")

def save_data():
    data_to_save = {
        "students": [],
        "courses": []
    }
    
    for student in students.values():
        student_data = {
            "name": student.name,
            "age": student.age,
            "address": student.address,
            "student_id": student.student_id,
            "grades": student.grades,
            "enrolled_courses": [course.course_code for course in student.courses]
        }
        data_to_save["students"].append(student_data)
        
    for course in courses.values():
        course_data = {
            "course_name": course.course_name,
            "course_code": course.course_code,
            "instructor": course.instructor,
            "enrolled_students": [s.student_id for s in course.students]
        }
        data_to_save["courses"].append(course_data)
        
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump(data_to_save, f, indent=4)
        print("All student and course data saved successfully.")
    except IOError as e:
        print(f"Error saving data: {e}")

def load_data():
    """Loads student and course data from a JSON file."""
    global students, courses
    if not os.path.exists(DATA_FILE):
        print("No data file found. Starting with a fresh system.")
        return

    try:
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)

        students.clear()
        courses.clear()
        
        for course_data in data.get("courses", []):
            course = Course(course_data["course_name"], course_data["course_code"], course_data["instructor"])
            courses[course.course_code] = course
            
        for student_data in data.get("students", []):
            student = Student(student_data["name"], student_data["age"], student_data["address"], student_data["student_id"])
            student.grades = student_data.get("grades", {})
            students[student.student_id] = student
            
            for course_code in student_data.get("enrolled_courses", []):
                if course_code in courses:
                    course = courses[course_code]
                    student.enroll_course(course)
                    course.add_student(student)

        print("Data loaded successfully.")
    except (IOError, json.JSONDecodeError) as e:
        print(f"Error loading data: {e}. Starting with a fresh system.")
        students, courses = {}, {}


def display_menu():
    print("\n" + "="*5 + " Student Management System " + "="*5)
    print("1. Add New Student")
    print("2. Add New Course")
    print("3. Enroll Student in Course")
    print("4. Add Grade for Student")
    print("5. Display Student Details")
    print("6. Display Course Details")
    print("7. Save Data to File")
    print("8. Load Data from File")
    print("0. Exit")
    print("="*33)

def main():
    load_data()
    while True:
        display_menu()
        choice = input("Select Option: ")
        
        if choice == '1':
            add_new_student()
        elif choice == '2':
            add_new_course()
        elif choice == '3':
            enroll_student_in_course()
        elif choice == '4':
            add_grade_for_student()
        elif choice == '5':
            display_student_details()
        elif choice == '6':
            display_course_details()
        elif choice == '7':
            save_data()
        elif choice == '8':
            load_data()
        elif choice == '0':
            print("Exiting Student Management System. Goodbye!")
            break
        else:
            print("Invalid option. Please try again.")

if __name__ == "__main__":
    main()