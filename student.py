students = []

def add_student(name, phone):
    students.append({"name": name, "phone": phone})

def show_students():
    for s in students:
        print(s["name"], "-", s["phone"])

add_student("Riya", "9876543210")
add_student("Amit", "9123456780")
show_students()