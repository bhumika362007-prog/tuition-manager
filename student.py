students = []

def add_student(name, phone):
    students.append({"name": name, "phone": phone})

def show_students():
    for s in students:
        print(s["name"], "-", s["phone"])

add_student("Riya", "9876543210")
add_student("Amit", "9123456780")

def find_student(name):
    for s in students:
        if s["name"].lower() == name.lower():
            return s
    return None

def delete_student(name):
    s = find_student(name)
    if s:
        students.remove(s)
        print(name, "deleted")
    else:
        print(name, "not found")
show_students()
print(find_student("riya"))
delete_student("Amit")
show_students()