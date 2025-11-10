from flask import Flask, render_template , request, redirect, url_for
import pymysql
con = pymysql.connect(
    host='45.154.25.78',
    port=33309,
    user='root',
    password='ZXCasdQWE$%^123',
    database='lab_thanatat',
    charset='utf8mb4',
    cursorclass=pymysql.cursors.DictCursor
)

app = Flask(__name__)

@app.route("/")
def employee():
    with con.cursor() as cursor:
        cursor.execute("""
            SELECT 
                e.emp_id,
                e.emp_firstname,
                e.emp_lastname,
                e.emp_status,
                e.emp_salary,
                e.date_of_emp,
                e.emp_Email,
                e.phone,
                r.role_name AS role_name,
                d.Department_name AS department_name
            FROM employee AS e
            LEFT JOIN department AS d 
                ON e.Department_id = d.Department_id
            LEFT JOIN role AS r
                ON e.role_id = r.role_id
          
        """)
        employees = cursor.fetchall()

    employee_data = []
    for emp in employees:
        employee_data.append({
            "id": emp['emp_id'],
            "name": f"{emp['emp_firstname']} {emp['emp_lastname']}",
            "status": emp['emp_status'],
            "salary": emp['emp_salary'],
            "department": emp['department_name'] if emp['department_name'] else "-",
            "date": emp['date_of_emp'],
            "email": emp['emp_Email'],
            "phone": emp['phone'],
            "job": emp['role_name'] if emp['role_name'] else "-",
        })

    return render_template("employee.html", employees=employee_data)
    
@app.route("/editmember" , methods=["POST"])
def editmember():
    if request.method == "POST":
        id = request.form["id"]
        name = request.form["name"]
        status = request.form["status"]
        salary = request.form["salary"]
        department = request.form["department"]
        date = request.form["date"]
        email = request.form["email"]
        phone = request.form["phone"]
        job = request.form["job"]
        name_parts = name.split(" ", 1)
        firstname = name_parts[0]
        lastname = name_parts[1] if len(name_parts) > 1 else ""

        name_parts = name.split(" ", 1)
        firstname = name_parts[0]
        lastname = name_parts[1] if len(name_parts) > 1 else ""

        #แปลงชื่อแผนก (ถ้าส่งชื่อมา) ให้เป็นรหัส department_id
        with con.cursor() as cursor:
            cursor.execute(
                "SELECT Department_id FROM department WHERE Department_name = %s",
                (department,)
            )
            dep_row = cursor.fetchone()
            department_id = dep_row["Department_id"] if dep_row else None

        #แปลงตำแหน่ง (ถ้าส่งชื่อ role มา) ให้เป็นรหัส role_id
        with con.cursor() as cursor:
            cursor.execute(
                "SELECT role_id FROM role WHERE role_name = %s",
                (job,)
            )
            role_row = cursor.fetchone()
            role_id = role_row["role_id"] if role_row else None

        #Debug ก่อนอัปเดต (เช็กว่าค่าครบ)
        print(" UPDATE DATA:", firstname, lastname, status, salary,
              department_id, date, email, phone, role_id, id)

        #อัปเดตข้อมูลจริงในฐานข้อมูล
        with con.cursor() as cursor:
            sql = """
                UPDATE employee
                SET emp_firstname = %s,
                    emp_lastname = %s,
                    emp_status = %s,
                    emp_salary = %s,
                    Department_id = %s,
                    date_of_emp = %s,
                    emp_Email = %s,
                    phone = %s,
                    role_id = %s
                WHERE emp_id = %s
            """
            cursor.execute(sql, (
                firstname,
                lastname,
                status,
                salary,
                department_id,
                date,
                email,
                phone,
                role_id,
                id
            ))
            con.commit()

        #ดึงข้อมูลกลับมาแสดง
        with con.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    e.emp_id,
                    e.emp_firstname,
                    e.emp_lastname,
                    e.emp_status,
                    e.emp_salary,
                    e.date_of_emp,
                    e.emp_Email,
                    e.phone,
                    r.role_name AS role_name,
                    d.Department_name AS department_name
                FROM employee AS e
                LEFT JOIN department AS d 
                    ON e.Department_id = d.Department_id
                LEFT JOIN role AS r
                    ON e.role_id = r.role_id
          

            """)
            employees = cursor.fetchall()

        return redirect(url_for("employee"))
    
@app.route("/deletemember", methods=["POST"])
def deletemember():
    id = request.form["id"]
    with con.cursor() as cursor:
        cursor.execute("DELETE FROM employee WHERE emp_id = %s", (id,))
        con.commit()
    return redirect(url_for("employee"))




if __name__ == "__main__":
    app.run(debug=True)
